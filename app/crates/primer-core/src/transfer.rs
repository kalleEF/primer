//! The learner's progress as a file that goes from one device to another.
//!
//! The file adds to what a device knows already. Nothing is ever replaced by something older, so it can
//! be loaded twice, or in both directions, without harm. Settings and conversations with the tutor stay
//! where they are.

use crate::Package;
use crate::practice::Workbook;
use crate::progress::Event;
use crate::quiz::Session;
use crate::remarks::Remark;
use jiff::Timestamp;
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::collections::{BTreeMap, BTreeSet};
use thiserror::Error;

/// Version of the file.
const FORMAT: u32 = 1;

/// Content of the file.
#[derive(Debug, Clone, Default, PartialEq)]
pub struct Progress {
    /// The record of learning events.
    pub events: Vec<Event>,
    /// The latest quiz and refresher of each package.
    pub sessions: Vec<Session>,
    /// Code and tasks of the practices by package.
    pub practices: BTreeMap<String, Workbook>,
    /// Remarks on the packages.
    pub remarks: Vec<Remark>,
}

/// The file as it is written. Its first field tells it from any other JSON file.
#[derive(Serialize, Deserialize)]
struct File {
    primer_progress: u32,
    saved: Timestamp,
    events: Vec<Value>,
    #[serde(default)]
    sessions: Vec<Value>,
    #[serde(default)]
    practices: BTreeMap<String, Workbook>,
    #[serde(default)]
    remarks: Vec<Value>,
}

/// Reason why a file cannot be loaded.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Error)]
pub enum NotProgress {
    /// It was not written by Primer.
    #[error("This file does not contain progress from Primer.")]
    Other,
    /// It was written by a later version.
    #[error("This file comes from a newer version of Primer. Bring this one up to date first.")]
    Newer,
}

impl Progress {
    /// Writes the file.
    pub fn write(&self) -> serde_json::Result<String> {
        let mut practices = self.practices.clone();
        for workbook in practices.values_mut() {
            // The learner allows code on each device
            workbook.trusted = None;
            workbook.from_file = false;
        }
        serde_json::to_string_pretty(&File {
            primer_progress: FORMAT,
            saved: Timestamp::now(),
            events: values(&self.events)?,
            sessions: values(&self.sessions)?,
            practices,
            remarks: values(&self.remarks)?,
        })
    }

    /// Reads the file. Single entries that this version does not know are left out.
    pub fn read(text: &str) -> Result<Self, NotProgress> {
        #[derive(Deserialize)]
        struct Header {
            primer_progress: u32,
        }
        let header: Header = serde_json::from_str(text).map_err(|_| NotProgress::Other)?;
        if header.primer_progress > FORMAT {
            return Err(NotProgress::Newer);
        }
        let file: File = serde_json::from_str(text).map_err(|_| NotProgress::Other)?;
        // Identifiers become names of files, so only valid ones may pass
        let known = |id: &str| Package::is_valid_id(id);
        let mut progress = Self {
            events: readable(file.events),
            sessions: readable(file.sessions),
            practices: file.practices,
            remarks: readable(file.remarks),
        };
        progress.events.retain(|event| known(&event.package));
        progress.sessions.retain(|session| known(&session.package));
        progress.practices.retain(|package, _| known(package));
        Ok(progress)
    }
}

fn values<T: Serialize>(entries: &[T]) -> serde_json::Result<Vec<Value>> {
    entries.iter().map(serde_json::to_value).collect()
}

fn readable<T: for<'de> Deserialize<'de>>(entries: Vec<Value>) -> Vec<T> {
    entries
        .into_iter()
        .filter_map(|entry| serde_json::from_value(entry).ok())
        .collect()
}

/// Events that are not known yet.
pub fn new_events(known: &[Event], other: Vec<Event>) -> Vec<Event> {
    let text = |event: &Event| serde_json::to_string(event).unwrap_or_default();
    let mut seen: BTreeSet<String> = known.iter().map(text).collect();
    other
        .into_iter()
        .filter(|event| seen.insert(text(event)))
        .collect()
}

/// Adds remarks that are not known yet, and returns their number.
pub fn add_remarks(known: &mut Vec<Remark>, other: Vec<Remark>) -> usize {
    let before = known.len();
    for remark in other {
        match known.iter_mut().find(|entry| entry.id == remark.id) {
            Some(entry) => entry.copied = entry.copied.or(remark.copied),
            None => known.push(remark),
        }
    }
    known.sort_by_key(|remark| remark.at);
    known.len() - before
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::package::Part;
    use crate::progress::EventKind;
    use crate::remarks::{Entry, RemarkKind};

    fn event(second: i64, package: &str) -> Event {
        Event {
            at: Timestamp::from_second(second).expect("valid"),
            package: package.into(),
            version: "1.0.0".into(),
            kind: EventKind::PartMarked {
                part: Part::Toy,
                done: true,
            },
        }
    }

    fn remark(comment: &str) -> Remark {
        let entry = Entry {
            package: "mean".into(),
            part: "toy".into(),
            section: None,
            place: "Toy example".into(),
            passage: None,
            kind: RemarkKind::Unclear,
            comment: comment.into(),
        };
        Remark::new("Mean", "1.0.0", entry).expect("not empty")
    }

    #[test]
    fn a_file_holds_everything_but_permissions() {
        let progress = Progress {
            events: vec![event(1, "mean")],
            sessions: Vec::new(),
            practices: BTreeMap::from([(
                "mean".to_owned(),
                Workbook {
                    trusted: Some("content".into()),
                    from_file: true,
                    ..Workbook::default()
                },
            )]),
            remarks: vec![remark("a")],
        };
        let text = progress.write().expect("writable");
        let read = Progress::read(&text).expect("readable");
        assert_eq!(read.events, progress.events);
        assert_eq!(read.remarks, progress.remarks);
        assert_eq!(read.practices["mean"].trusted, None);
        assert!(!read.practices["mean"].from_file);
    }

    #[test]
    fn other_files_are_refused() {
        for text in ["", "[]", "{}", "{\"events\":[]}", "x,y\n1,2"] {
            assert_eq!(Progress::read(text), Err(NotProgress::Other), "{text}");
        }
        let newer = r#"{"primer_progress":2,"anything":1}"#;
        assert_eq!(Progress::read(newer), Err(NotProgress::Newer));
    }

    #[test]
    fn strange_entries_are_left_out() {
        let good = serde_json::to_string(&event(1, "mean")).expect("writable");
        let outside = serde_json::to_string(&event(1, "../../settings")).expect("writable");
        let text = format!(
            r#"{{"primer_progress":1,"saved":"2026-12-27T10:00:00Z",
                "events":[{good},{outside},{{"event":"from_the_future"}}],
                "practices":{{"../x":{{}},"mean":{{}}}}}}"#
        );
        let read = Progress::read(&text).expect("readable");
        assert_eq!(read.events, [event(1, "mean")]);
        assert_eq!(read.practices.keys().collect::<Vec<_>>(), ["mean"]);
    }

    #[test]
    fn nothing_is_added_twice() {
        let known = [event(1, "mean"), event(2, "mean")];
        let other = vec![event(2, "mean"), event(3, "mean"), event(3, "mean")];
        assert_eq!(new_events(&known, other), [event(3, "mean")]);

        let (first, second) = (remark("a"), remark("b"));
        let mut remarks = vec![first.clone()];
        let copied = Remark {
            copied: Some(first.at),
            ..first
        };
        assert_eq!(add_remarks(&mut remarks, vec![copied, second]), 1);
        assert_eq!(remarks.len(), 2);
        assert!(remarks[0].copied.is_some());
        let again = remarks.clone();
        assert_eq!(add_remarks(&mut remarks, again), 0);
    }
}
