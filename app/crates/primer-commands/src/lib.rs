//! Everything that the interface can ask for.
//!
//! The Windows program and the web app show the same pages and follow the same rules. This crate holds
//! what they share: the state while Primer runs, the views that the pages receive, the commands
//! behind the buttons, and the work with R. What differs stays outside: the program starts R, Claude
//! Code and Git on the computer, and the web app brings its own R and has no tutor.

pub mod commands;
pub mod error;
pub mod practice;
pub mod state;
pub mod tree;
pub mod views;

pub use error::{Kind, Problem, Result};
pub use state::{AppState, Place};
