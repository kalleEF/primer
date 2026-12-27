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
    /// Whether some of the code has come from a file, and the learner has not allowed it yet.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub from_file: bool,
}

/// Changed code of a cell. If it equals the original, the learner has put the cell back.
#[derive(Debug, Clone, Default, PartialEq, Eq, Serialize, Deserialize)]
#[serde(default)]
pub struct Change {
    /// Code of the learner.
    pub text: String,
    /// Code of the package at the time of the change.
    pub original: String,
    /// Time of the last change. Files from before version 1.4 do not have it.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub at: Option<Timestamp>,
}

impl Change {
    fn is_undone(&self) -> bool {
        self.text == self.original
    }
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

impl Attempt {
    /// Work on the same task on two devices. The first solution counts.
    fn with(self, other: &Self) -> Self {
        Self {
            checks: self.checks.max(other.checks),
            hints: self.hints.max(other.hints),
            solution: self.solution || other.solution,
            solved: match (self.solved, other.solved) {
                (Some(one), Some(two)) => Some(one.min(two)),
                (one, two) => one.or(two),
            },
        }
    }
}

impl Workbook {
    /// Current code of a cell.
    pub fn text<'a>(&'a self, step: &'a Step) -> &'a str {
        match self.code.get(&step.label) {
            Some(change) if !change.is_undone() => &change.text,
            _ => &step.code,
        }
    }

    /// Stores new code. A cell that was never changed has no entry. One that was put back keeps the time
    /// of this, so that an older file does not bring the changes back.
    pub fn write(&mut self, step: &Step, text: &str) {
        let undone = text.trim_end() == step.code.trim_end();
        if undone && !self.code.contains_key(&step.label) {
            return;
        }
        let text = if undone { &step.code } else { text };
        let change = self.code.entry(step.label.clone()).or_default();
        if change.text != text {
            text.clone_into(&mut change.text);
            change.at = Some(Timestamp::now());
        }
        step.code.clone_into(&mut change.original);
    }

    /// Adds the work from a file, and returns the number of cells and tasks that are new or have
    /// changed. If the learner has changed a cell in both, the later change counts. The learner has to
    /// allow new code, because a file can come from anywhere.
    pub fn add(&mut self, other: Self) -> usize {
        let mut changes = 0;
        for (label, change) in other.code {
            let is_new = match self.code.get(&label) {
                Some(known) => known.text != change.text && known.at < change.at,
                None => !change.is_undone(),
            };
            if is_new {
                self.from_file |= !change.is_undone();
                self.code.insert(label, change);
                changes += 1;
            }
        }
        for (label, attempt) in other.tasks {
            let known = self.attempt(&label);
            let both = known.clone().with(&attempt);
            if both != known {
                self.tasks.insert(label, both);
                changes += 1;
            }
        }
        changes
    }

    /// Whether a new version of the package has other code in a cell that the learner has changed.
    pub fn is_outdated(&self, step: &Step) -> bool {
        self.code
            .get(&step.label)
            .is_some_and(|change| !change.is_undone() && change.original != step.code)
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
        assert_eq!(book.text(&original), "x <- ____");
        let next = step("y <- ____");
        assert_eq!(
            book.text(&next),
            "y <- ____",
            "nothing of the learner is left"
        );
        assert!(!book.is_outdated(&next));

        let mut other = Workbook::default();
        other.write(&original, "x <- ____");
        assert!(other.code.is_empty(), "a cell without changes has no entry");
        assert!(has_blank("x <- ____") && !has_blank("x__y <- 1"));
        assert!(has_open_step("# Plan\n____\nx") && !has_open_step("x <- ____"));
    }

    #[test]
    fn work_from_two_devices_is_joined() {
        let time = |second| Timestamp::from_second(second).ok();
        let change = |text: &str, at| Change {
            text: text.into(),
            original: "x".into(),
            at,
        };
        let book = |code: Vec<(&str, Change)>, attempt: Attempt| Workbook {
            code: code
                .into_iter()
                .map(|(label, change)| (label.to_owned(), change))
                .collect(),
            tasks: BTreeMap::from([("t".to_owned(), attempt)]),
            trusted: None,
            from_file: false,
        };
        let here = book(
            vec![
                ("a", change("here", time(20))),
                ("b", change("here", time(20))),
                ("c", change("here", None)),
            ],
            Attempt {
                checks: 3,
                solved: time(50),
                ..Attempt::default()
            },
        );
        let there = book(
            vec![
                ("a", change("there", time(10))),
                ("b", change("there", time(30))),
                ("c", change("there", time(5))),
                ("d", change("there", None)),
            ],
            Attempt {
                checks: 1,
                hints: 2,
                solved: time(40),
                ..Attempt::default()
            },
        );

        let mut one = here.clone();
        assert_eq!(one.add(there.clone()), 4, "b, c, d and the task");
        let text = |label: &str| one.code[label].text.clone();
        assert_eq!(
            ["a", "b", "c", "d"].map(text),
            ["here", "there", "there", "there"]
        );
        let attempt = one.attempt("t");
        assert_eq!((attempt.checks, attempt.hints), (3, 2));
        assert_eq!(attempt.solved, time(40));

        assert_eq!(one.clone().add(there.clone()), 0, "twice does no harm");
        let mut other = there;
        other.add(here);
        assert_eq!(one, other, "the direction does not matter");
    }

    #[test]
    fn an_older_file_does_not_bring_back_what_was_undone() {
        let cell = step("x <- ____");
        let mut book = Workbook::default();
        book.write(&cell, "x <- 1");
        let backup = book.clone();
        book.write(&cell, "x <- ____");
        assert_eq!(book.add(backup.clone()), 0);
        assert_eq!(book.text(&cell), "x <- ____");
        assert!(!book.from_file);

        // On another device, the step back is the newer change, and it needs no permission
        let mut other = backup;
        assert_eq!(other.add(book.clone()), 1);
        assert_eq!(other.text(&cell), "x <- ____");
        assert!(!other.from_file);
        assert_eq!(Workbook::default().add(book), 0);
    }

    #[test]
    fn the_time_of_a_change_belongs_to_its_text() {
        let mut book = Workbook::default();
        book.write(&step("x <- ____"), "x <- 1");
        let first = book.code["a"].at;
        assert!(first.is_some());
        book.write(&step("y <- ____"), "x <- 1");
        assert_eq!(book.code["a"].at, first, "a run stores the same text again");
        assert!(!book.is_outdated(&step("y <- ____")));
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
