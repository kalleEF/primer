//! Running the code of a practice in R.
//!
//! One session of R stays open while the learner works on a practice, so all steps share it. It ends
//! with Primer, on request, or when another practice starts. The program starts R as a process on the
//! computer, the web app inside the browser; [`Engine`] is what both have in common.

use crate::commands;
use crate::error::{Kind, Problem, Result};
use crate::state::AppState;
use crate::views::{self, TaskView};
use base64::Engine as _;
use base64::engine::general_purpose::STANDARD as BASE64;
use primer_core::Package;
use primer_core::practice::{
    Calculated, Command, Judgement, Piece, Report, Step, StepKind, Trace, Workbook, Worksheet,
    has_blank, is_supported, judge,
};
use primer_core::progress::EventKind;
use serde::Serialize;
use std::collections::BTreeMap;
use std::io;
use std::sync::{Mutex, PoisonError};
use tokio::sync::Notify;
use uuid::Uuid;

/// Name under which a run is registered, so that it can be stopped. The start of R has a name below
/// it and stops with it.
pub const PRACTICE: &str = "practice";

/// R as a practice needs it.
pub trait Engine: Sized {
    /// What every start of R needs.
    type Starter;

    /// Starts R for a package, with its data in the working folder.
    fn start(
        starter: &Self::Starter,
        state: &AppState,
        package: &Package,
        stop: &Notify,
    ) -> impl Future<Output = std::result::Result<Started<Self>, End>>;

    /// Whether R can still take commands.
    fn is_alive(&mut self) -> bool;

    /// Writes a file into the folder for the exchange with R.
    fn put(&mut self, name: &str, content: &str) -> impl Future<Output = Result<()>>;

    /// Sends a command to the script that runs inside R.
    fn send(&mut self, command: &Command<'_>) -> impl Future<Output = Result<()>>;

    /// Waits for the next report of the script.
    fn next(&mut self) -> impl Future<Output = Signal>;

    /// The next command prints its text into this file of the exchange folder.
    fn open_text(&mut self, name: &str);

    /// What was printed since the last look, up to a position that R has stated, or up to the
    /// present end.
    fn printed(&mut self, end: Option<u64>) -> Piece;

    /// The command is complete, and its text is no longer needed.
    fn close_text(&mut self);

    /// Reads a plot in the exchange folder and removes its file.
    fn picture(&mut self, file: &str) -> impl Future<Output = Option<Vec<u8>>>;

    /// Explains why R is gone.
    fn gone(&self) -> Problem;

    /// Ends R and removes everything that was exchanged with it.
    fn end(self) -> impl Future<Output = ()>;
}

/// R after its start.
pub struct Started<E> {
    /// The connection.
    pub engine: E,
    /// Version of R.
    pub version: String,
    /// Folder of the installation.
    pub home: String,
}

/// What a wait for R has brought.
pub enum Signal {
    /// A report of the script.
    Report(Report),
    /// Nothing yet. This is a good moment to look at the text that was printed so far.
    Look,
    /// R has ended.
    Gone,
}

/// Reason why work in R ended early.
pub enum End {
    /// The learner stopped it.
    Stopped,
    /// Something went wrong.
    Failed(Problem),
}

impl From<Problem> for End {
    fn from(problem: Problem) -> Self {
        Self::Failed(problem)
    }
}

impl From<io::Error> for End {
    fn from(error: io::Error) -> Self {
        Self::Failed(error.into())
    }
}

/// R and the packages of a practice.
#[derive(Debug, Clone, Serialize)]
pub struct Status {
    /// Folder of the installation.
    pub path: String,
    /// Version of R.
    pub version: String,
    /// Packages that the practice needs.
    pub packages: Vec<InstalledPackage>,
    /// The running session. Another one starts with an empty workspace.
    pub session: Option<Uuid>,
}

/// A package that the practice needs.
#[derive(Debug, Clone, Serialize)]
pub struct InstalledPackage {
    /// Name on CRAN.
    pub name: String,
    /// Installed version, or `None` if the package is missing.
    pub version: Option<String>,
}

/// Progress of a run. Every update names the step that it belongs to.
#[derive(Debug, Clone, Serialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub enum Update {
    /// The step begins.
    Started {
        /// Label of the step.
        step: String,
    },
    /// Printed text, a message, a warning or an error.
    Output {
        /// Label of the step.
        step: String,
        /// Kind of output.
        kind: OutputKind,
        /// The text.
        text: String,
    },
    /// A plot.
    Plot {
        /// Label of the step.
        step: String,
        /// Picture as an address with its data.
        image: String,
    },
    /// The step ended.
    Finished {
        /// Label of the step.
        step: String,
        /// Whether it ran without an error.
        ok: bool,
    },
}

/// Kind of output.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum OutputKind {
    /// Printed text.
    Text,
    /// Output of `message()`.
    Message,
    /// A warning.
    Warning,
    /// The error that stopped the code.
    Error,
}

/// Result of a run.
#[derive(Debug, Clone, Default, Serialize)]
pub struct Outcome {
    /// Whether the wanted step ran without an error.
    pub ok: bool,
    /// Whether the learner stopped the run.
    pub stopped: bool,
    /// Earlier step whose error prevented the wanted step.
    pub blocked_by: Option<String>,
    /// Comparison with the expected results of a task.
    pub judgement: Option<Judgement>,
}

/// Result of a run with the new state of the task.
#[derive(Debug, Clone, Serialize)]
pub struct StepResult {
    /// Result of the run.
    #[serde(flatten)]
    pub outcome: Outcome,
    /// State of the task, if the step is one.
    pub task: Option<TaskView>,
}

/// How a step has ended.
struct Done {
    ok: bool,
    touched: bool,
}

/// A running session of R.
struct Session<E> {
    id: Uuid,
    package: String,
    version: String,
    engine: E,
    trace: Trace,
    /// Number of files with printed text so far.
    texts: u32,
    r_version: String,
    r_home: String,
}

impl<E: Engine> Session<E> {
    async fn start(
        starter: &E::Starter,
        state: &AppState,
        package: &Package,
        stop: &Notify,
    ) -> std::result::Result<Self, End> {
        let r = E::start(starter, state, package, stop).await?;
        if let Err(problem) = check_version(&r.version) {
            r.engine.end().await;
            return Err(problem.into());
        }
        Ok(Self {
            id: Uuid::new_v4(),
            package: package.manifest.id.clone(),
            version: package.manifest.version.clone(),
            engine: r.engine,
            trace: Trace::default(),
            texts: 0,
            r_version: r.version,
            r_home: r.home,
        })
    }

    fn fits(&self, package: &Package) -> bool {
        self.package == package.manifest.id && self.version == package.manifest.version
    }

    /// Name of a new file for printed text.
    fn next_text(&mut self) -> String {
        self.texts += 1;
        format!("printed-{}.txt", self.texts)
    }

    /// Waits for a report of a certain kind.
    async fn wait_for<T>(&mut self, wanted: impl Fn(Report) -> Option<T>) -> Result<T> {
        loop {
            match self.engine.next().await {
                Signal::Report(report) => {
                    if let Some(found) = wanted(report) {
                        return Ok(found);
                    }
                }
                Signal::Look => {}
                Signal::Gone => return Err(self.engine.gone()),
            }
        }
    }

    /// Sends a command that prints into the file `text`, and passes its output on until it is
    /// complete. Printed text appears while the code is still running, and it stays when the learner
    /// stops the code.
    async fn follow(
        &mut self,
        command: &Command<'_>,
        text: &str,
        stop: &Notify,
        label: &str,
        report: &impl Fn(Update),
    ) -> std::result::Result<Done, End> {
        let output = |kind, text: String| {
            if !text.is_empty() {
                report(Update::Output {
                    step: label.to_owned(),
                    kind,
                    text,
                });
            }
        };
        // The result tells whether the code prints so much that it has to end
        let show = |piece: Piece| {
            output(OutputKind::Text, piece.text);
            if piece.cut {
                output(
                    OutputKind::Message,
                    "The rest of the output is left out.".into(),
                );
            }
            piece.too_much
        };
        self.engine.open_text(text);
        self.engine.send(command).await?;
        loop {
            let next = tokio::select! {
                () = stop.notified() => {
                    show(self.engine.printed(None));
                    return Err(End::Stopped);
                }
                next = self.engine.next() => next,
            };
            let next = match next {
                Signal::Report(next) => next,
                Signal::Look => {
                    if show(self.engine.printed(None)) {
                        output(
                            OutputKind::Message,
                            "Primer has stopped the code, because it printed more than 20 MB."
                                .into(),
                        );
                        return Err(End::Stopped);
                    }
                    continue;
                }
                Signal::Gone => {
                    show(self.engine.printed(None));
                    return Err(self.engine.gone().into());
                }
            };
            match next {
                Report::Printed { size } => {
                    show(self.engine.printed(Some(size)));
                }
                Report::Text { text } => output(OutputKind::Text, text),
                Report::Message { text } => output(OutputKind::Message, text),
                Report::Warning { text } => output(OutputKind::Warning, text),
                Report::Error { text } => output(OutputKind::Error, text),
                Report::Plot { file } => {
                    if let Some(content) = self.engine.picture(&file).await {
                        report(Update::Plot {
                            step: label.to_owned(),
                            image: format!("data:image/png;base64,{}", BASE64.encode(content)),
                        });
                    }
                }
                Report::Done { ok, touched } => {
                    self.engine.close_text();
                    return Ok(Done { ok, touched });
                }
                Report::Ready { .. } | Report::Values { .. } | Report::Packages { .. } => {}
            }
        }
    }
}

/// Refuses a version of R that is too old for the script.
pub fn check_version(version: &str) -> Result<()> {
    if is_supported(version) {
        return Ok(());
    }
    Err(Problem::new(
        Kind::ROutdated,
        format!("The practice needs R 4.1 or newer. Found: R {version}."),
    ))
}

fn busy() -> Problem {
    Problem::new(
        Kind::RBusy,
        "R is still working on another step. Wait until it has finished, or stop it.",
    )
}

/// The learner has to allow code once that has come with a file. One permission covers the package and the
/// code from a file with progress, so the question names both.
fn check_trust(state: &AppState, package: &Package) -> Result<()> {
    let package_is_foreign = state.needs_trust(package)?;
    let code_is_foreign = state.workbook(&package.manifest.id)?.from_file;
    let question = match (package_is_foreign, code_is_foreign) {
        (false, false) => return Ok(()),
        (true, false) => {
            "This package comes from a ZIP file. Its code runs in your R and with your rights on this computer. Allow it only if you know where the file comes from."
        }
        (false, true) => {
            "Some of the code in this practice comes from a file with progress. Allow it if the file is your own. If you are not sure, read the code of all steps first."
        }
        (true, true) => {
            "This package comes from a ZIP file, and some of the code in this practice comes from a file with progress. The code runs in your R and with your rights on this computer. Allow it only if you know where both files come from."
        }
    };
    Err(Problem::new(Kind::Untrusted, question))
}

/// The place for the running session. There is one session at a time.
pub struct Bench<E: Engine> {
    starter: E::Starter,
    slot: tokio::sync::Mutex<Option<Session<E>>>,
}

impl<E: Engine> Bench<E> {
    /// An empty place. R starts when a practice needs it.
    pub fn new(starter: E::Starter) -> Self {
        Self {
            starter,
            slot: tokio::sync::Mutex::new(None),
        }
    }

    /// Returns the running session for a package, or starts one. Another package's session ends.
    async fn ensure<'a>(
        &self,
        slot: &'a mut Option<Session<E>>,
        state: &AppState,
        package: &Package,
        stop: &Notify,
    ) -> std::result::Result<&'a mut Session<E>, End> {
        let usable = match slot.as_mut() {
            Some(session) => session.fits(package) && session.engine.is_alive(),
            None => false,
        };
        if !usable {
            end(slot).await;
            *slot = Some(Session::start(&self.starter, state, package, stop).await?);
        }
        slot.as_mut()
            .ok_or_else(|| Problem::new(Kind::R, "R could not be started.").into())
    }

    /// Starts R if necessary and asks for the packages of the practice.
    pub async fn status(&self, state: &AppState, package: &Package) -> Result<Status> {
        check_trust(state, package)?;
        // Code of another practice can run for a long time, so the learner should not wait for it.
        if state.is_running(PRACTICE) {
            return Err(busy());
        }
        let name = format!("{PRACTICE}/{}", Uuid::new_v4());
        let running = state.begin(&name).ok_or_else(busy)?;
        match self.installed(state, package, &running.stop).await {
            Ok(status) => Ok(status),
            Err(End::Failed(problem)) => Err(problem),
            Err(End::Stopped) => Err(Problem::new(Kind::R, "The start of R was stopped.")),
        }
    }

    async fn installed(
        &self,
        state: &AppState,
        package: &Package,
        stop: &Notify,
    ) -> std::result::Result<Status, End> {
        let mut slot = self.slot.lock().await;
        let session = self.ensure(&mut slot, state, package, stop).await?;
        let names = &package.practice.tasks.packages;
        let versions = async {
            if names.is_empty() {
                return Ok(BTreeMap::new());
            }
            session.engine.send(&Command::Packages(names)).await?;
            let versions = session.wait_for(|report| match report {
                Report::Packages { versions } => Some(versions),
                _ => None,
            });
            versions.await
        };
        let versions = match versions.await {
            Ok(versions) => versions,
            Err(problem) => {
                end(&mut slot).await;
                return Err(problem.into());
            }
        };
        Ok(Status {
            path: session.r_home.clone(),
            version: session.r_version.clone(),
            packages: names
                .iter()
                .map(|name| InstalledPackage {
                    name: name.clone(),
                    version: versions.get(name).cloned().flatten(),
                })
                .collect(),
            session: Some(session.id),
        })
    }

    /// Stores the code of a step and runs it. `report` receives the output.
    pub async fn run_step(
        &self,
        state: &AppState,
        id: &str,
        label: &str,
        code: &str,
        report: impl Fn(Update),
    ) -> Result<StepResult> {
        commands::save_code(state, id, label, code)?;
        let package = state.package(id)?;
        let step = commands::step(&package, label)?;
        let outcome = self.run(state, &package, step, report).await?;
        Ok(StepResult {
            outcome,
            task: views::task(&package, step, &state.workbook(id)?),
        })
    }

    /// Runs a step. Earlier worked steps run first if they are new, were changed, or if something has
    /// changed their results. After a task, its results are compared with the expected ones.
    async fn run(
        &self,
        state: &AppState,
        package: &Package,
        step: &Step,
        report: impl Fn(Update),
    ) -> Result<Outcome> {
        let workbook = state.workbook(&package.manifest.id)?;
        if step.kind == StepKind::Task && has_blank(workbook.text(step)) {
            return Err(Problem::new(
                Kind::Input,
                "Replace the blanks (____) with your code first.",
            ));
        }
        check_trust(state, package)?;
        let running = state.begin(PRACTICE).ok_or_else(busy)?;
        let work = Work {
            state,
            package,
            workbook: &workbook,
            stop: &running.stop,
            report: &report,
        };
        match work.carry_out(self, step).await {
            Ok(outcome) => Ok(outcome),
            Err(End::Stopped) => Ok(Outcome {
                stopped: true,
                ..Outcome::default()
            }),
            Err(End::Failed(problem)) => Err(problem),
        }
    }

    /// Installs the missing packages from CRAN. The output goes to the window.
    pub async fn install(
        &self,
        state: &AppState,
        package: &Package,
        report: impl Fn(Update),
    ) -> Result<Status> {
        let current = self.status(state, package).await?;
        let missing: Vec<String> = current
            .packages
            .iter()
            .filter(|entry| entry.version.is_none())
            .map(|entry| entry.name.clone())
            .collect();
        if missing.is_empty() {
            return Ok(current);
        }
        {
            let running = state.begin(PRACTICE).ok_or_else(busy)?;
            let mut slot = self.slot.lock().await;
            let result = async {
                let session = self
                    .ensure(&mut slot, state, package, &running.stop)
                    .await?;
                let text = session.next_text();
                let command = Command::Install {
                    packages: &missing,
                    text: &text,
                };
                session
                    .follow(&command, &text, &running.stop, "installation", &report)
                    .await
            };
            match result.await {
                Ok(_) => {}
                Err(stopped_or_failed) => {
                    end(&mut slot).await;
                    if let End::Failed(problem) = stopped_or_failed {
                        return Err(problem);
                    }
                }
            }
        }
        self.status(state, package).await
    }

    /// Stops the running code and ends the session, so that the next step starts with an empty
    /// workspace.
    pub async fn close(&self, state: &AppState) {
        state.stop(PRACTICE);
        end(&mut *self.slot.lock().await).await;
    }
}

/// Ends the running session, if there is one.
async fn end<E: Engine>(slot: &mut Option<Session<E>>) {
    if let Some(session) = slot.take() {
        session.engine.end().await;
    }
}

/// Everything that a run needs.
struct Work<'a, Show> {
    state: &'a AppState,
    package: &'a Package,
    workbook: &'a Workbook,
    stop: &'a Notify,
    report: &'a Show,
}

impl<Show: Fn(Update)> Work<'_, Show> {
    fn sheet(&self) -> &Worksheet {
        &self.package.practice.worksheet
    }

    /// Runs the step and everything before it. After a problem, R starts again with the next run.
    async fn carry_out<E: Engine>(
        &self,
        bench: &Bench<E>,
        wanted: &Step,
    ) -> std::result::Result<Outcome, End> {
        // The start of R may still be under way
        let mut slot = tokio::select! {
            () = self.stop.notified() => return Err(End::Stopped),
            slot = bench.slot.lock() => slot,
        };
        let session = bench
            .ensure(&mut slot, self.state, self.package, self.stop)
            .await?;
        let result = self.run_all(session, wanted).await;
        if result.is_err() {
            end(&mut slot).await;
        }
        result
    }

    async fn run_all<E: Engine>(
        &self,
        session: &mut Session<E>,
        wanted: &Step,
    ) -> std::result::Result<Outcome, End> {
        let sheet = self.sheet();
        let code = |label: &str| {
            sheet
                .step(label)
                .map(|step| self.workbook.text(step).to_owned())
                .unwrap_or_default()
        };
        for label in session.trace.plan(sheet, &code, &wanted.label) {
            let Some(step) = sheet.step(&label) else {
                continue;
            };
            if !self.run_one(session, step, label == wanted.label).await? {
                return Ok(Outcome {
                    blocked_by: (label != wanted.label).then_some(label),
                    ..Outcome::default()
                });
            }
        }
        Ok(Outcome {
            ok: true,
            judgement: self.check(session, wanted).await?,
            ..Outcome::default()
        })
    }

    /// Runs one step and returns whether it ran without an error. An earlier step whose output is on
    /// screen already runs in silence, unless it fails this time.
    async fn run_one<E: Engine>(
        &self,
        session: &mut Session<E>,
        step: &Step,
        wanted: bool,
    ) -> std::result::Result<bool, End> {
        let label = &step.label;
        let code = self.workbook.text(step);
        let private = step.kind == StepKind::OwnData;
        let package = &self.package.manifest.id;
        let silent = !wanted && session.trace.is_shown(label, code);
        let held_back = Mutex::new(Vec::new());
        let report = |update: Update| {
            if let Update::Output { text, .. } = &update {
                self.state.with_private(package, |known| {
                    if private {
                        known.add(text);
                    } else {
                        known.add_elsewhere(text);
                    }
                });
            }
            if silent {
                held_back
                    .lock()
                    .unwrap_or_else(PoisonError::into_inner)
                    .push(update);
            } else {
                (self.report)(update);
            }
        };

        report(Update::Started {
            step: label.clone(),
        });
        session.engine.put(&format!("{label}.R"), code).await?;
        let text = session.next_text();
        let command = Command::Run {
            cell: label,
            width: step.width,
            height: step.height,
            own_area: step.kind != StepKind::Worked,
            delivered: code.trim_end() == step.code.trim_end(),
            text: &text,
        };
        let done = session
            .follow(&command, &text, self.stop, label, &report)
            .await?;
        if done.ok {
            session.trace.note(self.sheet(), label, code, done.touched);
        } else {
            session
                .trace
                .note_failure(self.sheet(), label, done.touched);
        }
        report(Update::Finished {
            step: label.clone(),
            ok: done.ok,
        });
        if !done.ok {
            let updates = held_back
                .into_inner()
                .unwrap_or_else(PoisonError::into_inner);
            updates.into_iter().for_each(self.report);
        }
        Ok(done.ok)
    }

    /// Compares the results of a task with the expected ones.
    async fn check<E: Engine>(
        &self,
        session: &mut Session<E>,
        step: &Step,
    ) -> std::result::Result<Option<Judgement>, End> {
        let label = &step.label;
        let Some(task) = self.package.practice.task(label) else {
            return Ok(None);
        };
        let expressions: Vec<&str> = task
            .checks
            .iter()
            .map(|check| check.value.as_str())
            .collect();
        session
            .engine
            .put(
                &format!("{label}.values"),
                &format!("{}\n", expressions.join("\n")),
            )
            .await?;
        session.engine.send(&Command::Values(label)).await?;
        let values: Vec<Calculated> = tokio::select! {
            () = self.stop.notified() => return Err(End::Stopped),
            values = session.wait_for(|report| match report {
                Report::Values { values } => Some(values),
                _ => None,
            }) => values?,
        };
        let judgement = judge(task, &values);
        note_check(self.state, self.package, label, judgement.passed)?;
        Ok(Some(judgement))
    }
}

/// Counts a check and records the first success.
fn note_check(state: &AppState, package: &Package, label: &str, passed: bool) -> Result<()> {
    let mut first = false;
    let workbook = state.change_workbook(&package.manifest.id, |workbook| {
        let attempt = workbook.attempt_mut(label);
        attempt.checks += 1;
        first = passed && attempt.solved.is_none();
        if first {
            attempt.solved = Some(jiff::Timestamp::now());
        }
        Ok(())
    })?;
    if first {
        let attempt = workbook.attempt(label);
        state.note(
            package,
            EventKind::TaskSolved {
                task: label.to_owned(),
                checks: attempt.checks,
                hints: attempt.hints,
                solution: attempt.solution,
            },
        )?;
    }
    Ok(())
}

/// The files of a copy that works in `RStudio`: the document with the learner's code, the second
/// calculation, and the data.
pub fn copy(package: &Package, workbook: &Workbook) -> Result<Vec<(String, Vec<u8>)>> {
    let practice = &package.practice;
    let mut files = vec![(
        "practice.Rmd".to_owned(),
        practice.document_of(workbook).into_bytes(),
    )];
    let data = practice.data.files.iter().map(|file| file.file.as_str());
    for name in data.chain(["second_route.R"]) {
        files.push((name.to_owned(), package.read(&format!("practice/{name}"))?));
    }
    Ok(files)
}
