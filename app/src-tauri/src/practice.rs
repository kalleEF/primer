//! The R installation of the computer as the engine of the practices.
//!
//! One R process stays open while the learner works on a practice. The shared crate decides what runs
//! in it.

use crate::process;
use primer_commands::practice::{Bench, End, Engine, Signal, Started, Status, check_version, copy};
use primer_commands::{AppState, Kind, Problem, Result};
use primer_core::Package;
use primer_core::practice::{
    Command, Piece, Printed, RUNNER, Report, Workbook, installation_folders, newest_first,
    program_name, read_report,
};
use primer_core::storage;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Stdio;
use std::sync::{Arc, Mutex, PoisonError};
use std::time::Duration;
use tokio::io::{AsyncBufReadExt, AsyncReadExt, AsyncWriteExt, BufReader};
use tokio::process::{Child, ChildStdin, ChildStdout};
use tokio::sync::{Notify, mpsc};
use tokio::time::{Interval, MissedTickBehavior, interval, timeout};
use uuid::Uuid;

/// Longest time that R may take to start.
const START_LIMIT: Duration = Duration::from_mins(1);

/// Distance between two looks at the text that running code prints.
const LOOK: Duration = Duration::from_millis(100);

/// Number of characters that are kept from the messages of the process itself.
const ERROR_TAIL: usize = 2000;

/// The place for the running session of R.
pub type Practice = Bench<Process>;

/// A running R process.
pub struct Process {
    child: Child,
    input: ChildStdin,
    /// Reports of the script. The channel closes when the process ends.
    reports: mpsc::UnboundedReceiver<Report>,
    errors: Arc<Mutex<String>>,
    /// Folder for code, plots and printed text.
    exchange: PathBuf,
    /// Text that the running command prints, and its file.
    printed: Option<(PathBuf, Printed)>,
    look: Interval,
}

impl Process {
    /// Starts the program. Its script then has to report that it is ready.
    fn launch(state: &AppState, package: &Package) -> std::result::Result<Self, End> {
        let program = locate(&state.settings().r_path)?;
        let folder = state.data.practice(&package.manifest.id);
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
        let mut look = interval(LOOK);
        look.set_missed_tick_behavior(MissedTickBehavior::Delay);
        Ok(Self {
            child,
            input,
            reports,
            errors,
            exchange,
            printed: None,
            look,
        })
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
}

impl Engine for Process {
    type Starter = ();

    async fn start(
        (): &(),
        state: &AppState,
        package: &Package,
        stop: &Notify,
    ) -> std::result::Result<Started<Self>, End> {
        let mut engine = Self::launch(state, package)?;
        let ready = tokio::select! {
            () = stop.notified() => Err(End::Stopped),
            ready = timeout(START_LIMIT, engine.ready()) => {
                ready.ok().flatten().ok_or_else(|| End::Failed(engine.gone()))
            }
        };
        match ready {
            Ok((version, home)) => Ok(Started {
                engine,
                version,
                home,
            }),
            Err(end) => {
                engine.end().await;
                Err(end)
            }
        }
    }

    fn is_alive(&mut self) -> bool {
        matches!(self.child.try_wait(), Ok(None))
    }

    async fn put(&mut self, name: &str, content: &str) -> Result<()> {
        Ok(fs::write(self.exchange.join(name), content)?)
    }

    async fn send(&mut self, command: &Command<'_>) -> Result<()> {
        let line = command.line();
        let sent = async {
            self.input.write_all(line.as_bytes()).await?;
            self.input.flush().await
        };
        sent.await.map_err(|_| self.gone())
    }

    async fn next(&mut self) -> Signal {
        tokio::select! {
            report = self.reports.recv() => report.map_or(Signal::Gone, Signal::Report),
            _ = self.look.tick() => Signal::Look,
        }
    }

    fn open_text(&mut self, name: &str) {
        let path = self.exchange.join(name);
        self.printed = Some((path.clone(), Printed::in_file(path)));
    }

    fn printed(&mut self, end: Option<u64>) -> Piece {
        self.printed
            .as_mut()
            .and_then(|(_, printed)| printed.next(end).ok())
            .unwrap_or_default()
    }

    fn close_text(&mut self) {
        if let Some((path, _)) = self.printed.take() {
            let _ = fs::remove_file(path);
        }
    }

    async fn picture(&mut self, file: &str) -> Option<Vec<u8>> {
        let path = self.exchange.join(Path::new(file).file_name()?);
        let content = fs::read(&path).ok()?;
        let _ = fs::remove_file(path);
        Some(content)
    }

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

    async fn end(mut self) {
        process::end(&mut self.child).await;
        let _ = remove_folder(&self.exchange);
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
    check_version(&version)?;
    Ok(Status {
        path: program.display().to_string(),
        version,
        packages: Vec::new(),
        session: None,
    })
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
    for (name, content) in copy(package, workbook)? {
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
