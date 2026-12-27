//! Errors as the interface receives them.

use serde::Serialize;
use std::fmt::Display;

/// Kind of problem. The interface chooses its advice from it.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Kind {
    /// The input cannot be used as it is.
    Input,
    /// Files cannot be read or written.
    Storage,
    /// The package does not exist or cannot be read.
    Package,
    /// The package is not released.
    Locked,
    /// The content of the package has not arrived yet. The message is its identifier. The page of the
    /// web app fetches the content and repeats the command.
    NotLoaded,
    /// Git is missing.
    GitMissing,
    /// Git reported a problem.
    Git,
    /// Claude Code is missing.
    TutorMissing,
    /// Claude Code is not signed in.
    TutorSignIn,
    /// Claude Code lacks a required option.
    TutorOutdated,
    /// The usage limit of the Claude plan was reached.
    TutorLimit,
    /// Any other problem with the tutor.
    Tutor,
    /// R is missing.
    RMissing,
    /// R is too old.
    ROutdated,
    /// R is working on another step.
    RBusy,
    /// The learner has not allowed the code of an imported package yet.
    Untrusted,
    /// Any other problem with R.
    R,
}

/// Problem with an explanation for the learner.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Problem {
    /// Kind of problem.
    pub kind: Kind,
    /// Explanation.
    pub message: String,
}

impl Problem {
    /// Creates a problem.
    pub fn new(kind: Kind, message: impl Display) -> Self {
        Self {
            kind,
            message: message.to_string(),
        }
    }
}

impl From<std::io::Error> for Problem {
    fn from(error: std::io::Error) -> Self {
        Self::new(
            Kind::Storage,
            format!("Reading or writing a file failed: {error}"),
        )
    }
}

/// Result of a command.
pub type Result<T> = std::result::Result<T, Problem>;
