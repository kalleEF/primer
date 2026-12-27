//! Whether a package is open for learning.
//!
//! A learner meets only released packages. A package is released when all important sources were
//! read, the independent review was passed, and no file has changed since. A package whose code
//! reaches beyond the practice stays closed as well, because anyone can renew review and seal.

use super::missing::MissingSource;
use super::validate::{check_safety, review_issues};
use super::{Package, Seal};
use serde::{Deserialize, Serialize};

/// State of a package from the learner's point of view.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(tag = "state", rename_all = "snake_case")]
pub enum Release {
    /// Open for learning.
    Open {
        /// Date of the release.
        since: String,
    },
    /// Important sources are missing.
    MissingSources {
        /// The sources.
        sources: Vec<MissingSource>,
    },
    /// The independent review is not complete or was not passed.
    InReview,
    /// A file differs from the released version.
    Changed,
    /// The package contains code that the program does not run.
    Unsafe,
}

impl Release {
    /// Whether the package is open for learning.
    pub fn is_open(&self) -> bool {
        matches!(self, Self::Open { .. })
    }
}

impl Package {
    /// State of the package from the learner's point of view.
    pub fn release(&self) -> Release {
        if !check_safety(self).is_empty() {
            return Release::Unsafe;
        }
        let sources = self.missing_sources();
        if !sources.is_empty() {
            return Release::MissingSources { sources };
        }
        let complete = self.missing_kinds().is_empty() && review_issues(self).is_empty();
        match &self.seal {
            Seal::Intact { sealed } if complete => Release::Open {
                since: sealed.clone(),
            },
            Seal::Changed { .. } => Release::Changed,
            Seal::Intact { .. } | Seal::Missing => Release::InReview,
        }
    }
}
