//! The library: packages on disk, ZIP import and Git commands.

use crate::package::{IGNORED_FILES, Issue, MAX_FILE_BYTES, MAX_PACKAGE_BYTES, Manifest, Package};
use serde::Serialize;
use std::collections::BTreeMap;
use std::fs::{self, File};
use std::io::{self, Read};
use std::path::{Path, PathBuf};
use thiserror::Error;

/// Where a package comes from.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Origin {
    /// The copy of the repository on GitHub.
    GitHub,
    /// A ZIP file.
    Imported,
}

/// A folder of the library.
#[derive(Debug, Clone)]
pub struct Entry {
    /// Name of the folder, which is the package identifier.
    pub id: String,
    /// Origin of the package.
    pub origin: Origin,
    /// The package, or the reasons why it cannot be read.
    pub package: Result<Box<Package>, Vec<Issue>>,
}

impl Entry {
    /// A released package is more useful than a newer one in preparation.
    fn rank(&self) -> (bool, (u64, u64, u64)) {
        self.package.as_ref().map_or_else(
            |_| <_>::default(),
            |package| {
                (
                    package.release().is_open(),
                    version_key(&package.manifest.version),
                )
            },
        )
    }
}

/// Reads all packages, sorted by title. If a package exists in both places, a released one is
/// preferred, then the higher version; with equal versions, the one from GitHub is used.
pub fn scan(library: &Path, imported: &Path) -> Vec<Entry> {
    let mut entries: BTreeMap<String, Entry> = BTreeMap::new();
    for (folder, origin) in [
        (library.join("packages"), Origin::GitHub),
        (imported.to_owned(), Origin::Imported),
    ] {
        for id in package_folders(&folder) {
            let package = Package::load(&folder.join(&id)).map(Box::new);
            let entry = Entry {
                id: id.clone(),
                origin,
                package,
            };
            match entries.get(&id) {
                Some(known) if known.rank() >= entry.rank() => {}
                _ => {
                    entries.insert(id, entry);
                }
            }
        }
    }
    let mut entries: Vec<Entry> = entries.into_values().collect();
    entries.sort_by_key(|entry| {
        entry.package.as_ref().map_or_else(
            |_| entry.id.clone(),
            |package| package.manifest.title.to_lowercase(),
        )
    });
    entries
}

fn package_folders(folder: &Path) -> Vec<String> {
    let Ok(entries) = fs::read_dir(folder) else {
        return Vec::new();
    };
    entries
        .flatten()
        .filter(|entry| entry.file_type().is_ok_and(|kind| kind.is_dir()))
        .filter_map(|entry| entry.file_name().into_string().ok())
        .filter(|name| Package::is_valid_id(name))
        .collect()
}

/// Turns `1.2.3` into a value that can be compared.
fn version_key(version: &str) -> (u64, u64, u64) {
    let mut numbers = version.split('.').map(|number| number.parse().unwrap_or(0));
    let mut next = || numbers.next().unwrap_or(0);
    (next(), next(), next())
}

// ---------------------------------------------------------------------------------------------
// ZIP import
// ---------------------------------------------------------------------------------------------

/// Reason why a ZIP file cannot be imported.
#[derive(Debug, Error)]
pub enum ImportError {
    /// The file cannot be read as a ZIP file.
    #[error("The file is not a readable ZIP file: {0}")]
    Archive(#[from] zip::result::ZipError),
    /// Reading or writing failed.
    #[error("Reading or writing failed: {0}")]
    Io(#[from] io::Error),
    /// The file contains no package or more than one.
    #[error("The ZIP file must contain exactly one package. Found: {0}")]
    PackageCount(usize),
    /// A path leads out of the target folder or does not belong to the package.
    #[error("The ZIP file contains the unexpected path \"{0}\".")]
    Path(String),
    /// The content is too large.
    #[error("The package in the ZIP file is too large.")]
    Size,
    /// `package.json` has no usable identifier.
    #[error("The package has no valid identifier.")]
    Identifier,
    /// The package breaks the format.
    #[error("The package cannot be read: {}", list(.0))]
    Invalid(Vec<Issue>),
}

fn list(issues: &[Issue]) -> String {
    issues
        .iter()
        .take(3)
        .map(ToString::to_string)
        .collect::<Vec<_>>()
        .join("; ")
}

/// Imports a package from a ZIP file and returns its identifier. An earlier import of the same
/// package is replaced.
pub fn import_zip(archive: &Path, imported: &Path) -> Result<String, ImportError> {
    let files = read_archive(archive)?;
    let manifest = files
        .get("package.json")
        .ok_or(ImportError::PackageCount(0))?;
    let id = serde_json::from_slice::<Manifest>(manifest)
        .ok()
        .map(|manifest| manifest.id)
        .filter(|id| Package::is_valid_id(id))
        .ok_or(ImportError::Identifier)?;

    fs::create_dir_all(imported)?;
    let workspace = tempfile::Builder::new()
        .prefix(".import-")
        .tempdir_in(imported)?;
    let staged = workspace.path().join(&id);
    for (name, content) in &files {
        let target = staged.join(name);
        if let Some(parent) = target.parent() {
            fs::create_dir_all(parent)?;
        }
        fs::write(target, content)?;
    }
    Package::load(&staged).map_err(ImportError::Invalid)?;

    let target = imported.join(&id);
    if target.exists() {
        fs::rename(&target, workspace.path().join("previous"))?;
    }
    fs::rename(&staged, &target)?;
    Ok(id)
}

/// Reads the files of the only package in a ZIP file. Paths are relative to the package.
fn read_archive(path: &Path) -> Result<BTreeMap<String, Vec<u8>>, ImportError> {
    let mut archive = zip::ZipArchive::new(File::open(path)?)?;
    let mut files: BTreeMap<String, Vec<u8>> = BTreeMap::new();
    let mut total: u64 = 0;
    for index in 0..archive.len() {
        let mut file = archive.by_index(index)?;
        let name = file.name()?.replace('\\', "/");
        if file.is_dir() || ignored(&name) {
            continue;
        }
        if file.enclosed_name().is_none()
            || name.split('/').any(|part| part.is_empty() || part == "..")
        {
            return Err(ImportError::Path(name));
        }
        // The size stated in the archive can be wrong, so the limit applies to the data itself.
        let mut content = Vec::new();
        file.by_ref()
            .take(MAX_FILE_BYTES + 1)
            .read_to_end(&mut content)?;
        total += content.len() as u64;
        if content.len() as u64 > MAX_FILE_BYTES || total > MAX_PACKAGE_BYTES {
            return Err(ImportError::Size);
        }
        files.insert(name, content);
    }

    let roots: Vec<String> = files
        .keys()
        .filter_map(|name| name.strip_suffix("package.json"))
        .filter(|root| root.is_empty() || root.ends_with('/'))
        .map(str::to_owned)
        .collect();
    let [root] = roots.as_slice() else {
        return Err(ImportError::PackageCount(roots.len()));
    };
    files
        .into_iter()
        .map(|(name, content)| match name.strip_prefix(root.as_str()) {
            Some(relative) if crate::package::belongs_to_format(relative) => {
                Ok((relative.to_owned(), content))
            }
            _ => Err(ImportError::Path(name)),
        })
        .collect()
}

fn ignored(name: &str) -> bool {
    name.starts_with("__MACOSX/")
        || name
            .rsplit('/')
            .next()
            .is_some_and(|file| IGNORED_FILES.contains(&file))
}

// ---------------------------------------------------------------------------------------------
// Git
// ---------------------------------------------------------------------------------------------

/// Commands that keep the copy of the repository up to date.
pub mod git {
    use super::{Path, PathBuf};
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
        let folder = folder.to_string_lossy().into_owned();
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
                &folder,
            ]),
            words(&["-C", &folder, "sparse-checkout", "set", "packages"]),
        ]
    }

    /// Commands for an update. The copy only serves for reading, so it simply takes over the
    /// state on GitHub. This also restores packages whose files have changed.
    pub fn update(address: &str, folder: &Path) -> Vec<Vec<String>> {
        let folder = folder.to_string_lossy().into_owned();
        vec![
            words(&["-C", &folder, "remote", "set-url", "origin", address]),
            words(&[
                "-C", &folder, "fetch", "--quiet", "--depth", "1", "origin", "HEAD",
            ]),
            words(&["-C", &folder, "reset", "--quiet", "--hard", "FETCH_HEAD"]),
            words(&[
                "-C", &folder, "clean", "--quiet", "--force", "-d", "--", "packages",
            ]),
        ]
    }

    /// Command that prints the current state, used to notice whether an update brought changes.
    pub fn current_state(folder: &Path) -> Vec<String> {
        words(&["-C", &folder.to_string_lossy(), "rev-parse", "HEAD"])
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
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn versions_are_compared_by_number() {
        assert!(version_key("1.10.0") > version_key("1.9.3"));
        assert!(version_key("2.0.0") > version_key("1.99.99"));
    }

    #[test]
    fn repository_addresses_are_checked() {
        for address in [
            "https://github.com/kalleEF/primer",
            " https://github.com/kalleEF/primer/ ",
            "https://github.com/kalleEF/primer.git",
        ] {
            assert_eq!(
                git::check_address(address).as_deref(),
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
            assert_eq!(
                git::check_address(address),
                Err(git::AddressError),
                "{address}"
            );
        }
    }
}
