//! Fetching the library with Git.

use crate::error::{Kind, Problem, Result};
use crate::process;
use crate::state::AppState;
use primer_core::library::{self, git};
use primer_core::storage;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Stdio;
use std::time::Duration;
use tokio::sync::Notify;
use tokio::time::timeout;

/// Longest duration of a Git command. Signing in for the first time can take a while.
const LIMIT: Duration = Duration::from_mins(5);

/// Fetches the library for the first time or brings it up to date, and reads all packages again.
/// The result tells whether GitHub had anything new.
pub async fn update(state: &AppState) -> Result<bool> {
    let running = state
        .begin("library")
        .ok_or_else(|| Problem::new(Kind::Git, "The library is already being updated."))?;
    let address = git::check_address(&state.settings().repository)
        .map_err(|error| Problem::new(Kind::Input, error))?;
    let names: &[&str] = if cfg!(windows) {
        &["git.exe"]
    } else {
        &["git"]
    };
    let program = process::find(names, git::usual_places(process::variable))
        .ok_or_else(|| Problem::new(Kind::GitMissing, "Git was not found on this computer."))?;
    let git = Git {
        program,
        address,
        stop: &running.stop,
    };

    let folder = state.data.shelves().library;
    let before = if git::is_copy(&folder) {
        // An interrupted fetch can leave a copy without a valid state. It is fetched again.
        git.run(&git::current_state(&folder)).await.ok()
    } else {
        None
    };
    let changed = if let Some(before) = before {
        bring_up_to_date(state, &git, &before).await?
    } else {
        fetch_first(state, &git).await?;
        true
    };
    // Files on disk can have changed although GitHub has nothing new.
    state.scan();
    Ok(changed)
}

/// Loads everything into a folder of its own and moves it to its place at the end. An interruption
/// therefore never leaves half a library.
async fn fetch_first(state: &AppState, git: &Git<'_>) -> Result<()> {
    let folder = state.data.shelves().library;
    let place = state.data.first_fetch();
    fs::create_dir_all(state.data.root())?;
    clear(&place)?;
    for step in git::first_fetch(&git.address, &place) {
        if let Err(problem) = git.run(&step).await {
            let _ = clear(&place);
            return Err(problem);
        }
    }
    clear(&folder)?;
    storage::move_folder(&place, &folder)?;
    Ok(())
}

/// Takes over a new state from GitHub. Released packages are kept until it has released ones again.
async fn bring_up_to_date(state: &AppState, git: &Git<'_>, before: &str) -> Result<bool> {
    let shelves = state.data.shelves();
    let folder = &shelves.library;
    for step in git::fetch(&git.address, folder) {
        git.run(&step).await?;
    }
    let changed = git.run(&git::loaded_state(folder)).await? != before;
    if changed {
        library::keep_released(&shelves)?;
    }
    // Without a new state, these commands restore files that were changed or deleted.
    for step in git::take_over(folder) {
        git.run(&step).await?;
    }
    library::drop_superseded(&shelves)?;
    Ok(changed)
}

fn clear(folder: &Path) -> std::io::Result<()> {
    if folder.exists() {
        fs::remove_dir_all(folder)?;
    }
    Ok(())
}

/// Git with the address of the library.
struct Git<'a> {
    program: PathBuf,
    address: String,
    /// Receives a notification when the program ends.
    stop: &'a Notify,
}

impl Git<'_> {
    async fn run(&self, arguments: &[String]) -> Result<String> {
        let mut command = process::command(&self.program, arguments);
        command
            .envs(git::ENVIRONMENT)
            .stdin(Stdio::null())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped());
        let failed = |error| Problem::new(Kind::Git, format!("Git could not be started: {error}"));
        let child = process::spawn(&mut command).map_err(failed)?;
        let output = tokio::select! {
            () = self.stop.notified() => {
                return Err(Problem::new(Kind::Git, "The update of the library was stopped."));
            }
            output = timeout(LIMIT, child.wait_with_output()) => output
                .map_err(|_| Problem::new(Kind::Git, "Git did not answer in time."))?
                .map_err(failed)?,
        };
        if output.status.success() {
            return Ok(String::from_utf8_lossy(&output.stdout).trim().to_owned());
        }
        let text = String::from_utf8_lossy(&output.stderr);
        let message = text.trim();
        Err(Problem::new(
            Kind::Git,
            if message.is_empty() {
                "Git reported an error without details."
            } else {
                message
            },
        ))
    }
}
