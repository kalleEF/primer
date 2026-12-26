//! Location of the learner's data and safe writing of files.

use crate::library::Shelves;
use crate::quiz::Mode;
use serde::Serialize;
use serde::de::DeserializeOwned;
use std::fs;
use std::io::{self, Write};
use std::path::{Path, PathBuf};
use std::thread;
use std::time::Duration;

/// Folder with all data of the application.
#[derive(Debug, Clone)]
pub struct DataFolder {
    root: PathBuf,
}

impl DataFolder {
    /// Uses `root` as data folder.
    pub fn new(root: PathBuf) -> Self {
        Self { root }
    }

    /// The folder itself.
    pub fn root(&self) -> &Path {
        &self.root
    }

    /// Settings.
    pub fn settings(&self) -> PathBuf {
        self.root.join("settings.json")
    }

    /// Record of learning events.
    pub fn progress(&self) -> PathBuf {
        self.root.join("progress.jsonl")
    }

    /// The learner's remarks on all packages.
    pub fn remarks(&self) -> PathBuf {
        self.root.join("remarks.json")
    }

    /// Latest quiz or refresher of a package.
    pub fn session(&self, package: &str, mode: Mode) -> PathBuf {
        let mode = match mode {
            Mode::Quiz => "quiz",
            Mode::Refresh => "refresher",
        };
        self.root
            .join("sessions")
            .join(format!("{package}.{mode}.json"))
    }

    /// Code and tasks of the R practice of a package.
    pub fn workbook(&self, package: &str) -> PathBuf {
        self.root.join("practice").join(format!("{package}.json"))
    }

    /// Working folder of R, with a copy of the data.
    pub fn practice(&self, package: &str) -> PathBuf {
        self.root.join("practice").join(package)
    }

    /// Folder for the exchange with R. It is deleted when the R session ends.
    pub fn exchange(&self) -> PathBuf {
        self.root.join("practice").join(".exchange")
    }

    /// Conversation with the tutor about a package.
    pub fn conversation(&self, package: &str) -> PathBuf {
        self.root
            .join("conversations")
            .join(format!("{package}.json"))
    }

    /// Folders in which packages lie.
    pub fn shelves(&self) -> Shelves {
        Shelves {
            library: self.root.join("library"),
            kept: self.root.join("kept"),
            imported: self.root.join("imported"),
        }
    }

    /// Place for the first fetch of the library until it is complete.
    pub fn first_fetch(&self) -> PathBuf {
        self.root.join(".library-new")
    }

    /// Empty working folder of the tutor.
    pub fn tutor(&self) -> PathBuf {
        self.root.join("tutor")
    }

    /// Instructions that are passed to the tutor.
    pub fn instructions(&self, name: &str) -> PathBuf {
        self.root.join("instructions").join(format!("{name}.md"))
    }
}

/// Writes a file completely or not at all: first to a temporary file in the same folder, then by
/// renaming it.
pub fn write_file(path: &Path, content: &[u8]) -> io::Result<()> {
    let folder = path.parent().unwrap_or_else(|| Path::new("."));
    fs::create_dir_all(folder)?;
    let mut file = tempfile::NamedTempFile::new_in(folder)?;
    file.write_all(content)?;
    file.as_file().sync_all()?;
    file.persist(path).map_err(|error| error.error)?;
    Ok(())
}

/// Writes a value as JSON.
pub fn write_json<T: Serialize>(path: &Path, value: &T) -> io::Result<()> {
    write_file(path, &serde_json::to_vec_pretty(value)?)
}

/// Reads a JSON file. A missing file is `None`; a damaged file is an error.
pub fn read_json<T: DeserializeOwned>(path: &Path) -> io::Result<Option<T>> {
    match fs::read(path) {
        Ok(content) => Ok(Some(serde_json::from_slice(&content)?)),
        Err(error) if error.kind() == io::ErrorKind::NotFound => Ok(None),
        Err(error) => Err(error),
    }
}

/// Renames an unreadable file, so that nothing overwrites it. The result is its new place.
pub fn set_aside(path: &Path) -> io::Result<PathBuf> {
    let name = path.file_stem().unwrap_or_default().to_string_lossy();
    let mut number = 1;
    loop {
        let place = path.with_file_name(format!("{name}.unreadable-{number}.json"));
        if !place.exists() {
            fs::rename(path, &place)?;
            return Ok(place);
        }
        number += 1;
    }
}

/// Renames a folder. On Windows, a virus scanner can hold new files for a moment, so a refusal is
/// not final.
pub fn move_folder(from: &Path, to: &Path) -> io::Result<()> {
    for _ in 0..20 {
        match fs::rename(from, to) {
            Err(error) if error.kind() == io::ErrorKind::PermissionDenied => {
                thread::sleep(Duration::from_millis(100));
            }
            result => return result,
        }
    }
    fs::rename(from, to)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn files_are_replaced_as_a_whole() {
        let folder = tempfile::tempdir().expect("temporary folder");
        let path = folder.path().join("a/b.json");
        assert_eq!(read_json::<Vec<u8>>(&path).expect("missing is fine"), None);
        write_json(&path, &vec![1, 2, 3]).expect("writable");
        write_json(&path, &vec![4]).expect("replaceable");
        assert_eq!(
            read_json::<Vec<u8>>(&path).expect("readable"),
            Some(vec![4])
        );
        assert_eq!(
            fs::read_dir(folder.path().join("a"))
                .expect("folder")
                .count(),
            1
        );
    }

    #[test]
    fn damaged_files_are_errors() {
        let folder = tempfile::tempdir().expect("temporary folder");
        let path = folder.path().join("b.json");
        fs::write(&path, "{").expect("writable");
        assert!(read_json::<Vec<u8>>(&path).is_err());

        let place = set_aside(&path).expect("can be renamed");
        assert!(place.ends_with("b.unreadable-1.json") && !path.exists());
        fs::write(&path, "[").expect("writable");
        let place = set_aside(&path).expect("can be renamed");
        assert!(place.ends_with("b.unreadable-2.json"));
    }
}
