//! Commands that keep the copy of the repository up to date.

use std::path::{Path, PathBuf};
use thiserror::Error;

/// Environment for all Git commands. It prevents Git from waiting for input in a console that
/// does not exist. Git Credential Manager can still open its own window for signing in.
pub const ENVIRONMENT: [(&str, &str); 1] = [("GIT_TERMINAL_PROMPT", "0")];

/// The address cannot be used.
#[derive(Debug, Clone, PartialEq, Eq, Error)]
#[error("Please enter an address such as https://github.com/owner/repository.")]
pub struct AddressError;

/// Checks the address of the repository and brings it into its usual form.
pub fn check_address(address: &str) -> Result<String, AddressError> {
    let rest = address
        .trim()
        .trim_end_matches('/')
        .strip_prefix("https://")
        .ok_or(AddressError)?;
    let rest = rest.strip_suffix(".git").unwrap_or(rest);
    let parts: Vec<&str> = rest.split('/').collect();
    let valid = |part: &str| {
        !part.is_empty()
            && !part.starts_with(['-', '.'])
            && part
                .chars()
                .all(|character| character.is_ascii_alphanumeric() || "-_.".contains(character))
    };
    if parts.len() == 3 && parts.iter().all(|part| valid(part)) {
        Ok(format!("https://{}.git", parts.join("/")))
    } else {
        Err(AddressError)
    }
}

/// Whether the folder contains a copy of a repository.
pub fn is_copy(folder: &Path) -> bool {
    folder.join(".git").exists()
}

/// Commands for the first fetch. Only the folder `packages/` is loaded, without its history.
pub fn first_fetch(address: &str, folder: &Path) -> Vec<Vec<String>> {
    let place = folder.to_string_lossy();
    vec![
        words(&[
            "clone",
            "--quiet",
            "--depth",
            "1",
            "--filter=blob:none",
            "--sparse",
            "--config",
            "core.autocrlf=false",
            "--config",
            "core.longpaths=true",
            "--",
            address,
            &place,
        ]),
        packages_only(folder),
    ]
}

/// Commands that load the state on GitHub without changing any file.
pub fn fetch(address: &str, folder: &Path) -> Vec<Vec<String>> {
    vec![
        within(folder, &["remote", "set-url", "origin", address]),
        within(
            folder,
            &["fetch", "--quiet", "--depth", "1", "origin", "HEAD"],
        ),
    ]
}

/// Commands that take over the loaded state. The copy only serves for reading, so nothing in it
/// is worth keeping. This also restores packages whose files have changed.
pub fn take_over(folder: &Path) -> Vec<Vec<String>> {
    vec![
        packages_only(folder),
        within(folder, &["reset", "--quiet", "--hard", "FETCH_HEAD"]),
        within(
            folder,
            &["clean", "--quiet", "--force", "-d", "--", "packages"],
        ),
    ]
}

/// Command that prints the state of the files. It fails if an earlier fetch was interrupted.
pub fn current_state(folder: &Path) -> Vec<String> {
    within(
        folder,
        &["rev-parse", "--verify", "--quiet", "HEAD^{commit}"],
    )
}

/// Command that prints the state that was loaded last.
pub fn loaded_state(folder: &Path) -> Vec<String> {
    within(folder, &["rev-parse", "FETCH_HEAD"])
}

fn packages_only(folder: &Path) -> Vec<String> {
    within(folder, &["sparse-checkout", "set", "packages"])
}

fn within(folder: &Path, list: &[&str]) -> Vec<String> {
    let mut command = words(&["-C", &folder.to_string_lossy()]);
    command.extend(words(list));
    command
}

/// Places where Git for Windows is usually installed, in addition to the search path.
pub fn usual_places(variable: impl Fn(&str) -> Option<String>) -> Vec<PathBuf> {
    [
        ("ProgramFiles", r"Git\cmd\git.exe"),
        ("LOCALAPPDATA", r"Programs\Git\cmd\git.exe"),
        ("USERPROFILE", r"scoop\shims\git.exe"),
    ]
    .into_iter()
    .filter_map(|(name, path)| Some(PathBuf::from(variable(name)?).join(path)))
    .collect()
}

fn words(list: &[&str]) -> Vec<String> {
    list.iter().map(|&word| word.to_owned()).collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn repository_addresses_are_checked() {
        for address in [
            "https://github.com/kalleEF/primer",
            " https://github.com/kalleEF/primer/ ",
            "https://github.com/kalleEF/primer.git",
        ] {
            assert_eq!(
                check_address(address).as_deref(),
                Ok("https://github.com/kalleEF/primer.git")
            );
        }
        for address in [
            "",
            "http://github.com/a/b",
            "https://github.com/a",
            "https://github.com/a/b/tree/main",
            "https://user:secret@github.com/a/b",
            "https://github.com/--upload-pack=x/b",
            "git@github.com:a/b.git",
            "https://github.com/a/b c",
        ] {
            assert_eq!(check_address(address), Err(AddressError), "{address}");
        }
    }
}
