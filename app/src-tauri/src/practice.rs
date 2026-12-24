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
    Calculated, Command, Judgement, RUNNER, Report, StepKind, Trace, Workbook, has_blank,
    installation_folders, is_supported, judge, newest_first, program_name, read_report,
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
use tokio::sync::Notify;
use tokio::time::timeout;

/// Longest time that R may take to start.
const START_LIMIT: Duration = Duration::from_mins(1);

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

/// A running R process.
pub struct Session {
    package: String,
    version: String,
    child: Child,
    input: ChildStdin,
    output: BufReader<ChildStdout>,
    errors: Arc<Mutex<String>>,
    exchange: PathBuf,
    trace: Trace,
    r_version: String,
    r_home: String,
}

/// Reason why no further report arrives.
enum End {
    /// The learner stopped the run.
    Stopped,
    /// The process ended.
    Gone,
}

impl Session {
    /// Starts R for a package. The data are copied into the working folder of the learner.
    async fn start(state: &AppState, package: &Package) -> Result<Self> {
        let program = locate(&state.settings().r_path)?;
        let id = &package.manifest.id;
        let folder = state.data.practice(id);
        for file in &package.practice.data.files {
            let content = fs::read(package.folder.join("practice").join(&file.file))?;
            storage::write_file(&folder.join(&file.file), &content)?;
        }
        let exchange = state.data.exchange();
        remove_folder(&exchange)?;
        fs::create_dir_all(&exchange)?;
        fs::write(exchange.join("runner.R"), RUNNER)?;
        fs::write(
            exchange.join("folder.txt"),
            format!("{}\n", folder.display()),
        )?;

        let mut command = process::command(&program, ["--no-save", "--no-restore", "runner.R"]);
        let mut child = command
            .current_dir(&exchange)
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .map_err(|error| Problem::new(Kind::R, format!("R could not be started: {error}")))?;
        let missing = || Problem::new(Kind::R, "R could not be connected.");
        let input = child.stdin.take().ok_or_else(missing)?;
        let output = child.stdout.take().ok_or_else(missing)?;
        let errors = Arc::new(Mutex::new(String::new()));
        if let Some(stream) = child.stderr.take() {
            tauri::async_runtime::spawn(collect_errors(stream, Arc::clone(&errors)));
        }
        let mut session = Self {
            package: id.clone(),
            version: package.manifest.version.clone(),
            child,
            input,
            output: BufReader::new(output),
            errors,
            exchange,
            trace: Trace::default(),
            r_version: String::new(),
            r_home: String::new(),
        };

        // A profile of the learner may print something before the script starts.
        let ready = async {
            loop {
                match session.read().await {
                    Some(Report::Ready { version, home }) => break Some((version, home)),
                    Some(_) => {}
                    None => break None,
                }
            }
        };
        let Some((r_version, r_home)) = timeout(START_LIMIT, ready).await.ok().flatten() else {
            let problem = session.ended();
            session.end().await;
            return Err(problem);
        };
        if !is_supported(&r_version) {
            session.end().await;
            return Err(Problem::new(
                Kind::ROutdated,
                format!("The practice needs R 4.1 or newer. Found: R {r_version}."),
            ));
        }
        session.r_version = r_version;
        session.r_home = r_home;
        Ok(session)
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
        sent.await.map_err(|_| self.ended())
    }

    /// Reads the next report. The result is `None` once the process has ended.
    async fn read(&mut self) -> Option<Report> {
        let mut line = Vec::new();
        let length = self.output.read_until(b'\n', &mut line).await.ok()?;
        (length > 0).then(|| {
            let text = String::from_utf8_lossy(&line);
            read_report(text.trim_end_matches(['\r', '\n']))
        })
    }

    /// Reads the next report unless the learner stops the run.
    async fn next(&mut self, stop: &Notify) -> std::result::Result<Report, End> {
        tokio::select! {
            () = stop.notified() => Err(End::Stopped),
            report = self.read() => report.ok_or(End::Gone),
        }
    }

    /// Explains why the process is gone.
    fn ended(&self) -> Problem {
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
        version,
        packages: Vec::new(),
    })
}

/// Starts R if necessary and asks for the packages of the practice.
pub async fn status(state: &AppState, package: &Package) -> Result<Status> {
    let mut slot = state.practice.lock().await;
    let session = ensure(&mut slot, state, package).await?;
    let names = &package.practice.tasks.packages;
    session.send(&Command::Packages(names)).await?;
    let versions = loop {
        match session.read().await {
            Some(Report::Packages { versions }) => break versions,
            Some(_) => {}
            None => {
                let problem = session.ended();
                end(&mut slot).await;
                return Err(problem);
            }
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
    })
}

/// Returns the running session for a package, or starts one. Another package's session ends.
async fn ensure<'a>(
    slot: &'a mut Option<Session>,
    state: &AppState,
    package: &Package,
) -> Result<&'a mut Session> {
    let usable = match slot.as_mut() {
        Some(session) => session.fits(package) && matches!(session.child.try_wait(), Ok(None)),
        None => false,
    };
    if !usable {
        end(slot).await;
        *slot = Some(Session::start(state, package).await?);
    }
    slot.as_mut()
        .ok_or_else(|| Problem::new(Kind::R, "R could not be started."))
}

/// Ends the running session, if there is one.
pub async fn end(slot: &mut Option<Session>) {
    if let Some(session) = slot.take() {
        session.end().await;
    }
}

/// Runs a step. Earlier worked steps run first if they are new or were changed. After a task, its
/// results are compared with the expected ones.
pub async fn run(
    state: &AppState,
    package: &Package,
    label: &str,
    report: impl Fn(Update) + Send,
) -> Result<Outcome> {
    let practice = &package.practice;
    let sheet = &practice.worksheet;
    let wanted = sheet
        .step(label)
        .ok_or_else(|| Problem::new(Kind::Input, "This step does not exist."))?;
    let workbook = state.workbook(&package.manifest.id);
    if wanted.kind == StepKind::Task && has_blank(workbook.text(wanted)) {
        return Err(Problem::new(
            Kind::Input,
            "Replace the blanks (____) with your code first.",
        ));
    }
    let running = state
        .begin(PRACTICE)
        .ok_or_else(|| Problem::new(Kind::Input, "R is still working on another step."))?;
    let mut slot = state.practice.lock().await;
    let session = ensure(&mut slot, state, package).await?;

    let code = |label: &str| {
        sheet
            .step(label)
            .map(|step| workbook.text(step).to_owned())
            .unwrap_or_default()
    };
    for current in session.trace.plan(sheet, &code, label) {
        let Some(step) = sheet.step(&current) else {
            continue;
        };
        let text = code(&current);
        report(Update::Started {
            step: current.clone(),
        });
        fs::write(session.exchange.join(format!("{current}.R")), &text)?;
        session
            .send(&Command::Run {
                cell: &current,
                width: step.width,
                height: step.height,
            })
            .await?;
        let ok = match follow(session, &running.stop, &current, &report).await {
            Ok(ok) => ok,
            Err(End::Stopped) => {
                end(&mut slot).await;
                return Ok(Outcome {
                    stopped: true,
                    ..Outcome::default()
                });
            }
            Err(End::Gone) => {
                let problem = session.ended();
                end(&mut slot).await;
                return Err(problem);
            }
        };
        if step.kind == StepKind::Worked {
            if ok {
                session.trace.note(sheet, &current, &text);
            } else {
                session.trace.forget_from(sheet, &current);
            }
        }
        report(Update::Finished {
            step: current.clone(),
            ok,
        });
        if !ok {
            return Ok(Outcome {
                blocked_by: (current != label).then_some(current),
                ..Outcome::default()
            });
        }
    }

    let judgement = match practice.task(label) {
        Some(task) => {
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
            let Some(values) = read_values(session).await else {
                let problem = session.ended();
                end(&mut slot).await;
                return Err(problem);
            };
            let judgement = judge(task, &values);
            note_check(state, package, label, judgement.passed)?;
            Some(judgement)
        }
        None => None,
    };
    Ok(Outcome {
        ok: true,
        judgement,
        ..Outcome::default()
    })
}

/// Name under which a run is registered, so that it can be stopped.
pub const PRACTICE: &str = "practice";

/// Passes the output of a step on until it is complete.
async fn follow(
    session: &mut Session,
    stop: &Notify,
    label: &str,
    report: &(impl Fn(Update) + Send),
) -> std::result::Result<bool, End> {
    loop {
        let output = |kind, text| {
            report(Update::Output {
                step: label.to_owned(),
                kind,
                text,
            });
        };
        match session.next(stop).await? {
            Report::Text { text } => output(OutputKind::Text, text),
            Report::Message { text } => output(OutputKind::Message, text),
            Report::Warning { text } => output(OutputKind::Warning, text),
            Report::Error { text } => output(OutputKind::Error, text),
            Report::Plot { file } => {
                if let Some(image) = session.plot(&file) {
                    report(Update::Plot {
                        step: label.to_owned(),
                        image,
                    });
                }
            }
            Report::Done { ok } => return Ok(ok),
            Report::Ready { .. } | Report::Values { .. } | Report::Packages { .. } => {}
        }
    }
}

async fn read_values(session: &mut Session) -> Option<Vec<Calculated>> {
    loop {
        if let Report::Values { values } = session.read().await? {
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
    let running = state
        .begin(PRACTICE)
        .ok_or_else(|| Problem::new(Kind::Input, "R is still working on another step."))?;
    {
        let mut slot = state.practice.lock().await;
        let session = ensure(&mut slot, state, package).await?;
        session.send(&Command::Install(&missing)).await?;
        match follow(session, &running.stop, "installation", &report).await {
            Ok(_) => {}
            Err(End::Stopped) => end(&mut slot).await,
            Err(End::Gone) => {
                let problem = session.ended();
                end(&mut slot).await;
                return Err(problem);
            }
        }
    }
    status(state, package).await
}

/// Writes the practice with the learner's code and the data into a new folder and returns it.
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
    for file in &practice.data.files {
        let content = fs::read(package.folder.join("practice").join(&file.file))?;
        storage::write_file(&folder.join(&file.file), &content)?;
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
