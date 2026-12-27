//! Rules of Primer without a user interface.
//!
//! The crate contains everything that can be decided without a window: reading and checking packages,
//! turning their text into safe HTML, running quizzes, recording progress, keeping the library up to
//! date, collecting remarks, and talking to the tutor. The Windows program and the web app connect these
//! parts to the screen.

pub mod areas;
pub mod files;
pub mod library;
pub mod markdown;
pub mod package;
pub mod practice;
pub mod progress;
pub mod quiz;
pub mod remarks;
pub mod settings;
pub mod storage;
pub mod transfer;
pub mod tutor;

pub use package::{Issue, IssueCode, Package};
