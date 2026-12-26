//! Areas: the roadmap of all topics, and the cheat sheets that are made of their packages.
//!
//! `packages/areas.json` in the library lists every topic, also those without a package. Without this
//! file, all packages stand in one area.

use crate::storage;
use serde::Deserialize;
use std::path::Path;

/// Identifier of the area for packages without a topic.
const FURTHER: &str = "further-topics";

/// Contents of `areas.json`. Fields of later versions are ignored.
#[derive(Debug, Clone, Default, PartialEq, Eq, Deserialize)]
#[serde(default)]
pub struct Areas {
    /// Planned topics in the order in which they are meant to be prepared.
    pub next: Vec<String>,
    /// All areas in order.
    pub areas: Vec<Area>,
}

/// Area with its topics.
#[derive(Debug, Clone, PartialEq, Eq, Deserialize)]
pub struct Area {
    /// Identifier.
    pub id: String,
    /// Name.
    pub title: String,
    /// What the area is about.
    pub description: String,
    /// Topics in order.
    pub topics: Vec<Topic>,
}

/// Topic of an area.
#[derive(Debug, Clone, PartialEq, Eq, Deserialize)]
pub struct Topic {
    /// Identifier of the package, also before it exists.
    pub id: String,
    /// Name.
    pub title: String,
    /// What the topic is for.
    pub why: String,
    /// Whether the area cannot do without it.
    pub core: bool,
}

impl Areas {
    /// Reads the file. A missing or damaged one leaves the roadmap empty.
    pub fn load(path: &Path) -> Self {
        storage::read_json(path).ok().flatten().unwrap_or_default()
    }

    /// Adds an area for all packages without a topic.
    #[must_use]
    pub fn with_others(mut self, packages: impl IntoIterator<Item = (String, String)>) -> Self {
        let others: Vec<Topic> = packages
            .into_iter()
            .filter(|(id, _)| self.area_of(id).is_none())
            .map(|(id, title)| Topic {
                id,
                title,
                why: String::new(),
                core: false,
            })
            .collect();
        let (title, description) = if self.areas.is_empty() {
            ("All topics", "Every package of the library.")
        } else {
            (
                "Further topics",
                "Packages outside the areas of the roadmap.",
            )
        };
        if !others.is_empty() {
            self.areas.push(Area {
                id: FURTHER.to_owned(),
                title: title.to_owned(),
                description: description.to_owned(),
                topics: others,
            });
        }
        self
    }

    /// Finds an area by its identifier.
    pub fn area(&self, id: &str) -> Option<&Area> {
        self.areas.iter().find(|area| area.id == id)
    }

    /// Area to which a topic belongs.
    pub fn area_of(&self, topic: &str) -> Option<&Area> {
        self.areas
            .iter()
            .find(|area| area.topics.iter().any(|entry| entry.id == topic))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::fs;

    #[test]
    fn the_file_of_the_repository_can_be_read() {
        let path = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../../packages/areas.json");
        let areas = Areas::load(&path);
        assert!(areas.areas.len() >= 10 && !areas.next.is_empty());
        let area = areas.area_of("concentration-index").expect("known topic");
        assert_eq!(area.id, "health-inequality");
        assert!(areas.next.iter().all(|id| areas.area_of(id).is_some()));
    }

    #[test]
    fn a_file_of_a_later_version_can_be_read_and_a_damaged_one_is_empty() {
        let folder = tempfile::tempdir().expect("temporary folder");
        let path = folder.path().join("areas.json");
        assert_eq!(Areas::load(&path), Areas::default());
        fs::write(&path, r#"{"areas": [{"id": "a", "colour": 1}]}"#).expect("writable");
        assert_eq!(Areas::load(&path), Areas::default());
        let topic = r#"{"id": "t", "title": "T", "why": "W", "core": true, "hours": 2}"#;
        let area =
            format!(r#"{{"id": "a", "title": "A", "description": "D", "topics": [{topic}]}}"#);
        fs::write(&path, format!(r#"{{"areas": [{area}], "colours": []}}"#)).expect("writable");
        assert_eq!(Areas::load(&path).area_of("t").expect("known").title, "A");
    }

    #[test]
    fn packages_without_a_topic_have_an_area_of_their_own() {
        let package = |id: &str| (id.to_owned(), id.to_uppercase());
        let areas = Areas::default().with_others([package("b")]);
        assert_eq!(areas.area_of("b").expect("known").title, "All topics");
        assert_eq!(areas.clone().with_others([package("b")]), areas);
        let areas = areas.with_others([package("b"), package("c")]);
        assert_eq!(areas.area_of("c").expect("known").title, "Further topics");
        assert_eq!(Areas::default().with_others([]), Areas::default());
    }
}
