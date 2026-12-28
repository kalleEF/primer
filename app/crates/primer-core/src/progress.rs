//! Record of learning events.
//!
//! Events are appended to a text file, one JSON object per line. Nothing is ever rewritten, so
//! the record can be read with any tool, for example `jsonlite::stream_in()` in R.

use crate::files;
use crate::package::Part;
use crate::quiz::{Answer, Confidence, Mode, Outcome, Session};
use jiff::Timestamp;
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet};
use std::io;
use std::path::PathBuf;
use uuid::Uuid;

/// One line of the record.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Event {
    /// Time of the event.
    pub at: Timestamp,
    /// Identifier of the package.
    pub package: String,
    /// Version of the package.
    pub version: String,
    /// What happened.
    #[serde(flatten)]
    pub kind: EventKind,
}

/// What happened.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(tag = "event", rename_all = "snake_case")]
pub enum EventKind {
    /// The learner opened a part of a primer for the first time.
    PartOpened {
        /// The part.
        part: Part,
    },
    /// The learner marked a part as done or took the mark back.
    PartMarked {
        /// The part.
        part: Part,
        /// Whether it is done.
        done: bool,
    },
    /// The learner chose which parts to work through.
    PlanChosen {
        /// The chosen parts.
        parts: BTreeSet<Part>,
    },
    /// A quiz or refresher began.
    SessionStarted {
        /// Identifier of the session.
        session: Uuid,
        /// Quiz or refresher.
        mode: Mode,
    },
    /// The learner wrote down what they remember.
    Recalled {
        /// The text.
        text: String,
    },
    /// A question was answered.
    Answered {
        /// Identifier of the session.
        session: Uuid,
        /// Quiz or refresher.
        mode: Mode,
        /// Identifier of the question.
        question: String,
        /// Answer of the learner.
        answer: Answer,
        /// Confidence before the result was shown.
        confidence: Confidence,
        /// Whether the answer counts as correct.
        correct: bool,
        /// Share of the point.
        score: f64,
        /// Number of hints that were opened.
        hints: usize,
    },
    /// A task of the R practice was solved.
    TaskSolved {
        /// Label of the task.
        task: String,
        /// Number of checks, the successful one included.
        checks: u32,
        /// Number of hints that were opened.
        hints: usize,
        /// Whether the solution was opened before.
        solution: bool,
    },
    /// A quiz or refresher was completed.
    SessionFinished {
        /// Identifier of the session.
        session: Uuid,
        /// Quiz or refresher.
        mode: Mode,
        /// Points reached.
        score: f64,
        /// Number of questions.
        total: usize,
    },
}

/// The record on disk.
#[derive(Debug, Clone)]
pub struct Record {
    path: PathBuf,
}

/// Events that could be read, and the number of damaged lines.
#[derive(Debug, Clone, Default, PartialEq)]
pub struct Loaded {
    /// All readable events in the order of time.
    pub events: Vec<Event>,
    /// Number of lines that could not be read.
    pub damaged: usize,
}

impl Record {
    /// Uses the file at `path`. It is created with the first event.
    pub fn new(path: PathBuf) -> Self {
        Self { path }
    }

    /// Adds events to the end of the record.
    pub fn append(&self, events: &[Event]) -> io::Result<()> {
        let mut lines = String::new();
        if self.ends_within_a_line()? {
            lines.push('\n');
        }
        for event in events {
            lines.push_str(&serde_json::to_string(event)?);
            lines.push('\n');
        }
        files::append(&self.path, lines.as_bytes())
    }

    /// Reads the record in the order of time. Damaged lines are skipped and counted.
    pub fn load(&self) -> io::Result<Loaded> {
        let content = match files::read(&self.path) {
            Ok(content) => content,
            Err(error) if error.kind() == io::ErrorKind::NotFound => return Ok(Loaded::default()),
            Err(error) => return Err(error),
        };
        let mut loaded = Loaded::default();
        for line in content
            .split(|&byte| byte == b'\n')
            .filter(|line| !line.trim_ascii().is_empty())
        {
            match serde_json::from_slice(line) {
                Ok(event) => loaded.events.push(event),
                Err(_) => loaded.damaged += 1,
            }
        }
        // Events from another device stand at the end of the file
        loaded.events.sort_by_key(|event| event.at);
        Ok(loaded)
    }

    /// Whether an interruption left the last line without its end.
    fn ends_within_a_line(&self) -> io::Result<bool> {
        match files::read(&self.path) {
            Ok(content) => Ok(content.last().is_some_and(|&byte| byte != b'\n')),
            Err(error) if error.kind() == io::ErrorKind::NotFound => Ok(false),
            Err(error) => Err(error),
        }
    }
}

/// An earlier answer.
#[derive(Debug, Clone, PartialEq)]
pub struct AnswerRecord {
    /// Time of the answer.
    pub at: Timestamp,
    /// Whether the answer was correct.
    pub correct: bool,
    /// Confidence before the result was shown.
    pub confidence: Confidence,
}

/// A completed session.
#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct SessionRecord {
    /// Time of completion.
    pub at: Timestamp,
    /// Quiz or refresher.
    pub mode: Mode,
    /// Points reached.
    pub score: f64,
    /// Number of questions.
    pub total: usize,
}

/// Share of the points that passes the quiz.
const PASS: f64 = 0.75;

/// What is needed to complete a package. Then its section of the cheat sheet opens.
#[derive(Debug, Clone, Copy, Default, PartialEq, Serialize)]
pub struct Completion {
    /// Best result of the quiz as a share of all points. Refreshers do not count.
    pub best_quiz: Option<f64>,
    /// Whether the quiz is passed.
    pub quiz: bool,
    /// Whether the practice is done.
    pub practice: bool,
    /// Whether both conditions are met.
    pub complete: bool,
}

/// Everything the record says about one package.
#[derive(Debug, Clone, Default, PartialEq)]
pub struct History {
    /// Parts that are done.
    pub parts: BTreeMap<Part, Timestamp>,
    /// Parts that the learner wants to work through, or `None` before the choice.
    pub plan: Option<BTreeSet<Part>>,
    /// Completed sessions in order.
    pub sessions: Vec<SessionRecord>,
    /// Time of the last event.
    pub last_activity: Option<Timestamp>,
    answers: BTreeMap<String, AnswerRecord>,
}

impl History {
    /// Collects the events of one package.
    pub fn of(events: &[Event], package: &str) -> Self {
        let mut history = Self::default();
        for event in events.iter().filter(|event| event.package == package) {
            history.last_activity = Some(event.at);
            match &event.kind {
                EventKind::PartMarked { part, done: true } => {
                    history.parts.insert(*part, event.at);
                }
                EventKind::PartMarked { part, done: false } => {
                    history.parts.remove(part);
                }
                EventKind::PlanChosen { parts } => history.plan = Some(parts.clone()),
                EventKind::Answered {
                    question,
                    correct,
                    confidence,
                    ..
                } => {
                    history.answers.insert(
                        question.clone(),
                        AnswerRecord {
                            at: event.at,
                            correct: *correct,
                            confidence: *confidence,
                        },
                    );
                }
                EventKind::SessionFinished {
                    mode, score, total, ..
                } => {
                    history.sessions.push(SessionRecord {
                        at: event.at,
                        mode: *mode,
                        score: *score,
                        total: *total,
                    });
                    if *mode == Mode::Quiz {
                        history.parts.insert(Part::Quiz, event.at);
                    }
                }
                EventKind::PartOpened { .. }
                | EventKind::SessionStarted { .. }
                | EventKind::Recalled { .. }
                | EventKind::TaskSolved { .. } => {}
            }
        }
        history
    }

    /// How far the learner is from completing the package.
    pub fn completion(&self) -> Completion {
        let best_quiz = self
            .sessions
            .iter()
            .filter(|session| session.mode == Mode::Quiz && session.total > 0)
            .map(|session| session.score / count(session.total))
            .max_by(f64::total_cmp);
        let quiz = best_quiz.is_some_and(|share| share >= PASS - 1e-9);
        let practice = self.parts.contains_key(&Part::Practice);
        Completion {
            best_quiz,
            quiz,
            practice,
            complete: quiz && practice,
        }
    }

    /// Whether the learner has answered any question before.
    pub fn has_answers(&self) -> bool {
        !self.answers.is_empty()
    }

    /// Latest answer to a question.
    pub fn last_answer(&self, question: &str) -> Option<&AnswerRecord> {
        self.answers.get(question)
    }
}

fn count(number: usize) -> f64 {
    u32::try_from(number).map_or(f64::INFINITY, f64::from)
}

/// Creates the event for an answered question.
pub fn answered(session: &Session, question: &str, outcome: &Outcome, hints: usize) -> Event {
    Event {
        at: outcome.at,
        package: session.package.clone(),
        version: session.version.clone(),
        kind: EventKind::Answered {
            session: session.id,
            mode: session.mode,
            question: question.to_owned(),
            answer: outcome.answer.clone(),
            confidence: outcome.confidence,
            correct: outcome.correct,
            score: outcome.score,
            hints,
        },
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::fs::{self, OpenOptions};
    use std::io::Write;

    fn event(seconds: i64, kind: EventKind) -> Event {
        Event {
            at: Timestamp::from_second(seconds).expect("valid time"),
            package: "test".into(),
            version: "1.0.0".into(),
            kind,
        }
    }

    fn answer(question: &str, correct: bool, confidence: Confidence) -> EventKind {
        EventKind::Answered {
            session: Uuid::nil(),
            mode: Mode::Quiz,
            question: question.into(),
            answer: Answer::Text("a \"quoted\"\nanswer".into()),
            confidence,
            correct,
            score: if correct { 1.0 } else { 0.0 },
            hints: 1,
        }
    }

    #[test]
    fn events_survive_a_round_trip() {
        let folder = tempfile::tempdir().expect("temporary folder");
        let record = Record::new(folder.path().join("sub/progress.jsonl"));
        assert_eq!(record.load().expect("readable"), Loaded::default());
        let events = [
            event(
                1,
                EventKind::PartMarked {
                    part: Part::Explainer,
                    done: true,
                },
            ),
            event(2, answer("Q1", true, Confidence::Certain)),
            event(
                3,
                EventKind::Recalled {
                    text: "Two lines\nof text".into(),
                },
            ),
        ];
        record.append(&events[..1]).expect("writable");
        record.append(&events[1..]).expect("writable");
        assert_eq!(
            record.load().expect("readable"),
            Loaded {
                events: events.to_vec(),
                damaged: 0
            }
        );
        let text = fs::read_to_string(folder.path().join("sub/progress.jsonl")).expect("readable");
        assert_eq!(text.lines().count(), 3);
        assert!(text.starts_with(r#"{"at":"1970-01-01T00:00:01Z","package":"test","version":"1.0.0","event":"part_marked""#), "{text}");
    }

    #[test]
    fn damaged_lines_are_skipped_and_the_next_event_starts_on_a_new_line() {
        let folder = tempfile::tempdir().expect("temporary folder");
        let path = folder.path().join("progress.jsonl");
        let record = Record::new(path.clone());
        let first = event(
            1,
            EventKind::PartMarked {
                part: Part::Toy,
                done: true,
            },
        );
        record
            .append(std::slice::from_ref(&first))
            .expect("writable");
        // An interruption in the middle of a line, as after a power cut.
        let mut file = OpenOptions::new()
            .append(true)
            .open(&path)
            .expect("writable");
        file.write_all(b"{\"at\":\"1970-01-01T00:0")
            .expect("writable");
        drop(file);
        let second = event(
            2,
            EventKind::PartMarked {
                part: Part::Case,
                done: true,
            },
        );
        record
            .append(std::slice::from_ref(&second))
            .expect("writable");
        assert_eq!(
            record.load().expect("readable"),
            Loaded {
                events: vec![first, second],
                damaged: 1
            }
        );
    }

    #[test]
    fn history_keeps_the_latest_state() {
        let events = [
            event(
                1,
                EventKind::PartMarked {
                    part: Part::Explainer,
                    done: true,
                },
            ),
            event(
                2,
                EventKind::PartMarked {
                    part: Part::Toy,
                    done: true,
                },
            ),
            event(
                3,
                EventKind::PartMarked {
                    part: Part::Toy,
                    done: false,
                },
            ),
            event(4, answer("Q1", false, Confidence::Certain)),
            event(5, answer("Q1", true, Confidence::Unsure)),
            event(
                6,
                EventKind::SessionFinished {
                    session: Uuid::nil(),
                    mode: Mode::Quiz,
                    score: 7.5,
                    total: 10,
                },
            ),
        ];
        let history = History::of(&events, "test");
        assert_eq!(
            history.parts.keys().copied().collect::<Vec<_>>(),
            [Part::Explainer, Part::Quiz]
        );
        let last = history.last_answer("Q1").expect("answered");
        assert!(last.correct && last.confidence == Confidence::Unsure);
        assert_eq!(history.sessions.len(), 1);
        assert_eq!(history.last_activity, Timestamp::from_second(6).ok());
        assert_eq!(History::of(&events, "other"), History::default());
    }

    #[test]
    fn the_latest_choice_of_parts_counts() {
        let chosen = |parts: &[Part]| EventKind::PlanChosen {
            parts: parts.iter().copied().collect(),
        };
        assert_eq!(History::of(&[], "test").plan, None);
        let events = [
            event(1, chosen(&Part::ORDER)),
            event(2, chosen(&[Part::Practice, Part::Quiz])),
        ];
        let plan = History::of(&events, "test").plan.expect("chosen");
        // The parts keep the order of learning, whatever the order of the choice
        assert_eq!(
            plan.into_iter().collect::<Vec<_>>(),
            [Part::Quiz, Part::Practice]
        );
        let line = serde_json::to_string(&events[1]).expect("JSON");
        assert!(
            line.contains(r#""event":"plan_chosen","parts":["quiz","practice"]"#),
            "{line}"
        );
    }

    #[test]
    fn a_package_is_complete_with_quiz_and_practice() {
        let finished = |mode, score| EventKind::SessionFinished {
            session: Uuid::nil(),
            mode,
            score,
            total: 12,
        };
        let practice = |done| EventKind::PartMarked {
            part: Part::Practice,
            done,
        };
        let after = |kinds: Vec<EventKind>| {
            let events: Vec<Event> = kinds.into_iter().map(|kind| event(1, kind)).collect();
            History::of(&events, "test").completion()
        };
        assert_eq!(after(vec![]), Completion::default());

        // A refresher does not replace the quiz, and the practice alone is not enough
        let refreshed = after(vec![finished(Mode::Refresh, 12.0), practice(true)]);
        assert_eq!(refreshed.best_quiz, None);
        assert!(refreshed.practice && !refreshed.complete);

        let missed = after(vec![finished(Mode::Quiz, 8.95), practice(true)]);
        assert!(!missed.quiz && !missed.complete);

        // The best quiz counts, and exactly three quarters of the points are enough
        let passed = after(vec![
            finished(Mode::Quiz, 9.0),
            finished(Mode::Quiz, 4.0),
            practice(true),
        ]);
        assert_eq!(passed.best_quiz, Some(0.75));
        assert!(passed.complete);

        let opened_again = after(vec![
            finished(Mode::Quiz, 9.0),
            practice(true),
            practice(false),
        ]);
        assert!(opened_again.quiz && !opened_again.complete);
    }
}
