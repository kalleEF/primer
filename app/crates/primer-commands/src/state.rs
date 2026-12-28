//! Everything that Primer keeps in memory while it runs.

use crate::error::{Kind, Problem, Result};
use jiff::{SignedDuration, Timestamp};
use primer_core::Package;
use primer_core::library::{self, Card, Entry, Origin};
use primer_core::practice::{Private, StepKind, Workbook};
use primer_core::progress::{Event, EventKind, History, Record};
use primer_core::quiz::{Mode, Session};
use primer_core::remarks::Remark;
use primer_core::settings::Settings;
use primer_core::storage::{self, DataFolder};
use primer_core::tree::Tree;
use primer_core::tutor::Conversation;
use serde::Serialize;
use serde::de::DeserializeOwned;
use std::collections::{BTreeSet, HashMap};
use std::io::ErrorKind;
use std::path::{Path, PathBuf};
use std::sync::{Arc, Mutex, MutexGuard, PoisonError, RwLock};
use tokio::sync::Notify;

/// Where Primer runs.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Place {
    /// The program for Windows. It has a tutor and uses the learner's own R.
    Program,
    /// The web app. It has no tutor and brings its own R.
    Browser,
}

impl Place {
    /// Address of a file in a package, for the toy example and for figures.
    pub fn address(self, package: &str, path: &str) -> String {
        match self {
            Self::Browser => format!("packages/{package}/{path}"),
            // Windows does not support own schemes in its web view, so Tauri uses a host name there.
            Self::Program if cfg!(windows) => format!("http://package.localhost/{package}/{path}"),
            Self::Program => format!("package://localhost/{package}/{path}"),
        }
    }
}

/// State of Primer.
pub struct AppState {
    /// Where Primer runs.
    pub place: Place,
    /// Folder with the learner's data.
    pub data: DataFolder,
    /// Output of the step for own data, by package.
    private: Mutex<HashMap<String, Private>>,
    settings: RwLock<Settings>,
    library: RwLock<Vec<Entry>>,
    /// Skill tree of the library. Packages without a place are part of it.
    tree: RwLock<Tree>,
    record: Mutex<Record>,
    /// Prevents two changes of a session, a conversation or a workbook at the same time.
    changing: Mutex<()>,
    /// Running work that can be stopped: replies of the tutor, code in R, and the update of the library.
    running: Mutex<HashMap<String, Arc<Notify>>>,
    /// Messages that the learner has not seen yet.
    notices: Mutex<Vec<String>>,
}

impl AppState {
    /// Reads the settings. The library is empty until [`Self::scan`] or [`Self::set_library`].
    pub fn open(folder: PathBuf, place: Place) -> Self {
        let data = DataFolder::new(folder);
        let state = Self {
            place,
            record: Mutex::new(Record::new(data.progress())),
            data,
            private: Mutex::new(HashMap::new()),
            settings: RwLock::new(Settings::default()),
            library: RwLock::new(Vec::new()),
            tree: RwLock::new(Tree::default()),
            changing: Mutex::new(()),
            running: Mutex::new(HashMap::new()),
            notices: Mutex::new(Vec::new()),
        };
        // Without settings, the program works with its defaults.
        if let Ok(settings) = state.read::<Settings>(&state.data.settings(), "Your settings") {
            *state
                .settings
                .write()
                .unwrap_or_else(PoisonError::into_inner) = settings.cleaned();
        }
        state
    }

    /// Reads a file of the learner. A missing file is empty. A damaged one is renamed, so that
    /// nothing overwrites it, and the learner hears where it is.
    fn read<T: DeserializeOwned + Default>(&self, path: &Path, name: &str) -> Result<T> {
        match storage::read_json(path) {
            Ok(content) => Ok(content.unwrap_or_default()),
            Err(error)
                if matches!(
                    error.kind(),
                    ErrorKind::InvalidData | ErrorKind::UnexpectedEof
                ) =>
            {
                let place = storage::set_aside(path)?;
                self.tell(format!(
                    "{name} could not be read, because the file is damaged. Primer starts with an empty one. The damaged file is still there: {}",
                    place.display()
                ));
                Ok(T::default())
            }
            Err(error) => Err(error.into()),
        }
    }

    /// Keeps a message until the interface asks for it.
    fn tell(&self, message: String) {
        self.notices
            .lock()
            .unwrap_or_else(PoisonError::into_inner)
            .push(message);
    }

    /// Hands over the messages that the learner has not seen yet.
    pub fn take_notices(&self) -> Vec<String> {
        std::mem::take(&mut *self.notices.lock().unwrap_or_else(PoisonError::into_inner))
    }

    /// Reads all packages and the skill tree from the disk again.
    pub fn scan(&self) {
        let shelves = self.data.shelves();
        let tree = Tree::load(&shelves.library.join("packages").join("tree.json"));
        let tree = tree.unwrap_or_else(|_| {
            self.tell(
                "The skill tree of the library cannot be read at the moment, so all primers stand in one list. Your progress is not affected."
                    .to_owned(),
            );
            Tree::default()
        });
        self.set_library(library::scan(&shelves), tree);
    }

    /// Takes over packages and skill tree.
    pub fn set_library(&self, entries: Vec<Entry>, tree: Tree) {
        let tree = tree.with_others(
            entries
                .iter()
                .map(|entry| (entry.id.clone(), entry.title())),
        );
        *self.tree.write().unwrap_or_else(PoisonError::into_inner) = tree;
        *self.library.write().unwrap_or_else(PoisonError::into_inner) = entries;
    }

    /// Adds the content of a package whose card is in the library already.
    pub fn add_content(&self, package: Package) {
        let mut library = self.library.write().unwrap_or_else(PoisonError::into_inner);
        let entry = library
            .iter_mut()
            .find(|entry| entry.id == package.manifest.id);
        if let Some(entry) = entry {
            entry.card = Ok(Card::of(&package));
            entry.package = Some(Arc::new(package));
        }
    }

    /// Skill tree with all primers.
    pub fn tree(&self) -> Tree {
        self.tree
            .read()
            .unwrap_or_else(PoisonError::into_inner)
            .clone()
    }

    /// Calls a function with all packages.
    pub fn with_library<T>(&self, read: impl FnOnce(&[Entry]) -> T) -> T {
        read(&self.library.read().unwrap_or_else(PoisonError::into_inner))
    }

    /// Finds a package. Only a released package can be used.
    pub fn package(&self, id: &str) -> Result<Arc<Package>> {
        let unreadable = |message: &str| Problem::new(Kind::Package, message);
        self.with_library(|entries| {
            let entry = entries
                .iter()
                .find(|entry| entry.id == id)
                .ok_or_else(|| unreadable("This package is not in the library."))?;
            match &entry.card {
                Err(issues) => Err(issues.first().map_or_else(
                    || unreadable("The package cannot be read."),
                    |issue| Problem::new(Kind::Package, issue),
                )),
                Ok(card) if !card.release.is_open() => Err(Problem::new(
                    Kind::Locked,
                    "This package is still in preparation. It opens once it is released.",
                )),
                Ok(_) => entry
                    .package
                    .clone()
                    .ok_or_else(|| Problem::new(Kind::NotLoaded, id)),
            }
        })
    }

    /// Packages in whose practice the learner has written code, opened a hint or tried a task. This leaves
    /// no event in the record.
    pub fn practised(&self) -> BTreeSet<String> {
        let ids: Vec<String> =
            self.with_library(|entries| entries.iter().map(|entry| entry.id.clone()).collect());
        let has_work = |id: &String| {
            let workbook = self.workbook(id);
            workbook.is_ok_and(|workbook| workbook != Workbook::default())
        };
        ids.into_iter().filter(has_work).collect()
    }

    /// Whether a package comes from a ZIP file.
    pub fn is_imported(&self, id: &str) -> bool {
        self.with_library(|entries| {
            entries
                .iter()
                .any(|entry| entry.id == id && entry.origin == Origin::Imported)
        })
    }

    /// Whether the learner still has to allow the code of a package. Packages from the learner's own
    /// repository are trusted. A ZIP file can come from anywhere.
    pub fn needs_trust(&self, package: &Package) -> Result<bool> {
        let id = &package.manifest.id;
        let trusted = self.workbook(id)?.trusted;
        Ok(self.is_imported(id) && trusted.as_ref() != Some(&package.content))
    }

    /// Works with what is known about the step for own data of a package.
    pub fn with_private<T>(&self, package: &str, work: impl FnOnce(&mut Private) -> T) -> T {
        let mut private = self.private.lock().unwrap_or_else(PoisonError::into_inner);
        work(private.entry(package.to_owned()).or_default())
    }

    /// Whether a text contains code or output of the step for own data.
    pub fn contains_own_data(&self, package: &Package, text: &str) -> Result<bool> {
        let id = &package.manifest.id;
        let workbook = self.workbook(id)?;
        let code: String = package
            .practice
            .worksheet
            .steps()
            .filter(|step| step.kind == StepKind::OwnData)
            .map(|step| workbook.text(step))
            .collect();
        Ok(self.with_private(id, |private| {
            private.is_in(text, &code, &package.practice.source)
        }))
    }

    /// Current settings.
    pub fn settings(&self) -> Settings {
        self.settings
            .read()
            .unwrap_or_else(PoisonError::into_inner)
            .clone()
    }

    /// Stores new settings.
    pub fn save_settings(&self, settings: Settings) -> Result<Settings> {
        let settings = settings.cleaned();
        storage::write_json(&self.data.settings(), &settings)?;
        *self
            .settings
            .write()
            .unwrap_or_else(PoisonError::into_inner) = settings.clone();
        Ok(settings)
    }

    fn record(&self) -> MutexGuard<'_, Record> {
        self.record.lock().unwrap_or_else(PoisonError::into_inner)
    }

    /// Adds an event for a package.
    pub fn note(&self, package: &Package, kind: EventKind) -> Result<()> {
        let id = &package.manifest.id;
        let (events, _) = self.events()?;
        let earlier = events.iter().filter(|event| event.package == *id);
        let last = earlier.map(|event| event.at).max();
        // The latest event counts. With a wrong clock, now could lie before an earlier event.
        let next = last.and_then(|last| last.checked_add(SignedDuration::from_millis(1)).ok());
        self.note_all(&[Event {
            at: next.map_or_else(Timestamp::now, |next| next.max(Timestamp::now())),
            package: id.clone(),
            version: package.manifest.version.clone(),
            kind,
        }])
    }

    /// Adds prepared events.
    pub fn note_all(&self, events: &[Event]) -> Result<()> {
        Ok(self.record().append(events)?)
    }

    /// All events, and the number of damaged lines in the record.
    pub fn events(&self) -> Result<(Vec<Event>, usize)> {
        let loaded = self.record().load()?;
        Ok((loaded.events, loaded.damaged))
    }

    /// What the record says about a package.
    pub fn history(&self, package: &str) -> Result<History> {
        Ok(History::of(&self.events()?.0, package))
    }

    /// Latest quiz or refresher, whether or not it still fits the package.
    pub fn stored_session(&self, package: &str, mode: Mode) -> Result<Option<Session>> {
        let path = self.data.session(package, mode);
        let session: Option<Session> = self.read(&path, "Your last quiz or refresher")?;
        Ok(session.filter(|session| session.mode == mode))
    }

    /// Latest quiz or refresher, if it still fits the package.
    pub fn session(&self, package: &Package, mode: Mode) -> Result<Option<Session>> {
        let session = self.stored_session(&package.manifest.id, mode)?;
        Ok(session.filter(|session| session.fits(package)))
    }

    /// Stores a session.
    pub fn save_session(&self, session: &Session) -> Result<()> {
        Ok(storage::write_json(
            &self.data.session(&session.package, session.mode),
            session,
        )?)
    }

    /// Changes the running quiz or refresher and stores it. The result is the new state.
    pub fn change_session(
        &self,
        package: &Package,
        mode: Mode,
        change: impl FnOnce(&mut Session) -> Result<()>,
    ) -> Result<Session> {
        // The tutor can finish a marking while the learner answers the next question.
        let _changing = self.changing.lock().unwrap_or_else(PoisonError::into_inner);
        let mut session = self
            .session(package, mode)?
            .ok_or_else(|| Problem::new(Kind::Input, "This session no longer exists."))?;
        change(&mut session)?;
        self.save_session(&session)?;
        Ok(session)
    }

    /// Conversation about a package.
    pub fn conversation(&self, package: &str) -> Result<Conversation> {
        self.read(
            &self.data.conversation(package),
            "Your conversation with the tutor",
        )
    }

    /// Changes a conversation and stores it, unless the change has no effect.
    pub fn change_conversation(
        &self,
        package: &str,
        change: impl FnOnce(&mut Conversation),
    ) -> Result<()> {
        // A quiz can start while the tutor is writing, so both changes have to wait for each other.
        let _changing = self.changing.lock().unwrap_or_else(PoisonError::into_inner);
        let before = self.conversation(package)?;
        let mut conversation = before.clone();
        change(&mut conversation);
        if conversation != before {
            storage::write_json(&self.data.conversation(package), &conversation)?;
        }
        Ok(())
    }

    /// Code and tasks of the practice.
    pub fn workbook(&self, package: &str) -> Result<Workbook> {
        self.read(&self.data.workbook(package), "Your code of the practice")
    }

    /// Changes code and tasks of the practice and stores them. The result is the new state.
    pub fn change_workbook(
        &self,
        package: &str,
        change: impl FnOnce(&mut Workbook) -> Result<()>,
    ) -> Result<Workbook> {
        // Code is saved while a step runs, so both changes have to wait for each other.
        let _changing = self.changing.lock().unwrap_or_else(PoisonError::into_inner);
        let mut workbook = self.workbook(package)?;
        change(&mut workbook)?;
        storage::write_json(&self.data.workbook(package), &workbook)?;
        Ok(workbook)
    }

    /// All remarks of the learner in the order of their arrival.
    pub fn remarks(&self) -> Result<Vec<Remark>> {
        self.read(&self.data.remarks(), "The list of your remarks")
    }

    /// Changes the remarks and stores them. The result is the new list.
    pub fn change_remarks(&self, change: impl FnOnce(&mut Vec<Remark>)) -> Result<Vec<Remark>> {
        let _changing = self.changing.lock().unwrap_or_else(PoisonError::into_inner);
        let mut remarks = self.remarks()?;
        change(&mut remarks);
        storage::write_json(&self.data.remarks(), &remarks)?;
        Ok(remarks)
    }

    fn running(&self) -> MutexGuard<'_, HashMap<String, Arc<Notify>>> {
        self.running.lock().unwrap_or_else(PoisonError::into_inner)
    }

    /// Registers work under a name. The result is `None` if work with this name is still running.
    pub fn begin(&self, name: &str) -> Option<RunGuard<'_>> {
        let mut running = self.running();
        if running.contains_key(name) {
            return None;
        }
        let stop = Arc::new(Notify::new());
        running.insert(name.to_owned(), Arc::clone(&stop));
        Some(RunGuard {
            state: self,
            name: name.to_owned(),
            stop,
        })
    }

    /// Whether work with this name is running.
    pub fn is_running(&self, name: &str) -> bool {
        self.running().contains_key(name)
    }

    /// Whether anything is running.
    pub fn is_idle(&self) -> bool {
        self.running().is_empty()
    }

    /// Stops the work with this name and everything below it, such as `practice/start`.
    pub fn stop(&self, name: &str) {
        let below = format!("{name}/");
        for (known, stop) in &*self.running() {
            if known == name || known.starts_with(&below) {
                // `notify_one` keeps the notification until the work waits for it.
                stop.notify_one();
            }
        }
    }

    /// Stops all work, because the program ends.
    pub fn stop_everything(&self) {
        for stop in self.running().values() {
            stop.notify_one();
        }
    }
}

/// Running work. It is taken off the list when it ends, whatever the reason.
pub struct RunGuard<'a> {
    state: &'a AppState,
    name: String,
    /// Receives a notification when the learner stops the work.
    pub stop: Arc<Notify>,
}

impl Drop for RunGuard<'_> {
    fn drop(&mut self) {
        self.state.running().remove(&self.name);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn state() -> AppState {
        let folder = std::env::temp_dir().join(format!("primer-test-{}", uuid::Uuid::new_v4()));
        AppState::open(folder, Place::Program)
    }

    #[test]
    fn a_damaged_file_is_set_aside_and_never_overwritten() {
        let state = state();
        let path = state.data.workbook("a");
        storage::write_file(&path, b"{\"code\": {},}").expect("writable");
        assert_eq!(state.workbook("a").expect("empty"), Workbook::default());
        assert!(state.take_notices()[0].contains("a.unreadable-1.json"));
        assert!(state.take_notices().is_empty(), "each message appears once");

        state
            .change_workbook("a", |workbook| {
                workbook.attempt_mut("task").checks = 1;
                Ok(())
            })
            .expect("writable");
        let kept = std::fs::read(path.with_file_name("a.unreadable-1.json")).expect("still there");
        assert_eq!(kept, b"{\"code\": {},}");
        std::fs::remove_dir_all(state.data.root()).expect("removable");
    }

    #[test]
    fn the_learner_hears_that_the_skill_tree_cannot_be_read() {
        let state = state();
        let path = state.data.shelves().library.join("packages/tree.json");
        storage::write_file(&path, b"{\"areas\": [], \"next\": []}").expect("writable");
        state.scan();
        assert!(state.take_notices().is_empty());
        storage::write_file(&path, b"{\"areas\": 3}").expect("writable");
        state.scan();
        assert!(state.take_notices()[0].contains("skill tree"));
        assert_eq!(state.tree(), Tree::default());
        std::fs::remove_dir_all(state.data.root()).expect("removable");
    }

    #[test]
    fn only_one_piece_of_work_with_a_name_runs() {
        let state = state();
        let first = state.begin("a");
        assert!(first.is_some());
        assert!(state.begin("a").is_none());
        assert!(state.begin("b").is_some());
        drop(first);
        assert!(state.begin("a").is_some() && state.is_idle());
    }
}
