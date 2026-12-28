//! The skill tree: areas, their sections, and the primers in them with what each one builds on.
//!
//! `packages/tree.json` in the library lists every primer, also those that are only planned. Without this
//! file, all packages stand in one section.

use crate::storage;
use serde::Deserialize;
use std::collections::BTreeSet;
use std::path::Path;

/// Identifier of area and section for packages without a place in the tree.
const FURTHER: &str = "further-primers";

/// Contents of `tree.json`. Fields of later versions are ignored.
#[derive(Debug, Clone, Default, PartialEq, Eq, Deserialize)]
#[serde(default)]
pub struct Tree {
    /// Planned primers in the order in which they are meant to be prepared.
    pub next: Vec<String>,
    /// All areas in order.
    pub areas: Vec<Area>,
}

/// Field of knowledge with its sections.
#[derive(Debug, Clone, PartialEq, Eq, Deserialize)]
pub struct Area {
    /// Identifier.
    pub id: String,
    /// Name.
    pub title: String,
    /// What the area is about.
    pub description: String,
    /// Sections in order.
    pub sections: Vec<Section>,
}

/// Primers that answer one question together. They share a cheat sheet.
#[derive(Debug, Clone, PartialEq, Eq, Deserialize)]
pub struct Section {
    /// Identifier.
    pub id: String,
    /// Name.
    pub title: String,
    /// The question of the section.
    pub question: String,
    /// Primers in order, foundations first.
    pub primers: Vec<Topic>,
}

/// Place of a primer, also before its package exists.
#[derive(Debug, Clone, Default, PartialEq, Eq, Deserialize)]
pub struct Topic {
    /// Identifier of the package.
    pub id: String,
    /// Name.
    pub title: String,
    /// What the primer is for.
    pub why: String,
    /// Primers that come directly before this one, the closest one first.
    #[serde(default)]
    pub builds_on: Vec<String>,
    /// Other titles under which packages recommend this primer.
    #[serde(default)]
    pub also: Vec<String>,
}

/// Where a primer stands.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Position<'a> {
    /// Its area.
    pub area: &'a Area,
    /// Its section.
    pub section: &'a Section,
    /// The primer itself.
    pub topic: &'a Topic,
}

impl Tree {
    /// Reads the file. A missing or damaged one leaves the tree empty.
    pub fn load(path: &Path) -> Self {
        storage::read_json(path).ok().flatten().unwrap_or_default()
    }

    /// Adds a section for all packages without a place.
    #[must_use]
    pub fn with_others(mut self, packages: impl IntoIterator<Item = (String, String)>) -> Self {
        let others: Vec<Topic> = packages
            .into_iter()
            .filter(|(id, _)| self.find(id).is_none())
            .map(|(id, title)| Topic {
                id,
                title,
                ..Topic::default()
            })
            .collect();
        let (title, description) = if self.areas.is_empty() {
            ("All primers", "Every package of the library.")
        } else {
            ("Further primers", "Packages outside the skill tree.")
        };
        if !others.is_empty() {
            self.areas.push(Area {
                id: FURTHER.to_owned(),
                title: title.to_owned(),
                description: description.to_owned(),
                sections: vec![Section {
                    id: FURTHER.to_owned(),
                    title: title.to_owned(),
                    question: description.to_owned(),
                    primers: others,
                }],
            });
        }
        self
    }

    /// All primers with their places, in the order of the tree.
    pub fn positions(&self) -> impl Iterator<Item = Position<'_>> {
        self.areas.iter().flat_map(|area| {
            area.sections.iter().flat_map(move |section| {
                section.primers.iter().map(move |topic| Position {
                    area,
                    section,
                    topic,
                })
            })
        })
    }

    /// Finds a primer.
    pub fn find(&self, primer: &str) -> Option<Position<'_>> {
        self.positions().find(|place| place.topic.id == primer)
    }

    /// Finds a primer by its title or by another title under which packages recommend it.
    pub fn named(&self, title: &str) -> Option<Position<'_>> {
        let title = title.to_lowercase();
        self.positions().find(|place| {
            let mut titles = std::iter::once(&place.topic.title).chain(&place.topic.also);
            titles.any(|name| name.to_lowercase() == title)
        })
    }

    /// Finds a section.
    pub fn section(&self, id: &str) -> Option<&Section> {
        let mut sections = self.areas.iter().flat_map(|area| &area.sections);
        sections.find(|section| section.id == id)
    }

    /// Primers on which this one builds directly. In a circle, each primer would wait for the other for
    /// ever, so an entry that itself builds on this primer does not count.
    pub fn foundations(&self, primer: &str) -> Vec<&Topic> {
        let Some(place) = self.find(primer) else {
            return Vec::new();
        };
        let entries = place.topic.builds_on.iter();
        entries
            .filter_map(|id| self.find(id))
            .map(|place| place.topic)
            .filter(|topic| !self.reaches(&topic.id, primer, &mut BTreeSet::new()))
            .collect()
    }

    /// Primers that build directly on this one, in the order of the tree.
    pub fn successors(&self, primer: &str) -> Vec<&Topic> {
        self.positions()
            .map(|place| place.topic)
            .filter(|topic| topic.builds_on.iter().any(|id| id == primer))
            .filter(|topic| {
                let mut foundations = self.foundations(&topic.id).into_iter();
                foundations.any(|foundation| foundation.id == primer)
            })
            .collect()
    }

    /// Whether the way down from one primer leads to another one.
    fn reaches<'a>(&'a self, from: &'a str, to: &str, seen: &mut BTreeSet<&'a str>) -> bool {
        if from == to {
            return true;
        }
        if !seen.insert(from) {
            return false;
        }
        self.find(from).is_some_and(|place| {
            let mut below = place.topic.builds_on.iter();
            below.any(|id| self.reaches(id, to, seen))
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::fs;

    fn topic(id: &str, builds_on: &[&str]) -> Topic {
        Topic {
            id: id.to_owned(),
            title: id.to_uppercase(),
            why: "W".to_owned(),
            builds_on: builds_on.iter().map(|&id| id.to_owned()).collect(),
            also: vec![format!("More on {id}")],
        }
    }

    fn tree(sections: Vec<Vec<Topic>>) -> Tree {
        let sections = sections
            .into_iter()
            .enumerate()
            .map(|(number, primers)| Section {
                id: format!("s{number}"),
                title: format!("S{number}"),
                question: "Q".to_owned(),
                primers,
            })
            .collect();
        Tree {
            next: Vec::new(),
            areas: vec![Area {
                id: "a".to_owned(),
                title: "A".to_owned(),
                description: "D".to_owned(),
                sections,
            }],
        }
    }

    fn names(topics: &[&Topic]) -> Vec<String> {
        topics.iter().map(|topic| topic.id.clone()).collect()
    }

    #[test]
    fn the_file_of_the_repository_can_be_read() {
        let path = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../../packages/tree.json");
        let tree = Tree::load(&path);
        assert!(!tree.areas.is_empty() && !tree.next.is_empty());
        let place = tree.find("concentration-index").expect("known primer");
        assert_eq!(place.section.id, "measuring-health-inequalities");
        assert!(tree.next.iter().all(|id| tree.find(id).is_some()));
        // Nothing is lost through a circle or an unknown name
        for place in tree.positions() {
            let found = tree.foundations(&place.topic.id).len();
            assert_eq!(found, place.topic.builds_on.len(), "{}", place.topic.id);
        }
    }

    #[test]
    fn a_file_of_a_later_version_can_be_read_and_a_damaged_one_is_empty() {
        let folder = tempfile::tempdir().expect("temporary folder");
        let path = folder.path().join("tree.json");
        assert_eq!(Tree::load(&path), Tree::default());
        fs::write(&path, r#"{"areas": [{"id": "a", "colour": 1}]}"#).expect("writable");
        assert_eq!(Tree::load(&path), Tree::default());
        let primer = r#"{"id": "t", "title": "T", "why": "W", "hours": 2}"#;
        let section =
            format!(r#"{{"id": "s", "title": "S", "question": "Q", "primers": [{primer}]}}"#);
        let area =
            format!(r#"{{"id": "a", "title": "A", "description": "D", "sections": [{section}]}}"#);
        fs::write(&path, format!(r#"{{"areas": [{area}], "colours": []}}"#)).expect("writable");
        let tree = Tree::load(&path);
        assert_eq!(tree.find("t").expect("known").area.title, "A");
        assert_eq!(tree.section("s").expect("known").title, "S");
    }

    #[test]
    fn packages_without_a_place_have_a_section_of_their_own() {
        let package = |id: &str| (id.to_owned(), id.to_uppercase());
        let tree = Tree::default().with_others([package("b")]);
        assert_eq!(tree.find("b").expect("known").section.title, "All primers");
        assert_eq!(tree.clone().with_others([package("b")]), tree);
        let tree = tree.with_others([package("b"), package("c")]);
        let place = tree.find("c").expect("known");
        assert_eq!(place.section.title, "Further primers");
        assert_eq!(Tree::default().with_others([]), Tree::default());
    }

    #[test]
    fn a_primer_is_found_by_each_of_its_titles() {
        let tree = tree(vec![vec![topic("base", &[]), topic("line", &["base"])]]);
        for title in ["LINE", "line", "more on line"] {
            let place = tree.named(title).expect("known");
            assert_eq!(place.topic.id, "line", "{title}");
        }
        assert!(tree.named("on line").is_none());
    }

    #[test]
    fn foundations_and_successors_mirror_each_other() {
        let tree = tree(vec![
            vec![topic("a", &[]), topic("b", &["a"]), topic("c", &["b", "a"])],
            vec![topic("d", &["a", "unknown"])],
        ]);
        assert_eq!(names(&tree.foundations("c")), ["b", "a"]);
        assert_eq!(names(&tree.foundations("d")), ["a"]);
        assert_eq!(names(&tree.successors("a")), ["b", "c", "d"]);
        assert!(tree.foundations("unknown").is_empty() && tree.successors("c").is_empty());
    }

    #[test]
    fn a_circle_never_locks_a_primer() {
        let tree = tree(vec![vec![
            topic("a", &["c"]),
            topic("b", &["a"]),
            topic("c", &["b", "root"]),
            topic("root", &["root"]),
            topic("after", &["c"]),
        ]]);
        for id in ["a", "b", "root"] {
            assert!(tree.foundations(id).is_empty(), "{id}");
        }
        // What does not belong to the circle still counts
        assert_eq!(names(&tree.foundations("c")), ["root"]);
        assert_eq!(names(&tree.foundations("after")), ["c"]);
        assert_eq!(names(&tree.successors("c")), ["after"]);
    }
}
