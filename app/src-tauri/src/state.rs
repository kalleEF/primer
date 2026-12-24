//! Everything the program keeps in memory while it runs.

use crate::error::{Kind, Problem, Result};
use crate::practice;
use primer_core::Package;
use primer_core::library::{self, Entry};
use primer_core::practice::Workbook;
use primer_core::progress::{Event, EventKind, History, Record};
use primer_core::quiz::{Mode, Session};
use primer_core::settings::Settings;
use primer_core::storage::{self, DataFolder};
use primer_core::tutor::Conversation;
use std::collections::HashMap;
use std::path::PathBuf;
use std::sync::{Arc, Mutex, MutexGuard, PoisonError, RwLock};
use tauri::{AppHandle, Manager};
use tokio::sync::Notify;

/// State of the program.
pub struct AppState {
    /// Folder with the learner's data.
    pub data: DataFolder,
    /// Prevents two updates of the library at the same time.
    pub updating: tokio::sync::Mutex<()>,
    /// The R process of the practice.
    pub practice: tokio::sync::Mutex<Option<practice::Session>>,
    settings: RwLock<Settings>,
    library: RwLock<Vec<Entry>>,
    record: Mutex<Record>,
    /// Prevents two changes of a workbook at the same time.
    changing: Mutex<()>,
    /// Running work that the learner can stop: replies of the tutor and code in R.
    running: Mutex<HashMap<String, Arc<Notify>>>,
}

/// Folder with the learner's data. `PRIMER_DATA` replaces it for tests.
pub fn data_folder(app: &AppHandle) -> tauri::Result<PathBuf> {
    match std::env::var_os("PRIMER_DATA") {
        Some(folder) if !folder.is_empty() => Ok(PathBuf::from(folder)),
        _ => app.path().app_local_data_dir(),
    }
}

impl AppState {
    /// Reads settings and library. Unreadable settings are replaced by the defaults.
    pub fn open(folder: PathBuf) -> Self {
        let data = DataFolder::new(folder);
        let settings = storage::read_json::<Settings>(&data.settings())
            .ok()
            .flatten()
            .unwrap_or_default();
        let state = Self {
            record: Mutex::new(Record::new(data.progress())),
            data,
            updating: tokio::sync::Mutex::new(()),
            practice: tokio::sync::Mutex::new(None),
            settings: RwLock::new(settings.cleaned()),
            library: RwLock::new(Vec::new()),
            changing: Mutex::new(()),
            running: Mutex::new(HashMap::new()),
        };
        state.scan();
        state
    }

    /// Reads all packages again.
    pub fn scan(&self) {
        let entries = library::scan(&self.data.library(), &self.data.imported());
        *self.library.write().unwrap_or_else(PoisonError::into_inner) = entries;
    }

    /// Calls a function with all packages.
    pub fn with_library<T>(&self, read: impl FnOnce(&[Entry]) -> T) -> T {
        read(&self.library.read().unwrap_or_else(PoisonError::into_inner))
    }

    /// Finds a package. Only a released package can be used.
    pub fn package(&self, id: &str) -> Result<Package> {
        self.with_library(
            |entries| match entries.iter().find(|entry| entry.id == id) {
                Some(Entry {
                    package: Ok(package),
                    ..
                }) if package.release().is_open() => Ok(package.as_ref().clone()),
                Some(Entry { package: Ok(_), .. }) => Err(Problem::new(
                    Kind::Locked,
                    "This package is still in preparation. It opens once it is released.",
                )),
                Some(Entry {
                    package: Err(issues),
                    ..
                }) => Err(Problem::new(
                    Kind::Package,
                    issues.first().map_or_else(
                        || "The package cannot be read.".to_owned(),
                        ToString::to_string,
                    ),
                )),
                None => Err(Problem::new(
                    Kind::Package,
                    "This package is not in the library.",
                )),
            },
        )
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
        self.note_all(&[Event {
            at: jiff::Timestamp::now(),
            package: package.manifest.id.clone(),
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

    /// Latest quiz or refresher, if it still fits the package. A damaged file counts as missing.
    pub fn session(&self, package: &Package, mode: Mode) -> Option<Session> {
        storage::read_json::<Session>(&self.data.session(&package.manifest.id, mode))
            .ok()
            .flatten()
            .filter(|session| session.mode == mode && session.fits(package))
    }

    /// Stores a session.
    pub fn save_session(&self, session: &Session) -> Result<()> {
        Ok(storage::write_json(
            &self.data.session(&session.package, session.mode),
            session,
        )?)
    }

    /// Conversation about a package. A damaged file counts as empty.
    pub fn conversation(&self, package: &str) -> Conversation {
        storage::read_json(&self.data.conversation(package))
            .ok()
            .flatten()
            .unwrap_or_default()
    }

    /// Stores a conversation.
    pub fn save_conversation(&self, package: &str, conversation: &Conversation) -> Result<()> {
        Ok(storage::write_json(
            &self.data.conversation(package),
            conversation,
        )?)
    }

    /// Code and tasks of the practice. A damaged file counts as empty.
    pub fn workbook(&self, package: &str) -> Workbook {
        storage::read_json(&self.data.workbook(package))
            .ok()
            .flatten()
            .unwrap_or_default()
    }

    /// Changes code and tasks of the practice and stores them. The result is the new state.
    pub fn change_workbook(
        &self,
        package: &str,
        change: impl FnOnce(&mut Workbook) -> Result<()>,
    ) -> Result<Workbook> {
        // Code is saved while a step runs, so both changes have to wait for each other.
        let _changing = self.changing.lock().unwrap_or_else(PoisonError::into_inner);
        let mut workbook = self.workbook(package);
        change(&mut workbook)?;
        storage::write_json(&self.data.workbook(package), &workbook)?;
        Ok(workbook)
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

    /// Stops the work with this name.
    pub fn stop(&self, name: &str) {
        if let Some(stop) = self.running().get(name) {
            // `notify_one` keeps the notification until the work waits for it.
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

    #[test]
    fn only_one_piece_of_work_with_a_name_runs() {
        let folder = std::env::temp_dir().join(format!("primer-test-{}", uuid::Uuid::new_v4()));
        let state = AppState::open(folder);
        let first = state.begin("a");
        assert!(first.is_some());
        assert!(state.begin("a").is_none());
        assert!(state.begin("b").is_some());
        drop(first);
        assert!(state.begin("a").is_some());
    }
}
