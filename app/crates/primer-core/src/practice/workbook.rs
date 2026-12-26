//! What the learner has written and solved in a practice.

use super::worksheet::{BLANK, Step};
use jiff::Timestamp;
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;

/// Code and results of the learner for one package. Missing fields take their default value, so the
/// file stays readable when the program gets new ones.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct Workbook {
    /// Code cells that the learner has changed, by label.
    pub code: BTreeMap<String, Change>,
    /// Tasks that the learner has tried, by label.
    pub tasks: BTreeMap<String, Attempt>,
    /// Content of an imported package whose code the learner has allowed to run.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub trusted: Option<String>,
}

/// Changed code of a cell.
#[derive(Debug, Clone, Default, PartialEq, Eq, Serialize, Deserialize)]
#[serde(default)]
pub struct Change {
    /// Code of the learner.
    pub text: String,
    /// Code of the package at the time of the change.
    pub original: String,
}

/// Work on a task.
#[derive(Debug, Clone, Default, PartialEq, Eq, Serialize, Deserialize)]
#[serde(default)]
pub struct Attempt {
    /// Number of checks.
    pub checks: u32,
    /// Number of hints that were opened.
    pub hints: usize,
    /// Whether the solution was opened before the task was solved.
    pub solution: bool,
    /// Time at which the task was solved.
    pub solved: Option<Timestamp>,
}

impl Workbook {
    /// Current code of a cell.
    pub fn text<'a>(&'a self, step: &'a Step) -> &'a str {
        self.code
            .get(&step.label)
            .map_or(&step.code, |change| &change.text)
    }

    /// Stores new code. Code that equals the original is not kept.
    pub fn write(&mut self, step: &Step, text: &str) {
        if text.trim_end() == step.code.trim_end() {
            self.code.remove(&step.label);
        } else {
            let change = Change {
                text: text.to_owned(),
                original: step.code.clone(),
            };
            self.code.insert(step.label.clone(), change);
        }
    }

    /// Whether a new version of the package has other code in a cell that the learner has changed.
    pub fn is_outdated(&self, step: &Step) -> bool {
        self.code
            .get(&step.label)
            .is_some_and(|change| change.original != step.code)
    }

    /// Work on a task so far.
    pub fn attempt(&self, label: &str) -> Attempt {
        self.tasks.get(label).cloned().unwrap_or_default()
    }

    /// Work on a task, to be changed.
    pub fn attempt_mut(&mut self, label: &str) -> &mut Attempt {
        self.tasks.entry(label.to_owned()).or_default()
    }

    /// Whether the solution of a task may be shown: after the first check or the last hint.
    pub fn may_see_solution(&self, label: &str, hints: usize) -> bool {
        let attempt = self.attempt(label);
        attempt.checks > 0 || attempt.hints >= hints || attempt.solved.is_some()
    }
}

/// Whether code still contains a place that the learner has to complete.
pub fn has_blank(code: &str) -> bool {
    code.contains(BLANK)
}

/// Whether a task leaves a whole step to the learner: a line with nothing but the blank.
pub fn has_open_step(code: &str) -> bool {
    code.lines().any(|line| line.trim() == BLANK)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::practice::worksheet::StepKind;

    fn step(code: &str) -> Step {
        Step {
            label: "a".into(),
            kind: StepKind::Task,
            code: code.into(),
            width: 7.0,
            height: 4.0,
            alt: String::new(),
        }
    }

    #[test]
    fn only_changes_are_kept() {
        let mut book = Workbook::default();
        let original = step("x <- ____");
        assert_eq!(book.text(&original), "x <- ____");
        book.write(&original, "x <- 1");
        assert_eq!(book.text(&original), "x <- 1");
        assert!(!book.is_outdated(&original));
        assert!(
            book.is_outdated(&step("y <- ____")),
            "the package has new code"
        );
        book.write(&original, "x <- ____\n");
        assert!(book.code.is_empty());
        assert!(has_blank("x <- ____") && !has_blank("x__y <- 1"));
        assert!(has_open_step("# Plan\n____\nx") && !has_open_step("x <- ____"));
    }

    #[test]
    fn the_solution_opens_after_an_attempt() {
        let mut book = Workbook::default();
        assert!(!book.may_see_solution("a", 2));
        book.attempt_mut("a").hints = 2;
        assert!(book.may_see_solution("a", 2));
        book.attempt_mut("b").checks = 1;
        assert!(book.may_see_solution("b", 2));
        let text = serde_json::to_string(&book).expect("JSON");
        assert_eq!(
            serde_json::from_str::<Workbook>(&text).expect("readable"),
            book
        );
        let older: Workbook =
            serde_json::from_str(r#"{"tasks": {"a": {"checks": 1}}}"#).expect("readable");
        assert_eq!(older.attempt("a").checks, 1);
    }
}
