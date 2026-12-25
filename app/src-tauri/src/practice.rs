//! Running the code of a practice in the R installation of the computer.
//!
//! One R process stays open while the learner works on a practice, so all steps share a session. It
//! ends with the program, on request, or when another practice starts.

use crate::error::{Kind, Problem, Result};
use crate::process;
use crate::state::AppState;
use base64::Engine;
use base64::engine::general_purpose::STANDARD as BASE64;
use primer_core::Package;
use primer_core::practice::{
    Calculated, Command, Judgement, Printed, RUNNER, Report, Step, StepKind, Trace, Workbook,
    Worksheet, has_blank, installation_folders, is_supported, judge, newest_first, program_name,
    read_report,
};
use primer_core::progress::EventKind;
use primer_core::storage;
use serde::Serialize;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Stdio;
use std::sync::{Arc, Mutex, PoisonError};
use std::time::Duration;
use tokio::io::{AsyncBufReadExt, AsyncReadExt, AsyncWriteExt, BufReader};
use tokio::process::{Child, ChildStdin, ChildStdout};
use tokio::sync::{Notify, mpsc};
use tokio::time::{MissedTickBehavior, interval, timeout};
use uuid::Uuid;

/// Longest time that R may take to start.
const START_LIMIT: Duration = Duration::from_mins(1);

/// Distance between two looks at the text that running code prints.
const LOOK: Duration = Duration::from_millis(100);

/// Number of characters that are kept from the messages of the process itself.
const ERROR_TAIL: usize = 2000;

/// The installation of R and the packages of a practice.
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

/// Reason why work in R ended early.
enum End {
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

impl From<std::io::Error> for End {
    fn from(error: std::io::Error) -> Self {
        Self::Failed(error.into())
    }
}

/// How a step has ended.
struct Done {
    ok: bool,
    touched: bool,
}

/// A running R process.
pub struct Session {
    id: Uuid,
    package: String,
    version: String,
    child: Child,
    input: ChildStdin,
    /// Reports of the script. The channel closes when the process ends.
    reports: mpsc::UnboundedReceiver<Report>,
    errors: Arc<Mutex<String>>,
    exchange: PathBuf,
    trace: Trace,
    /// Number of files with printed text so far.
    texts: u32,
    r_version: String,
    r_home: String,
}

impl Session {
    /// Starts R for a package. The data are copied into the working folder of the learner.
    async fn start(
        state: &AppState,
        package: &Package,
        stop: &Notify,
    ) -> std::result::Result<Self, End> {
        let program = locate(&state.settings().r_path)?;
        let id = &package.manifest.id;
        let folder = state.data.practice(id);
        for file in &package.practice.data.files {
            let content = package.read(&format!("practice/{}", file.file))?;
            storage::write_file(&folder.join(&file.file), &content)?;
        }
        // Each session has a folder of its own. After a crash, an old process may still hold files.
        let exchange = state.data.exchange().join(Uuid::new_v4().to_string());
        let _ = remove_folder(&state.data.exchange());
        fs::create_dir_all(&exchange)?;
        fs::write(exchange.join("runner.R"), RUNNER)?;
        fs::write(
            exchange.join("folder.txt"),
            format!("{}\n", folder.display()),
        )?;

        let mut command = process::command(&program, ["--no-save", "--no-restore", "runner.R"]);
        command
            .current_dir(&exchange)
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped());
        let mut child = process::spawn(&mut command)
            .map_err(|error| Problem::new(Kind::R, format!("R could not be started: {error}")))?;
        let missing = || Problem::new(Kind::R, "R could not be connected.");
        let input = child.stdin.take().ok_or_else(missing)?;
        let output = child.stdout.take().ok_or_else(missing)?;
        let errors = Arc::new(Mutex::new(String::new()));
        if let Some(stream) = child.stderr.take() {
            tauri::async_runtime::spawn(collect_errors(stream, Arc::clone(&errors)));
        }
        let (sender, reports) = mpsc::unbounded_channel();
        tauri::async_runtime::spawn(collect_reports(output, sender));
        let mut session = Self {
            id: Uuid::new_v4(),
            package: id.clone(),
            version: package.manifest.version.clone(),
            child,
            input,
            reports,
            errors,
            exchange,
            trace: Trace::default(),
            texts: 0,
            r_version: String::new(),
            r_home: String::new(),
        };

        let ready = tokio::select! {
            () = stop.notified() => Err(End::Stopped),
            ready = timeout(START_LIMIT, session.ready()) => {
                ready.ok().flatten().ok_or_else(|| End::Failed(session.gone()))
            }
        };
        match ready.and_then(|(version, home)| Ok((check_version(version)?, home))) {
            Ok((version, home)) => {
                session.r_version = version;
                session.r_home = home;
                Ok(session)
            }
            Err(end) => {
                session.end().await;
                Err(end)
            }
        }
    }

    /// Waits until the script is ready and returns version and folder of R. A profile of the learner
    /// may print something before that.
    async fn ready(&mut self) -> Option<(String, String)> {
        loop {
            if let Report::Ready { version, home } = self.reports.recv().await? {
                return Some((version, home));
            }
        }
    }

    fn fits(&self, package: &Package) -> bool {
        self.package == package.manifest.id && self.version == package.manifest.version
    }

    async fn send(&mut self, command: &Command<'_>) -> Result<()> {
        let line = command.line();
        let sent = async {
            self.input.write_all(line.as_bytes()).await?;
            self.input.flush().await
        };
        sent.await.map_err(|_| self.gone())
    }

    /// Explains why the process is gone.
    fn gone(&self) -> Problem {
        let errors = self.errors.lock().unwrap_or_else(PoisonError::into_inner);
        let details = errors.trim();
        let message = if details.is_empty() {
            "R has ended. The next run starts it again.".to_owned()
        } else {
            format!("R has ended. The next run starts it again. Its last message: {details}")
        };
        Problem::new(Kind::R, message)
    }

    /// Ends the process and removes everything that was exchanged with it.
    async fn end(mut self) {
        process::end(&mut self.child).await;
        let _ = remove_folder(&self.exchange);
    }

    /// Reads a plot and removes its file.
    fn plot(&self, file: &str) -> Option<String> {
        let path = self.exchange.join(Path::new(file).file_name()?);
        let content = fs::read(&path).ok()?;
        let _ = fs::remove_file(path);
        Some(format!("data:image/png;base64,{}", BASE64.encode(content)))
    }

    /// Name of a new file for printed text.
    fn next_text(&mut self) -> String {
        self.texts += 1;
        format!("printed-{}.txt", self.texts)
    }

    /// Passes the output of a step on until it is complete. Printed text appears while the code is
    /// still running, and it stays when the learner stops the code.
    async fn follow(
        &mut self,
        stop: &Notify,
        text: &str,
        label: &str,
        report: &(impl Fn(Update) + Send),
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
        let mut printed = Printed::new(self.exchange.join(text));
        // The result tells whether the code prints so much that it has to end
        let mut show = |end| {
            let piece = printed.next(end).unwrap_or_default();
            output(OutputKind::Text, piece.text);
            if piece.cut {
                output(
                    OutputKind::Message,
                    "The rest of the output is left out.".into(),
                );
            }
            piece.too_much
        };
        let mut look = interval(LOOK);
        look.set_missed_tick_behavior(MissedTickBehavior::Delay);
        loop {
            let next = tokio::select! {
                () = stop.notified() => {
                    show(None);
                    return Err(End::Stopped);
                }
                next = self.reports.recv() => next,
                _ = look.tick() => {
                    if show(None) {
                        output(
                            OutputKind::Message,
                            "Primer has stopped the code, because it printed more than 20 MB.".into(),
                        );
                        return Err(End::Stopped);
                    }
                    continue;
                }
            };
            match next {
                None => {
                    show(None);
                    return Err(self.gone().into());
                }
                Some(Report::Printed { size }) => {
                    show(Some(size));
                }
                Some(Report::Text { text }) => output(OutputKind::Text, text),
                Some(Report::Message { text }) => output(OutputKind::Message, text),
                Some(Report::Warning { text }) => output(OutputKind::Warning, text),
                Some(Report::Error { text }) => output(OutputKind::Error, text),
                Some(Report::Plot { file }) => {
                    if let Some(image) = self.plot(&file) {
                        report(Update::Plot {
                            step: label.to_owned(),
                            image,
                        });
                    }
                }
                Some(Report::Done { ok, touched }) => return Ok(Done { ok, touched }),
                Some(Report::Ready { .. } | Report::Values { .. } | Report::Packages { .. }) => {}
            }
        }
    }
}

/// Reads the lines of the script. The task ends with the process.
async fn collect_reports(output: ChildStdout, sender: mpsc::UnboundedSender<Report>) {
    let mut output = BufReader::new(output);
    let mut line = Vec::new();
    while let Ok(length) = output.read_until(b'\n', &mut line).await {
        if length == 0 {
            break;
        }
        let text = String::from_utf8_lossy(&line);
        let report = read_report(text.trim_end_matches(['\r', '\n']));
        if sender.send(report).is_err() {
            break;
        }
        line.clear();
    }
}

/// Keeps the end of what the process writes to its error stream.
async fn collect_errors(mut stream: impl tokio::io::AsyncRead + Unpin, target: Arc<Mutex<String>>) {
    let mut buffer = [0; 4096];
    while let Ok(length) = stream.read(&mut buffer).await {
        if length == 0 {
            break;
        }
        let mut text = target.lock().unwrap_or_else(PoisonError::into_inner);
        text.push_str(&String::from_utf8_lossy(&buffer[..length]));
        let excess = text.chars().count().saturating_sub(ERROR_TAIL);
        if excess > 0 {
            *text = text.chars().skip(excess).collect();
        }
    }
}

fn check_version(version: String) -> Result<String> {
    if is_supported(&version) {
        Ok(version)
    } else {
        Err(Problem::new(
            Kind::ROutdated,
            format!("The practice needs R 4.1 or newer. Found: R {version}."),
        ))
    }
}

fn remove_folder(folder: &Path) -> std::io::Result<()> {
    match fs::remove_dir_all(folder) {
        Err(error) if error.kind() != std::io::ErrorKind::NotFound => Err(error),
        _ => Ok(()),
    }
}

/// Finds `Rscript`. The learner can name the program, another program next to it, or the folder of
/// the installation.
fn locate(stated: &str) -> Result<PathBuf> {
    let name = program_name(cfg!(windows));
    let missing = |message: String| Problem::new(Kind::RMissing, message);
    if !stated.is_empty() {
        let path = Path::new(stated);
        let folder = if path.is_file() {
            path.parent()
        } else {
            Some(path)
        };
        return folder
            .into_iter()
            .flat_map(|folder| [folder.join(name), folder.join("bin").join(name)])
            .find(|candidate| candidate.is_file())
            .ok_or_else(|| missing(format!("There is no R installation at {stated}.")));
    }
    let mut folders: Vec<PathBuf> = registered_installations();
    for parent in installation_folders(process::variable) {
        let versions = fs::read_dir(parent).into_iter().flatten().flatten();
        folders.extend(newest_first(versions.map(|entry| entry.path()).collect()));
    }
    let places = folders
        .into_iter()
        .map(|folder| folder.join("bin").join(name))
        .chain(["/usr/local/bin/Rscript", "/opt/homebrew/bin/Rscript"].map(PathBuf::from));
    // An installation that is registered or lies in the usual folder is what RStudio uses, too.
    let (installed, searched): (Vec<_>, Vec<_>) = places.partition(|path| path.is_file());
    installed
        .into_iter()
        .next()
        .or_else(|| process::find(&[name], searched))
        .ok_or_else(|| missing("R was not found on this computer.".to_owned()))
}

/// Installations that the setup program of R has entered in the Windows registry.
#[cfg(windows)]
fn registered_installations() -> Vec<PathBuf> {
    use winreg::RegKey;
    use winreg::enums::{HKEY_CURRENT_USER, HKEY_LOCAL_MACHINE};
    [HKEY_CURRENT_USER, HKEY_LOCAL_MACHINE]
        .into_iter()
        .filter_map(|root| {
            let key = RegKey::predef(root)
                .open_subkey(r"SOFTWARE\R-core\R")
                .ok()?;
            key.get_value::<String, _>("InstallPath").ok()
        })
        .map(PathBuf::from)
        .collect()
}

#[cfg(not(windows))]
fn registered_installations() -> Vec<PathBuf> {
    Vec::new()
}

/// Version of the installation, for the settings.
pub async fn installation(state: &AppState) -> Result<Status> {
    let program = locate(&state.settings().r_path)?;
    let query = process::command(&program, ["--version"])
        .stdin(Stdio::null())
        .output();
    let output = timeout(START_LIMIT, query)
        .await
        .map_err(|_| Problem::new(Kind::R, "R did not answer in time."))?
        .map_err(|error| Problem::new(Kind::R, format!("R could not be started: {error}")))?;
    let text = [output.stdout, output.stderr].concat();
    let version = String::from_utf8_lossy(&text)
        .split_whitespace()
        .find(|word| word.starts_with(|character: char| character.is_ascii_digit()))
        .unwrap_or("of an unknown version")
        .to_owned();
    Ok(Status {
        path: program.display().to_string(),
        version: check_version(version)?,
        packages: Vec::new(),
        session: None,
    })
}

/// Name under which a run is registered, so that it can be stopped. The start of R has a name below
/// it and stops with it.
pub const PRACTICE: &str = "practice";

fn busy() -> Problem {
    Problem::new(
        Kind::RBusy,
        "R is still working on another step. Wait until it has finished, or stop it.",
    )
}

/// The learner has to allow the code of an imported package once.
fn check_trust(state: &AppState, package: &Package) -> Result<()> {
    if state.needs_trust(package)? {
        return Err(Problem::new(
            Kind::Untrusted,
            "This package comes from a ZIP file. Its code runs in your R and with your rights on this computer. Allow it only if you know where the file comes from.",
        ));
    }
    Ok(())
}

/// Starts R if necessary and asks for the packages of the practice.
pub async fn status(state: &AppState, package: &Package) -> Result<Status> {
    check_trust(state, package)?;
    // Code of another practice can run for a long time, so the learner should not wait for it.
    if state.is_running(PRACTICE) {
        return Err(busy());
    }
    let name = format!("{PRACTICE}/{}", Uuid::new_v4());
    let running = state.begin(&name).ok_or_else(busy)?;
    match installed(state, package, &running.stop).await {
        Ok(status) => Ok(status),
        Err(End::Failed(problem)) => Err(problem),
        Err(End::Stopped) => Err(Problem::new(Kind::R, "The start of R was stopped.")),
    }
}

async fn installed(
    state: &AppState,
    package: &Package,
    stop: &Notify,
) -> std::result::Result<Status, End> {
    let mut slot = state.practice.lock().await;
    let session = ensure(&mut slot, state, package, stop).await?;
    let names = &package.practice.tasks.packages;
    let versions = async {
        session.send(&Command::Packages(names)).await?;
        loop {
            match session.reports.recv().await {
                Some(Report::Packages { versions }) => break Ok(versions),
                Some(_) => {}
                None => break Err(session.gone()),
            }
        }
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

/// Returns the running session for a package, or starts one. Another package's session ends.
async fn ensure<'a>(
    slot: &'a mut Option<Session>,
    state: &AppState,
    package: &Package,
    stop: &Notify,
) -> std::result::Result<&'a mut Session, End> {
    let usable = match slot.as_mut() {
        Some(session) => session.fits(package) && matches!(session.child.try_wait(), Ok(None)),
        None => false,
    };
    if !usable {
        end(slot).await;
        *slot = Some(Session::start(state, package, stop).await?);
    }
    slot.as_mut()
        .ok_or_else(|| Problem::new(Kind::R, "R could not be started.").into())
}

/// Ends the running session, if there is one.
pub async fn end(slot: &mut Option<Session>) {
    if let Some(session) = slot.take() {
        session.end().await;
    }
}

/// Runs a step. Earlier worked steps run first if they are new, were changed, or if something has
/// changed their results. After a task, its results are compared with the expected ones.
pub async fn run(
    state: &AppState,
    package: &Package,
    label: &str,
    report: impl Fn(Update) + Send,
) -> Result<Outcome> {
    let step = package
        .practice
        .worksheet
        .step(label)
        .ok_or_else(|| Problem::new(Kind::Input, "This step does not exist."))?;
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
    match work.carry_out(step).await {
        Ok(outcome) => Ok(outcome),
        Err(End::Stopped) => Ok(Outcome {
            stopped: true,
            ..Outcome::default()
        }),
        Err(End::Failed(problem)) => Err(problem),
    }
}

/// Everything that a run needs.
struct Work<'a, Send_> {
    state: &'a AppState,
    package: &'a Package,
    workbook: &'a Workbook,
    stop: &'a Notify,
    report: &'a Send_,
}

impl<Send_: Fn(Update) + Send> Work<'_, Send_> {
    fn sheet(&self) -> &Worksheet {
        &self.package.practice.worksheet
    }

    /// Runs the step and everything before it. After a problem, R starts again with the next run.
    async fn carry_out(&self, wanted: &Step) -> std::result::Result<Outcome, End> {
        // The start of R may still be under way
        let mut slot = tokio::select! {
            () = self.stop.notified() => return Err(End::Stopped),
            slot = self.state.practice.lock() => slot,
        };
        let session = ensure(&mut slot, self.state, self.package, self.stop).await?;
        let result = self.run_all(session, wanted).await;
        if result.is_err() {
            end(&mut slot).await;
        }
        result
    }

    async fn run_all(
        &self,
        session: &mut Session,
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
    async fn run_one(
        &self,
        session: &mut Session,
        step: &Step,
        wanted: bool,
    ) -> std::result::Result<bool, End> {
        let label = &step.label;
        let code = self.workbook.text(step);
        let private = step.kind == StepKind::OwnData;
        let package = &self.package.manifest.id;
        if private {
            self.state.with_private(package, |known| known.start(code));
        }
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
        fs::write(session.exchange.join(format!("{label}.R")), code)?;
        let text = session.next_text();
        session
            .send(&Command::Run {
                cell: label,
                width: step.width,
                height: step.height,
                own_area: step.kind != StepKind::Worked,
                delivered: code.trim_end() == step.code.trim_end(),
                text: &text,
            })
            .await?;
        let done = session.follow(self.stop, &text, label, &report).await?;
        let _ = fs::remove_file(session.exchange.join(&text));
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
    async fn check(
        &self,
        session: &mut Session,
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
        fs::write(
            session.exchange.join(format!("{label}.values")),
            format!("{}\n", expressions.join("\n")),
        )?;
        session.send(&Command::Values(label)).await?;
        let values = tokio::select! {
            () = self.stop.notified() => return Err(End::Stopped),
            values = read_values(session) => values,
        };
        let values = values.ok_or_else(|| session.gone())?;
        let judgement = judge(task, &values);
        note_check(self.state, self.package, label, judgement.passed)?;
        Ok(Some(judgement))
    }
}

async fn read_values(session: &mut Session) -> Option<Vec<Calculated>> {
    loop {
        if let Report::Values { values } = session.reports.recv().await? {
            return Some(values);
        }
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

/// Installs the missing packages from CRAN. The output goes to the window.
pub async fn install(
    state: &AppState,
    package: &Package,
    report: impl Fn(Update) + Send,
) -> Result<Status> {
    let current = status(state, package).await?;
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
        let mut slot = state.practice.lock().await;
        let result = async {
            let session = ensure(&mut slot, state, package, &running.stop).await?;
            let text = session.next_text();
            let command = Command::Install {
                packages: &missing,
                text: &text,
            };
            session.send(&command).await?;
            session
                .follow(&running.stop, &text, "installation", &report)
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
    status(state, package).await
}

/// Writes the practice with the learner's code, the second calculation and the data into a new folder
/// and returns it.
pub fn save_copy(package: &Package, workbook: &Workbook, parent: &Path) -> Result<PathBuf> {
    let name = format!("{}-practice", package.manifest.id);
    let folder = (1..100)
        .map(|number| match number {
            1 => parent.join(&name),
            _ => parent.join(format!("{name}-{number}")),
        })
        .find(|folder| !folder.exists())
        .ok_or_else(|| {
            Problem::new(
                Kind::Storage,
                "The folder contains too many copies already.",
            )
        })?;
    let practice = &package.practice;
    storage::write_file(
        &folder.join("practice.Rmd"),
        practice.document_of(workbook).as_bytes(),
    )?;
    let data = practice.data.files.iter().map(|file| file.file.as_str());
    for name in data.chain(["second_route.R"]) {
        let content = package.read(&format!("practice/{name}"))?;
        storage::write_file(&folder.join(name), &content)?;
    }
    Ok(folder)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn example() -> Package {
        let folder =
            Path::new(env!("CARGO_MANIFEST_DIR")).join("../../fixtures/valid/arithmetic-mean");
        Package::load(&folder).expect("the example can be read")
    }

    #[test]
    fn copies_never_replace_each_other() {
        let parent = std::env::temp_dir().join(format!("primer-copy-{}", uuid::Uuid::new_v4()));
        let package = example();
        let first = save_copy(&package, &Workbook::default(), &parent).expect("writable");
        let second = save_copy(&package, &Workbook::default(), &parent).expect("writable");
        assert!(first.ends_with("arithmetic-mean-practice"));
        assert!(second.ends_with("arithmetic-mean-practice-2"));
        assert!(first.join("data/visits.csv").is_file());
        assert!(first.join("second_route.R").is_file());
        let text = fs::read_to_string(second.join("practice.Rmd")).expect("readable");
        assert_eq!(text, package.practice.source);
        fs::remove_dir_all(parent).expect("removable");
    }

    #[test]
    fn a_stated_path_can_be_a_folder_or_a_program() {
        let root = std::env::temp_dir().join(format!("primer-r-{}", uuid::Uuid::new_v4()));
        let program = root.join("bin").join(program_name(cfg!(windows)));
        storage::write_file(&program, b"").expect("writable");
        storage::write_file(&root.join("bin/R.exe"), b"").expect("writable");
        let text = |path: &Path| path.display().to_string();
        assert_eq!(locate(&text(&root)).expect("found"), program);
        assert_eq!(locate(&text(&program)).expect("found"), program);
        assert_eq!(
            locate(&text(&root.join("bin/R.exe"))).expect("found"),
            program
        );
        assert!(locate(&text(&root.join("elsewhere"))).is_err());
        fs::remove_dir_all(root).expect("removable");
    }
}
