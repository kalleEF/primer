//! The learner's files.
//!
//! The program for Windows keeps them on the disk. The web app has none: it keeps them in memory, and
//! the page copies every change into the storage of the browser.

#[cfg(not(target_family = "wasm"))]
pub use disk::{append, exists, read, rename, replace};

#[cfg(target_family = "wasm")]
pub use shared::{append, exists, fill, read, rename, replace, take_changes};

/// Files on the disk.
#[cfg(not(target_family = "wasm"))]
mod disk {
    use std::fs::{self, OpenOptions};
    use std::io::{self, Write};
    use std::path::Path;

    /// Reads a file.
    pub fn read(path: &Path) -> io::Result<Vec<u8>> {
        fs::read(path)
    }

    /// Writes a file completely or not at all: first to a temporary file in the same folder, then by
    /// renaming it.
    pub fn replace(path: &Path, content: &[u8]) -> io::Result<()> {
        let folder = path.parent().unwrap_or_else(|| Path::new("."));
        fs::create_dir_all(folder)?;
        let mut file = tempfile::NamedTempFile::new_in(folder)?;
        file.write_all(content)?;
        file.as_file().sync_all()?;
        file.persist(path).map_err(|error| error.error)?;
        Ok(())
    }

    /// Adds content to the end of a file, which is created if it is missing.
    pub fn append(path: &Path, content: &[u8]) -> io::Result<()> {
        if let Some(folder) = path.parent() {
            fs::create_dir_all(folder)?;
        }
        let mut file = OpenOptions::new().create(true).append(true).open(path)?;
        file.write_all(content)?;
        file.sync_data()
    }

    /// Gives a file another name.
    pub fn rename(from: &Path, to: &Path) -> io::Result<()> {
        fs::rename(from, to)
    }

    /// Whether there is a file or folder with this name.
    pub fn exists(path: &Path) -> bool {
        path.exists()
    }
}

/// Files in memory.
#[cfg(any(test, target_family = "wasm"))]
mod memory {
    use std::collections::{BTreeMap, BTreeSet};
    use std::io;
    use std::path::{Path, PathBuf};

    /// All files by path, and the paths whose content has changed since the page last asked.
    #[derive(Debug, Default)]
    pub struct Memory {
        files: BTreeMap<PathBuf, Vec<u8>>,
        changed: BTreeSet<PathBuf>,
    }

    impl Memory {
        /// An empty store.
        pub const fn new() -> Self {
            Self {
                files: BTreeMap::new(),
                changed: BTreeSet::new(),
            }
        }

        /// Starts with files from an earlier visit.
        pub fn fill(&mut self, files: BTreeMap<PathBuf, Vec<u8>>) {
            self.files = files;
            self.changed.clear();
        }

        /// Hands over all changes since the last call: the new content, or `None` for a file that no
        /// longer exists.
        pub fn take_changes(&mut self) -> Vec<(PathBuf, Option<Vec<u8>>)> {
            std::mem::take(&mut self.changed)
                .into_iter()
                .map(|path| {
                    let content = self.files.get(&path).cloned();
                    (path, content)
                })
                .collect()
        }

        /// Reads a file.
        pub fn read(&self, path: &Path) -> io::Result<Vec<u8>> {
            self.files
                .get(path)
                .cloned()
                .ok_or_else(|| io::ErrorKind::NotFound.into())
        }

        /// Writes a file.
        pub fn replace(&mut self, path: &Path, content: &[u8]) {
            self.files.insert(path.to_owned(), content.to_owned());
            self.changed.insert(path.to_owned());
        }

        /// Adds content to the end of a file.
        pub fn append(&mut self, path: &Path, content: &[u8]) {
            let file = self.files.entry(path.to_owned()).or_default();
            file.extend_from_slice(content);
            self.changed.insert(path.to_owned());
        }

        /// Gives a file another name.
        pub fn rename(&mut self, from: &Path, to: &Path) -> io::Result<()> {
            let content = self
                .files
                .remove(from)
                .ok_or(io::Error::from(io::ErrorKind::NotFound))?;
            self.changed.insert(from.to_owned());
            self.replace(to, &content);
            Ok(())
        }

        /// Whether there is a file with this name.
        pub fn exists(&self, path: &Path) -> bool {
            self.files.contains_key(path)
        }
    }
}

/// The files of the web app. A page has a single thread, so nobody ever waits for the lock.
#[cfg(target_family = "wasm")]
mod shared {
    use super::memory::Memory;
    use std::collections::BTreeMap;
    use std::io;
    use std::path::{Path, PathBuf};
    use std::sync::{Mutex, MutexGuard, PoisonError};

    static MEMORY: Mutex<Memory> = Mutex::new(Memory::new());

    fn memory() -> MutexGuard<'static, Memory> {
        MEMORY.lock().unwrap_or_else(PoisonError::into_inner)
    }

    /// Starts with files from an earlier visit.
    pub fn fill(files: BTreeMap<PathBuf, Vec<u8>>) {
        memory().fill(files);
    }

    /// Hands over all changes since the last call, `None` for a file that no longer exists.
    pub fn take_changes() -> Vec<(PathBuf, Option<Vec<u8>>)> {
        memory().take_changes()
    }

    /// Reads a file.
    pub fn read(path: &Path) -> io::Result<Vec<u8>> {
        memory().read(path)
    }

    /// Writes a file.
    #[expect(clippy::unnecessary_wraps, reason = "writing to a disk can fail")]
    pub fn replace(path: &Path, content: &[u8]) -> io::Result<()> {
        memory().replace(path, content);
        Ok(())
    }

    /// Adds content to the end of a file.
    #[expect(clippy::unnecessary_wraps, reason = "writing to a disk can fail")]
    pub fn append(path: &Path, content: &[u8]) -> io::Result<()> {
        memory().append(path, content);
        Ok(())
    }

    /// Gives a file another name.
    pub fn rename(from: &Path, to: &Path) -> io::Result<()> {
        memory().rename(from, to)
    }

    /// Whether there is a file with this name.
    pub fn exists(path: &Path) -> bool {
        memory().exists(path)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::collections::BTreeMap;
    use std::io::ErrorKind;
    use std::path::{Path, PathBuf};

    #[test]
    fn disk_and_memory_behave_in_the_same_way() {
        let folder = tempfile::tempdir().expect("temporary folder");
        let place = |name: &str| folder.path().join(name);
        let mut memory = memory::Memory::new();

        let missing = read(&place("a/b.json")).expect_err("missing");
        assert_eq!(missing.kind(), ErrorKind::NotFound);
        let missing = memory.read(Path::new("a/b.json")).expect_err("missing");
        assert_eq!(missing.kind(), ErrorKind::NotFound);

        for content in [&b"one"[..], b"two"] {
            replace(&place("a/b.json"), content).expect("writable");
            memory.replace(Path::new("a/b.json"), content);
        }
        for piece in [&b"x\n"[..], b"y\n"] {
            append(&place("log"), piece).expect("writable");
            memory.append(Path::new("log"), piece);
        }
        rename(&place("log"), &place("old")).expect("there");
        memory
            .rename(Path::new("log"), Path::new("old"))
            .expect("there");
        assert!(rename(&place("log"), &place("new")).is_err());
        assert!(memory.rename(Path::new("log"), Path::new("new")).is_err());

        for name in ["a/b.json", "log", "old", "new"] {
            assert_eq!(read(&place(name)).ok(), memory.read(Path::new(name)).ok());
            assert_eq!(exists(&place(name)), memory.exists(Path::new(name)));
        }
        assert_eq!(memory.read(Path::new("old")).ok(), Some(b"x\ny\n".to_vec()));
    }

    #[test]
    fn the_page_receives_each_change_once() {
        let mut memory = memory::Memory::new();
        memory.fill(BTreeMap::from([(PathBuf::from("a"), b"1".to_vec())]));
        assert!(memory.take_changes().is_empty(), "nothing is new");

        memory.replace(Path::new("b"), b"2");
        memory.append(Path::new("b"), b"3");
        memory
            .rename(Path::new("a"), Path::new("c"))
            .expect("there");
        assert_eq!(
            memory.take_changes(),
            [
                (PathBuf::from("a"), None),
                (PathBuf::from("b"), Some(b"23".to_vec())),
                (PathBuf::from("c"), Some(b"1".to_vec())),
            ]
        );
        assert!(memory.take_changes().is_empty());
    }
}
