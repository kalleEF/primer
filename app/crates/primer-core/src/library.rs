//! The library: packages on disk, ZIP import and Git commands.

use crate::package::{
    IGNORED_FILES, Issue, MAX_FILE_BYTES, MAX_PACKAGE_BYTES, Manifest, Package, Release,
};
use crate::storage;
use serde::Serialize;
use std::cmp::Reverse;
use std::collections::BTreeMap;
use std::fs::{self, File};
use std::io::{self, Read};
use std::path::{Path, PathBuf};
use thiserror::Error;

/// Where a package comes from.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Origin {
    /// The repository on GitHub.
    GitHub,
    /// A ZIP file.
    Imported,
}

/// Folders in which packages lie.
#[derive(Debug, Clone)]
pub struct Shelves {
    /// Copy of the repository.
    pub library: PathBuf,
    /// Released versions that the repository has replaced by a version in preparation.
    pub kept: PathBuf,
    /// Packages from ZIP files.
    pub imported: PathBuf,
}

/// A package of the library.
#[derive(Debug, Clone)]
pub struct Entry {
    /// Name of the folder, which is the package identifier.
    pub id: String,
    /// Origin of the package.
    pub origin: Origin,
    /// The package, or the reasons why it cannot be read.
    pub package: Result<Box<Package>, Vec<Issue>>,
    /// Newer version that is not open yet.
    pub upcoming: Option<Upcoming>,
}

/// Newer version of a package that is not open yet.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Upcoming {
    /// Version, or `None` if the package cannot be read.
    pub version: Option<String>,
    /// Why it is closed, or `None` if the package cannot be read.
    pub release: Option<Release>,
    /// Reasons why the package cannot be read.
    pub issues: Vec<Issue>,
}

impl Entry {
    fn load(folder: &Path, id: &str, origin: Origin) -> Self {
        Self {
            id: id.to_owned(),
            origin,
            package: Package::load(&folder.join(id)).map(Box::new),
            upcoming: None,
        }
    }

    /// Title of the package, or its identifier if it cannot be read.
    pub fn title(&self) -> String {
        self.package.as_ref().map_or_else(
            |_| self.id.clone(),
            |package| package.manifest.title.clone(),
        )
    }

    /// Whether the package is open for learning.
    pub fn is_open(&self) -> bool {
        self.package
            .as_ref()
            .is_ok_and(|package| package.release().is_open())
    }

    fn version(&self) -> (u64, u64, u64) {
        self.package
            .as_ref()
            .map_or((0, 0, 0), |package| version_key(&package.manifest.version))
    }

    /// Whether the version is newer than an open one. A package on GitHub that cannot be read counts
    /// as newer, because it usually belongs to a later version of the program.
    fn is_newer_than(&self, open: &Self) -> bool {
        match self.package {
            Ok(_) => self.version() > open.version(),
            Err(_) => self.origin == Origin::GitHub,
        }
    }

    fn announce(&self) -> Upcoming {
        let package = self.package.as_ref();
        Upcoming {
            version: package.ok().map(|known| known.manifest.version.clone()),
            release: package.ok().map(|known| known.release()),
            issues: package.err().cloned().unwrap_or_default(),
        }
    }
}

/// Reads all packages, sorted by title. If a package exists more than once, a released version is
/// preferred, then the higher number, then the one from GitHub.
pub fn scan(shelves: &Shelves) -> Vec<Entry> {
    let mut found: BTreeMap<String, Vec<Entry>> = BTreeMap::new();
    for (folder, origin) in [
        (shelves.library.join("packages"), Origin::GitHub),
        (shelves.kept.clone(), Origin::GitHub),
        (shelves.imported.clone(), Origin::Imported),
    ] {
        for id in package_folders(&folder) {
            let entry = Entry::load(&folder, &id, origin);
            found.entry(id).or_default().push(entry);
        }
    }
    let mut entries: Vec<Entry> = found.into_values().filter_map(choose).collect();
    entries.sort_by_key(|entry| {
        entry.package.as_ref().map_or_else(
            |_| entry.id.clone(),
            |package| package.manifest.title.to_lowercase(),
        )
    });
    entries
}

/// Chooses among several versions of a package. A newer one that is still closed is announced.
fn choose(mut versions: Vec<Entry>) -> Option<Entry> {
    // The sort is stable, so equal versions keep the order of the shelves.
    versions.sort_by_key(|entry| Reverse((entry.is_open(), entry.version())));
    let mut versions = versions.into_iter();
    let mut chosen = versions.next()?;
    if chosen.is_open() {
        chosen.upcoming = versions
            .find(|other| other.is_newer_than(&chosen))
            .map(|other| other.announce());
    }
    Some(chosen)
}

/// Copies every released package of the library to the shelf of kept versions. This happens before
/// the library takes over a new state from GitHub, which may contain a version in preparation.
pub fn keep_released(shelves: &Shelves) -> io::Result<()> {
    let folder = shelves.library.join("packages");
    for id in package_folders(&folder) {
        if let Ok(package) = Package::load(&folder.join(&id))
            && package.release().is_open()
        {
            fs::create_dir_all(&shelves.kept)?;
            let workspace = tempfile::Builder::new()
                .prefix(".keep-")
                .tempdir_in(&shelves.kept)?;
            let copy = workspace.path().join(&id);
            copy_folder(&package.folder, &copy)?;
            replace_folder(&copy, &shelves.kept.join(&id), workspace.path())?;
        }
    }
    Ok(())
}

/// Removes kept versions that are no longer needed: the library has a released version again, or the
/// package has left the repository.
pub fn drop_superseded(shelves: &Shelves) -> io::Result<()> {
    let folder = shelves.library.join("packages");
    for id in package_folders(&shelves.kept) {
        let current = Entry::load(&folder, &id, Origin::GitHub);
        if current.is_open() || !folder.join(&id).exists() {
            fs::remove_dir_all(shelves.kept.join(&id))?;
        }
    }
    Ok(())
}

fn copy_folder(from: &Path, to: &Path) -> io::Result<()> {
    fs::create_dir_all(to)?;
    for entry in fs::read_dir(from)? {
        let entry = entry?;
        let target = to.join(entry.file_name());
        if entry.file_type()?.is_dir() {
            copy_folder(&entry.path(), &target)?;
        } else {
            fs::copy(entry.path(), target)?;
        }
    }
    Ok(())
}

/// Puts a folder in the place of another one. The earlier one moves to a temporary folder first, so
/// the place is never half filled.
fn replace_folder(new: &Path, target: &Path, workspace: &Path) -> io::Result<()> {
    if target.exists() {
        storage::move_folder(target, &workspace.join("previous"))?;
    }
    storage::move_folder(new, target)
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

    replace_folder(&staged, &imported.join(&id), workspace.path())?;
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
