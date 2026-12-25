//! Fetching the library with Git.

use crate::error::{Kind, Problem, Result};
use crate::process;
use crate::state::AppState;
use primer_core::library::{self, git};
use primer_core::storage;
use std::fs;
use std::path::Path;
use std::time::Duration;
use tokio::time::timeout;

/// Longest duration of a Git command. Signing in for the first time can take a while.
const LIMIT: Duration = Duration::from_mins(5);

/// Fetches the library for the first time or brings it up to date, and reads all packages again.
/// The result tells whether GitHub had anything new.
pub async fn update(state: &AppState) -> Result<bool> {
    let _running = state
        .updating
        .try_lock()
        .map_err(|_| Problem::new(Kind::Git, "The library is already being updated."))?;
    let address = git::check_address(&state.settings().repository)
        .map_err(|error| Problem::new(Kind::Input, error))?;
    let names: &[&str] = if cfg!(windows) {
        &["git.exe"]
    } else {
        &["git"]
    };
    let program = process::find(names, git::usual_places(process::variable))
        .ok_or_else(|| Problem::new(Kind::GitMissing, "Git was not found on this computer."))?;

    let folder = state.data.shelves().library;
    let before = if git::is_copy(&folder) {
        // An interrupted fetch can leave a copy without a valid state. It is fetched again.
        run(&program, &git::current_state(&folder)).await.ok()
    } else {
        None
    };
    let changed = if let Some(before) = before {
        bring_up_to_date(state, &program, &address, &before).await?
    } else {
        fetch_first(state, &program, &address).await?;
        true
    };
    // Files on disk can have changed although GitHub has nothing new.
    state.scan();
    Ok(changed)
}

/// Loads everything into a folder of its own and moves it to its place at the end. An interruption
/// therefore never leaves half a library.
async fn fetch_first(state: &AppState, program: &Path, address: &str) -> Result<()> {
    let folder = state.data.shelves().library;
    let place = state.data.first_fetch();
    fs::create_dir_all(state.data.root())?;
    clear(&place)?;
    for step in git::first_fetch(address, &place) {
        if let Err(problem) = run(program, &step).await {
            let _ = clear(&place);
            return Err(problem);
        }
    }
    clear(&folder)?;
    storage::move_folder(&place, &folder)?;
    Ok(())
}

/// Takes over a new state from GitHub. Released packages are kept until it has released ones again.
async fn bring_up_to_date(
    state: &AppState,
    program: &Path,
    address: &str,
    before: &str,
) -> Result<bool> {
    let shelves = state.data.shelves();
    let folder = &shelves.library;
    for step in git::fetch(address, folder) {
        run(program, &step).await?;
    }
    let changed = run(program, &git::loaded_state(folder)).await? != before;
    if changed {
        library::keep_released(&shelves)?;
    }
    // Without a new state, these commands restore files that were changed or deleted.
    for step in git::take_over(folder) {
        run(program, &step).await?;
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

async fn run(program: &Path, arguments: &[String]) -> Result<String> {
    let mut command = process::command(program, arguments);
    command.envs(git::ENVIRONMENT);
    let output = timeout(LIMIT, command.output())
        .await
        .map_err(|_| Problem::new(Kind::Git, "Git did not answer in time."))?
        .map_err(|error| Problem::new(Kind::Git, format!("Git could not be started: {error}")))?;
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
