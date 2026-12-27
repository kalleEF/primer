//! The library: all packages that the learner can see, and the ways in which they get there.

pub mod git;
#[cfg(not(target_family = "wasm"))]
mod import;
#[cfg(not(target_family = "wasm"))]
mod kept;

#[cfg(not(target_family = "wasm"))]
pub use import::{ImportError, import_zip};
#[cfg(not(target_family = "wasm"))]
pub use kept::{drop_superseded, keep_released};

use crate::package::{Issue, Minutes, Package, Release};
use serde::{Deserialize, Serialize};
use std::cmp::Reverse;
use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::sync::Arc;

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

/// What the library shows of a package before it is opened.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Card {
    /// Title.
    pub title: String,
    /// Subtitle.
    pub subtitle: String,
    /// Field of the concept.
    pub field: String,
    /// Version.
    pub version: String,
    /// Expected duration of each part.
    pub minutes: Minutes,
    /// Whether the package is open for learning, and if not, why.
    pub release: Release,
}

impl Card {
    /// Takes the card from the package.
    pub fn of(package: &Package) -> Self {
        let manifest = &package.manifest;
        Self {
            title: manifest.title.clone(),
            subtitle: manifest.subtitle.clone(),
            field: manifest.field.clone(),
            version: manifest.version.clone(),
            minutes: manifest.minutes,
            release: package.release(),
        }
    }
}

/// A package of the library.
#[derive(Debug, Clone)]
pub struct Entry {
    /// Name of the folder, which is the package identifier.
    pub id: String,
    /// Origin of the package.
    pub origin: Origin,
    /// What the library shows, or the reasons why the package cannot be read.
    pub card: Result<Card, Vec<Issue>>,
    /// The content. The web app receives it only when the learner opens the package.
    pub package: Option<Arc<Package>>,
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
    /// A package whose content is not there yet.
    pub fn listed(id: String, card: Card) -> Self {
        Self {
            id,
            origin: Origin::GitHub,
            card: Ok(card),
            package: None,
            upcoming: None,
        }
    }

    fn load(folder: &Path, id: &str, origin: Origin) -> Self {
        let package = Package::load(&folder.join(id));
        Self {
            id: id.to_owned(),
            origin,
            card: package.as_ref().map(Card::of).map_err(Clone::clone),
            package: package.ok().map(Arc::new),
            upcoming: None,
        }
    }

    /// Title of the package, or its identifier if it cannot be read.
    pub fn title(&self) -> String {
        let card = self.card.as_ref();
        card.map_or_else(|_| self.id.clone(), |card| card.title.clone())
    }

    /// Whether the package is open for learning.
    pub fn is_open(&self) -> bool {
        self.card.as_ref().is_ok_and(|card| card.release.is_open())
    }

    fn version(&self) -> (u64, u64, u64) {
        let card = self.card.as_ref();
        card.map_or((0, 0, 0), |card| version_key(&card.version))
    }

    /// Whether the version is newer than an open one. A package on GitHub that cannot be read counts
    /// as newer, because it usually belongs to a later version of the program.
    fn is_newer_than(&self, open: &Self) -> bool {
        match self.card {
            Ok(_) => self.version() > open.version(),
            Err(_) => self.origin == Origin::GitHub,
        }
    }

    fn announce(&self) -> Upcoming {
        let card = self.card.as_ref();
        Upcoming {
            version: card.ok().map(|known| known.version.clone()),
            release: card.ok().map(|known| known.release.clone()),
            issues: card.err().cloned().unwrap_or_default(),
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
        let card = entry.card.as_ref();
        card.map_or_else(|_| entry.id.clone(), |card| card.title.to_lowercase())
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

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn versions_are_compared_by_number() {
        assert!(version_key("1.10.0") > version_key("1.9.3"));
        assert!(version_key("2.0.0") > version_key("1.99.99"));
    }
}
