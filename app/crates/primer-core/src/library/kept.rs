//! Released versions that stay open while the repository has a version in preparation.

use super::{Entry, Origin, Shelves, package_folders};
use crate::package::Package;
use crate::storage;
use std::fs;
use std::io;
use std::path::Path;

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
pub(super) fn replace_folder(new: &Path, target: &Path, workspace: &Path) -> io::Result<()> {
    if target.exists() {
        storage::move_folder(target, &workspace.join("previous"))?;
    }
    storage::move_folder(new, target)
}
