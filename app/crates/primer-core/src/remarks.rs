//! Remarks on passages that the learner finds wrong or unclear, and the message that takes them to
//! Claude.
//!
//! The program never changes a package. A remark waits here until the learner copies it into a
//! conversation with Claude, where the package is corrected and reviewed again.

use jiff::Timestamp;
use serde::{Deserialize, Serialize};
use std::fmt::Write as _;
use thiserror::Error;
use uuid::Uuid;

/// Longest passage that is kept, in characters.
const PASSAGE_LIMIT: usize = 1500;

/// Longest comment, in characters.
const COMMENT_LIMIT: usize = 4000;

/// What is the matter with a passage.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum RemarkKind {
    /// The learner believes that something is wrong.
    Wrong,
    /// The learner does not understand it.
    Unclear,
    /// Anything else, for example something missing or too long.
    Other,
}

impl RemarkKind {
    fn name(self) -> &'static str {
        match self {
            Self::Wrong => "Wrong",
            Self::Unclear => "Unclear",
            Self::Other => "Other",
        }
    }
}

/// What the learner has entered.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Entry {
    /// Identifier of the package.
    pub package: String,
    /// Part or page of the package as it stands in its address, for example `explainer`.
    pub part: String,
    /// Identifier of the section, if the page has sections.
    #[serde(default)]
    pub section: Option<String>,
    /// The place in words, for example `Explainer, section “Ranks”`.
    pub place: String,
    /// The selected passage. Without one, the remark concerns the whole place.
    #[serde(default)]
    pub passage: Option<String>,
    /// What is the matter.
    pub kind: RemarkKind,
    /// The learner's explanation; may be empty if there is a passage.
    pub comment: String,
}

/// A stored remark.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Remark {
    /// Identifier of the remark.
    pub id: Uuid,
    /// Time of the remark.
    pub at: Timestamp,
    /// Title of the package.
    pub title: String,
    /// Version of the package that the learner has read.
    pub version: String,
    /// What the learner has entered.
    #[serde(flatten)]
    pub entry: Entry,
    /// When the learner has copied it for Claude.
    #[serde(default)]
    pub copied: Option<Timestamp>,
}

/// A remark without any content.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Error)]
#[error("Select a passage or write what is wrong or unclear.")]
pub struct EmptyRemark;

impl Remark {
    /// Creates a remark on a package. Very long texts are shortened.
    pub fn new(title: &str, version: &str, mut entry: Entry) -> Result<Self, EmptyRemark> {
        entry.comment = shorten(&entry.comment, COMMENT_LIMIT);
        entry.passage = entry
            .passage
            .map(|passage| shorten(&passage, PASSAGE_LIMIT))
            .filter(|passage| !passage.is_empty());
        if entry.comment.is_empty() && entry.passage.is_none() {
            return Err(EmptyRemark);
        }
        Ok(Self {
            id: Uuid::new_v4(),
            at: Timestamp::now(),
            title: title.to_owned(),
            version: version.to_owned(),
            entry,
            copied: None,
        })
    }
}

fn shorten(text: &str, limit: usize) -> String {
    let text = text.trim();
    if text.chars().count() <= limit {
        return text.to_owned();
    }
    let start: String = text.chars().take(limit).collect();
    format!("{} […]", start.trim_end())
}

/// Message for a conversation with Claude, with the remarks sorted by package.
pub fn message(remarks: &[&Remark]) -> String {
    let mut out = String::from(
        "Here are my remarks on Primer packages, copied from the app. Please use the skill \"primer-package\". \
Check each remark against the sources, correct the package where I am right, and tell me for each one \
what you have changed or why nothing changes.\n",
    );
    let mut packages: Vec<(&str, &str, &str)> = Vec::new();
    for remark in remarks {
        let package = (
            remark.entry.package.as_str(),
            remark.version.as_str(),
            remark.title.as_str(),
        );
        if !packages.contains(&package) {
            packages.push(package);
        }
    }
    for package in packages {
        let (id, version, title) = package;
        let _ = write!(out, "\n## {title} ({id}, version {version})\n");
        let of_package = remarks
            .iter()
            .filter(|remark| remark.entry.package == id && remark.version == version);
        for (number, remark) in of_package.enumerate() {
            let entry = &remark.entry;
            let _ = write!(
                out,
                "\n{}. {}. {}{}\n",
                number + 1,
                entry.kind.name(),
                entry.place,
                entry
                    .section
                    .as_ref()
                    .map_or_else(String::new, |section| format!(
                        " ({}#{section})",
                        entry.part
                    ))
            );
            if let Some(passage) = &entry.passage {
                let _ = writeln!(out, "   Passage: \"{}\"", one_line(passage));
            }
            if !entry.comment.is_empty() {
                let _ = writeln!(out, "   My comment: {}", one_line(&entry.comment));
            }
        }
    }
    out
}

/// Text without line breaks, so that the list keeps its form.
fn one_line(text: &str) -> String {
    text.split_whitespace().collect::<Vec<_>>().join(" ")
}

#[cfg(test)]
mod tests {
    use super::*;

    fn entry(package: &str, passage: Option<&str>, comment: &str) -> Entry {
        Entry {
            package: package.into(),
            part: "explainer".into(),
            section: Some("ranks".into()),
            place: "Explainer, section “Ranks”".into(),
            passage: passage.map(str::to_owned),
            kind: RemarkKind::Unclear,
            comment: comment.into(),
        }
    }

    #[test]
    fn a_remark_needs_a_passage_or_a_comment() {
        assert_eq!(
            Remark::new("A", "1.0.0", entry("a", Some("  "), " ")),
            Err(EmptyRemark)
        );
        assert!(Remark::new("A", "1.0.0", entry("a", None, "Too long.")).is_ok());
        let long = "x".repeat(5000);
        let remark = Remark::new("A", "1.0.0", entry("a", Some(&long), "")).expect("has a passage");
        let passage = remark.entry.passage.expect("kept");
        assert!(passage.ends_with(" […]") && passage.chars().count() < 1600);
    }

    #[test]
    fn the_message_sorts_the_remarks_by_package() {
        let remark = |package: &str, title: &str, passage, comment: &str| {
            Remark::new(title, "1.0.0", entry(package, passage, comment)).expect("valid")
        };
        let remarks = [
            remark(
                "a",
                "First",
                Some("The rank is\nthe middle."),
                "Which middle?",
            ),
            remark("b", "Second", None, "An example is missing."),
            remark("a", "First", Some("Another passage"), ""),
        ];
        let text = message(&remarks.iter().collect::<Vec<_>>());
        let first = text
            .find("## First (a, version 1.0.0)")
            .expect("first package");
        let second = text
            .find("## Second (b, version 1.0.0)")
            .expect("second package");
        assert!(first < second);
        assert!(text.contains(
            "1. Unclear. Explainer, section “Ranks” (explainer#ranks)\n   Passage: \"The rank is the middle.\"\n   My comment: Which middle?\n"
        ));
        assert!(text[..second].contains("2. Unclear."));
        assert_eq!(text.matches("My comment").count(), 2);
    }

    #[test]
    fn stored_remarks_can_be_read_again() {
        let remark = Remark::new("A", "1.0.0", entry("a", Some("x"), "y")).expect("valid");
        let json = serde_json::to_string(&remark).expect("JSON");
        assert_eq!(
            serde_json::from_str::<Remark>(&json).expect("readable"),
            remark
        );
    }
}
