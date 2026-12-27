//! Important sources that have not been read. A package that lacks one is locked.

use super::model::{Basis, Claim, ClaimKind, ReadDepth, SourceKind};
use super::{Package, Source};
use serde::{Deserialize, Serialize};
use std::collections::BTreeSet;

/// Kinds of sources that every package needs.
const REQUIRED_KINDS: [(&[SourceKind], &str); 4] = [
    (
        &[SourceKind::Textbook, SourceKind::Handbook],
        "textbook or handbook",
    ),
    (&[SourceKind::Methods], "methods paper"),
    (
        &[SourceKind::Teaching, SourceKind::Software],
        "teaching resource or software documentation",
    ),
    (
        &[SourceKind::Application, SourceKind::Policy],
        "application or policy document",
    ),
];

/// An important source that is missing.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct MissingSource {
    /// Identifier.
    pub id: String,
    /// Full reference.
    pub reference: String,
    /// Address for the browser.
    pub address: Option<String>,
    /// What the source is needed for.
    pub reasons: Vec<String>,
}

impl Package {
    /// Important sources that have not been read in full text. The package is locked until this
    /// list is empty.
    pub fn missing_sources(&self) -> Vec<MissingSource> {
        self.sources
            .iter()
            .filter(|source| !source.read.reached_the_text())
            .filter_map(|source| {
                let statements = self.weak_statements(source);
                let reasons = std::iter::once(source.used_for.clone())
                    .chain(statements.iter().map(|claim| {
                        format!(
                            "This statement rests on its abstract so far: {}",
                            claim.text
                        )
                    }))
                    .collect();
                (source.key || !statements.is_empty()).then(|| MissingSource {
                    id: source.id.clone(),
                    reference: source.reference(),
                    address: source.publisher_address(),
                    reasons,
                })
            })
            .collect()
    }

    /// Kinds of sources that every package needs and of which this one has read none.
    pub(super) fn missing_kinds(&self) -> Vec<&'static str> {
        let read = |kinds: &[SourceKind]| {
            self.sources
                .iter()
                .any(|source| source.read != ReadDepth::NotRead && kinds.contains(&source.kind))
        };
        REQUIRED_KINDS
            .iter()
            .filter(|(kinds, _)| !read(kinds))
            .map(|&(_, name)| name)
            .collect()
    }

    /// Statements that need the full text of a source and have only its abstract: definitions,
    /// positions, and everything in the explainer, the practice, the cheat sheet or an answer key.
    fn weak_statements(&self, source: &Source) -> Vec<&Claim> {
        let taught = self.taught_statements();
        self.claims
            .iter()
            .filter(|claim| {
                claim.basis == Basis::Abstract
                    && claim
                        .support
                        .iter()
                        .any(|support| support.source == source.id)
                    && (matches!(claim.kind, ClaimKind::Definition | ClaimKind::Position)
                        || taught.contains(&claim.id))
            })
            .collect()
    }

    /// Statements that the learner is supposed to take away.
    fn taught_statements(&self) -> BTreeSet<String> {
        let mut taught: BTreeSet<String> = BTreeSet::new();
        taught.extend(self.render_explainer(&|path| path.to_owned()).claims);
        taught.extend(self.practice.render().1.claims);
        taught.extend(self.sheet.summary().claims);
        taught.extend(
            self.practice
                .tasks
                .tasks
                .iter()
                .flat_map(|task| task.claims.iter().cloned()),
        );
        taught.extend(
            self.questions
                .iter()
                .flat_map(|question| question.claims.iter().cloned()),
        );
        taught
    }
}
