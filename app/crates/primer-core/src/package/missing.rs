//! Important sources that have not been read. A package that lacks one is locked.

use super::model::{Basis, ClaimKind, ReadDepth, SourceKind};
use super::{Package, Source};
use serde::Serialize;
use std::collections::BTreeSet;

/// Kinds of sources that every package needs.
pub(super) const REQUIRED_KINDS: [(&[SourceKind], &str); 4] = [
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
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct MissingSource {
    /// Identifier, or `None` if a whole kind of source is missing.
    pub id: Option<String>,
    /// Full reference, or the kind of source that is needed.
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
        let mut missing: Vec<MissingSource> = self
            .sources
            .iter()
            .filter(|source| !source.read.reached_the_text())
            .filter_map(|source| {
                let mut reasons = Vec::new();
                if source.key {
                    reasons.push(source.used_for.clone());
                }
                let statements = self.weak_statements(source);
                if !statements.is_empty() {
                    reasons.push(format!(
                        "Statements that rest on its abstract: {}",
                        statements.join(", ")
                    ));
                }
                (!reasons.is_empty()).then(|| MissingSource {
                    id: Some(source.id.clone()),
                    reference: source.reference(),
                    address: source.address(),
                    reasons,
                })
            })
            .collect();
        for (kinds, name) in REQUIRED_KINDS {
            if !self.has_read(kinds) {
                missing.push(MissingSource {
                    id: None,
                    reference: format!("A {name}"),
                    address: None,
                    reasons: vec!["Every package needs a source of this kind.".to_owned()],
                });
            }
        }
        missing
    }

    /// Whether at least one source of these kinds was read.
    pub(super) fn has_read(&self, kinds: &[SourceKind]) -> bool {
        self.sources
            .iter()
            .any(|source| source.read != ReadDepth::NotRead && kinds.contains(&source.kind))
    }

    /// Statements that need the full text of a source and have only its abstract: definitions,
    /// positions, and everything in the explainer, the practice or an answer key.
    fn weak_statements(&self, source: &Source) -> Vec<&str> {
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
            .map(|claim| claim.id.as_str())
            .collect()
    }

    /// Statements that the learner is supposed to take away.
    fn taught_statements(&self) -> BTreeSet<String> {
        let mut taught: BTreeSet<String> = BTreeSet::new();
        taught.extend(self.render_explainer(&|path| path.to_owned()).claims);
        taught.extend(self.practice.render().1.claims);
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
