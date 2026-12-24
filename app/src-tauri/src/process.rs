//! Finding and starting other programs.

use std::env;
use std::ffi::OsStr;
use std::path::{Path, PathBuf};
use tokio::process::Command;

/// Searches a program in the search path and then in its usual places.
pub fn find(names: &[&str], usual_places: Vec<PathBuf>) -> Option<PathBuf> {
    let path = env::var_os("PATH").unwrap_or_default();
    env::split_paths(&path)
        .flat_map(|folder| names.iter().map(move |name| folder.join(name)))
        .chain(usual_places)
        .find(|candidate| candidate.is_file())
}

/// Reads an environment variable as text.
pub fn variable(name: &str) -> Option<String> {
    env::var(name).ok().filter(|value| !value.is_empty())
}

/// Prepares a program without a console window. It ends when the handle is dropped.
pub fn command<Arguments, Argument>(program: &Path, arguments: Arguments) -> Command
where
    Arguments: IntoIterator<Item = Argument>,
    Argument: AsRef<OsStr>,
{
    let mut command = Command::new(program);
    command.args(arguments).kill_on_drop(true);
    #[cfg(windows)]
    {
        const CREATE_NO_WINDOW: u32 = 0x0800_0000;
        command.creation_flags(CREATE_NO_WINDOW);
    }
    command
}

/// Ends a program together with the programs it has started. On Windows, `claude.cmd` only starts
/// the real program, which would otherwise go on working.
pub async fn end(child: &mut tokio::process::Child) {
    #[cfg(windows)]
    if let Some(id) = child.id() {
        let taskkill = variable("SystemRoot").map_or_else(
            || PathBuf::from("taskkill.exe"),
            |root| Path::new(&root).join(r"System32\taskkill.exe"),
        );
        let _ = command(&taskkill, ["/PID", &id.to_string(), "/T", "/F"])
            .output()
            .await;
    }
    let _ = child.kill().await;
}
