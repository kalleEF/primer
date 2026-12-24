//! Fetching the library with Git.

use crate::error::{Kind, Problem, Result};
use crate::process;
use crate::state::AppState;
use primer_core::library::git;
use std::fs;
use std::path::Path;
use std::time::Duration;
use tokio::time::timeout;

/// Longest duration of a Git command. Signing in for the first time can take a while.
const LIMIT: Duration = Duration::from_mins(5);

/// Fetches the library for the first time or brings it up to date. The result tells whether
/// anything has changed.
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

    let folder = state.data.library();
    if !git::is_copy(&folder) {
        // Remains of an interrupted first fetch would block the next attempt.
        if folder.exists() {
            fs::remove_dir_all(&folder)?;
        }
        fs::create_dir_all(state.data.root())?;
        for step in git::first_fetch(&address, &folder) {
            if let Err(problem) = run(&program, &step).await {
                let _ = fs::remove_dir_all(&folder);
                return Err(problem);
            }
        }
        return Ok(true);
    }

    let before = run(&program, &git::current_state(&folder)).await?;
    for step in git::update(&address, &folder) {
        run(&program, &step).await?;
    }
    Ok(before != run(&program, &git::current_state(&folder)).await?)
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
