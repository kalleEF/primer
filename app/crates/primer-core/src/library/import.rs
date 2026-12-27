//! Import of a package from a ZIP file.

use super::kept::replace_folder;
use crate::package::{IGNORED_FILES, Issue, MAX_FILE_BYTES, MAX_PACKAGE_BYTES, Manifest, Package};
use std::collections::BTreeMap;
use std::fs::{self, File};
use std::io::{self, Read};
use std::path::Path;
use thiserror::Error;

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
