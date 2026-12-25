//! Finding, starting and ending other programs.

use std::env;
use std::ffi::OsStr;
use std::io;
use std::path::{Path, PathBuf};
use tokio::process::{Child, Command};

/// Searches a program in the search path and then in its usual places.
pub fn find(names: &[&str], usual_places: Vec<PathBuf>) -> Option<PathBuf> {
    let path = env::var_os("PATH").unwrap_or_default();
    env::split_paths(&path)
        // An empty or relative entry would start whatever lies in the current folder.
        .filter(|folder| folder.is_absolute())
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

/// Starts a program that works for a longer time. On Windows, it ends together with this program,
/// also after a crash.
pub fn spawn(command: &mut Command) -> io::Result<Child> {
    let child = command.spawn()?;
    #[cfg(windows)]
    if let (Some(group), Some(handle)) = (GROUP.as_ref(), child.raw_handle()) {
        // If Windows refuses this, the program is still ended in the usual way.
        let _ = group.assign_process(handle as isize);
    }
    Ok(child)
}

/// All programs of [`spawn`]. Windows ends them when the last handle of the group is closed, and it
/// closes all handles when a program ends for whatever reason.
#[cfg(windows)]
static GROUP: std::sync::LazyLock<Option<win32job::Job>> = std::sync::LazyLock::new(|| {
    let mut limits = win32job::ExtendedLimitInfo::new();
    limits.limit_kill_on_job_close();
    win32job::Job::create_with_limit_info(&limits).ok()
});

/// Ends a program together with the programs it has started. On Windows, `claude.cmd` only starts
/// the real program, which would otherwise go on working.
pub async fn end(child: &mut Child) {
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
