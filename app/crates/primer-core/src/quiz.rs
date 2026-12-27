//! Quizzes and refreshers: selection of questions, marking and summary.
//!
//! The answer key stays in this module until a question has been answered. [`QuestionView`]
//! therefore has no field for it.

use crate::markdown::{render_fragment, render_prompt};
use crate::package::{Package, Part, Question, QuestionKind, QuestionSet, checksum};
use crate::progress::History;
use jiff::Timestamp;
use serde::{Deserialize, Serialize};
use std::cmp::Reverse;
use thiserror::Error;
use uuid::Uuid;

/// Number of questions in a refresher.
pub const REFRESHER_QUESTIONS: usize = 5;

/// Largest number of refresher questions that repeat earlier weak points.
const REFRESHER_REPEATS: usize = 3;

/// Share of the rubric points from which a text answer counts as correct.
const TEXT_CORRECT_FROM: f64 = 0.75;

/// Kind of session.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Mode {
    /// The quiz at the end of a package.
    Quiz,
    /// A short refresher later on.
    Refresh,
}

/// How sure the learner is before seeing the result.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Confidence {
    /// The answer is a guess.
    Guessing,
    /// The learner has doubts.
    Unsure,
    /// The learner is fairly sure.
    FairlySure,
    /// The learner has no doubt.
    Certain,
}

impl Confidence {
    /// Whether the learner expects to be right.
    pub fn is_sure(self) -> bool {
        self >= Self::FairlySure
    }
}

/// Answer of the learner.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(tag = "type", content = "value", rename_all = "snake_case")]
pub enum Answer {
    /// Identifier of the chosen option.
    Choice(String),
    /// Number as typed.
    Number(String),
    /// Text in the learner's own words.
    Text(String),
}

/// Judgement of one rubric criterion.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Verdict {
    /// The criterion is met.
    Met,
    /// The criterion is partly met.
    Partly,
    /// The criterion is not met.
    Missing,
}

impl Verdict {
    fn share(self) -> f64 {
        match self {
            Self::Met => 1.0,
            Self::Partly => 0.5,
            Self::Missing => 0.0,
        }
    }
}

/// Judgement of a criterion with its reason.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct CriterionResult {
    /// Identifier of the criterion.
    pub id: String,
    /// Judgement.
    pub verdict: Verdict,
    /// Short reason.
    #[serde(default)]
    pub reason: String,
    /// Part of the learner's answer that the judgement refers to.
    #[serde(default)]
    pub evidence: String,
}

/// Who marked a text answer.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Marker {
    /// The tutor.
    Tutor,
    /// The learner, with the help of the model answer.
    Learner,
}

/// Result of marking a text answer.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Marking {
    /// Who marked the answer.
    pub by: Marker,
    /// Judgement of every criterion, in the order of the rubric.
    pub criteria: Vec<CriterionResult>,
    /// One suggestion for improvement.
    #[serde(default)]
    pub advice: String,
}

/// Result of a question.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Outcome {
    /// Answer of the learner.
    pub answer: Answer,
    /// Confidence before the result was shown.
    pub confidence: Confidence,
    /// Share of the point, from 0 to 1.
    pub score: f64,
    /// Whether the answer counts as correct.
    pub correct: bool,
    /// Position of the typical error that matches the answer.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub slip: Option<usize>,
    /// Marking of a text answer.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub marking: Option<Marking>,
    /// Time of the answer.
    pub at: Timestamp,
}

/// Input that has not been submitted, or a text answer that waits for its marking.
#[derive(Debug, Clone, Default, PartialEq, Eq, Serialize, Deserialize)]
#[serde(default)]
pub struct Draft {
    /// Identifier of the chosen option, or number or text as typed.
    pub text: String,
    /// Confidence, once the learner has chosen one.
    pub confidence: Option<Confidence>,
    /// Whether the learner has opened the rubric. From then on the text is fixed.
    pub revealed: bool,
}

/// Free recall at the start of a refresher.
#[derive(Debug, Clone, Default, PartialEq, Eq, Serialize, Deserialize)]
#[serde(default)]
pub struct Recall {
    /// What the learner remembers.
    pub text: String,
    /// Whether the learner has compared it with the goals. From then on the text is fixed.
    pub compared: bool,
}

/// Question within a session.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Item {
    /// Identifier of the question.
    pub question: String,
    /// Checksum of everything that decides about the answer. It shows whether a new version of the
    /// package has changed the question.
    #[serde(default)]
    pub form: String,
    /// Options in the order in which they are shown.
    pub options: Vec<String>,
    /// Number of hints the learner has opened.
    pub hints: usize,
    /// Input that has not been submitted or marked yet.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub draft: Option<Draft>,
    /// Result, once the question has been answered.
    pub outcome: Option<Outcome>,
}

/// A running or finished session.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Session {
    /// Identifier of the session.
    pub id: Uuid,
    /// Identifier of the package.
    pub package: String,
    /// Version of the package.
    pub version: String,
    /// Quiz or refresher.
    pub mode: Mode,
    /// Start of the session.
    pub started: Timestamp,
    /// Free recall of a refresher.
    #[serde(default)]
    pub recall: Recall,
    /// Questions in order.
    pub items: Vec<Item>,
}

impl Session {
    /// Whether this session should take the place of another one of the same package and kind. Of two
    /// states of the same session, the one with more answers counts. Of two sessions, the one with the
    /// latest work counts. A session that was only opened never takes the place of another one.
    pub fn is_ahead_of(&self, other: &Self) -> bool {
        if self.id == other.id {
            self.answers().count() > other.answers().count()
        } else {
            self.last_work() > other.last_work()
        }
    }

    fn answers(&self) -> impl Iterator<Item = &Outcome> {
        self.items.iter().filter_map(|item| item.outcome.as_ref())
    }

    /// Time of the last answer. Input that was not sent has no time of its own, so it counts from the
    /// start of the session.
    fn last_work(&self) -> Option<Timestamp> {
        let drafts = self.items.iter().filter_map(|item| item.draft.as_ref());
        let mut texts = drafts.map(|draft| &draft.text).chain([&self.recall.text]);
        let typed = texts.any(|text| !text.trim().is_empty());
        let answered = self.answers().map(|outcome| outcome.at).max();
        answered.or(typed.then_some(self.started))
    }
}

/// Reason why an answer cannot be marked.
#[derive(Debug, Clone, PartialEq, Eq, Error)]
pub enum AnswerError {
    /// The question is not part of the session.
    #[error("This question is not part of the session.")]
    UnknownQuestion,
    /// The question was answered before.
    #[error("This question has already been answered.")]
    AlreadyAnswered,
    /// The answer does not fit the type of question.
    #[error("The answer does not fit the type of question.")]
    WrongType,
    /// The option does not exist.
    #[error("This option does not exist.")]
    UnknownOption,
    /// The input is not a number.
    #[error("Please enter a number, for example 0.25 or 0,25.")]
    NotANumber,
    /// The input can be a whole number with a separator for thousands or a decimal number.
    #[error("Your input can mean {0} or {1}. Please enter one of them.")]
    Ambiguous(String, String),
    /// Text or confidence is missing.
    #[error("Please write an answer and say how sure you are.")]
    Empty,
    /// The marking does not match the rubric.
    #[error("The marking does not match the rubric.")]
    WrongMarking,
    /// The rubric has been opened.
    #[error("The rubric is open, so the answer can no longer be changed.")]
    Revealed,
}

impl Session {
    /// Starts a session with the given questions.
    pub fn start(
        package: &Package,
        mode: Mode,
        questions: &[String],
        rng: &mut fastrand::Rng,
    ) -> Self {
        let items = questions
            .iter()
            .filter_map(|id| package.question(id))
            .map(|question| {
                let mut options: Vec<String> = question
                    .options
                    .iter()
                    .flatten()
                    .map(|option| option.id.clone())
                    .collect();
                rng.shuffle(&mut options);
                Item {
                    question: question.id.clone(),
                    form: form(question),
                    options,
                    hints: 0,
                    draft: None,
                    outcome: None,
                }
            })
            .collect();
        Self {
            id: Uuid::new_v4(),
            package: package.manifest.id.clone(),
            version: package.manifest.version.clone(),
            mode,
            started: Timestamp::now(),
            recall: Recall::default(),
            items,
        }
    }

    /// Whether every question has been answered.
    pub fn is_finished(&self) -> bool {
        self.items.iter().all(|item| item.outcome.is_some())
    }

    /// Whether the session still fits the package. A new version that leaves the questions as they
    /// are does not interrupt it.
    pub fn fits(&self, package: &Package) -> bool {
        self.package == package.manifest.id
            && !self.items.is_empty()
            && self.items.iter().all(|item| {
                package
                    .question(&item.question)
                    .is_some_and(|question| form(question) == item.form)
            })
    }

    /// Opens the next hint of an unanswered question and returns the number of open hints.
    pub fn open_hint(&mut self, package: &Package, question: &str) -> Result<usize, AnswerError> {
        let available = package
            .question(question)
            .ok_or(AnswerError::UnknownQuestion)?
            .hints
            .len();
        let item = self.open_item(question)?;
        item.hints = (item.hints + 1).min(available);
        Ok(item.hints)
    }

    /// Marks the answer to a choice or number question and stores the result.
    pub fn answer(
        &mut self,
        package: &Package,
        question: &str,
        answer: Answer,
        confidence: Confidence,
    ) -> Result<&Outcome, AnswerError> {
        let definition = package
            .question(question)
            .ok_or(AnswerError::UnknownQuestion)?;
        let item = self.open_item(question)?;
        let outcome = mark(definition, answer, confidence)?;
        item.draft = None;
        Ok(item.outcome.insert(outcome))
    }

    /// Keeps what the learner has entered so far.
    pub fn keep_draft(
        &mut self,
        question: &str,
        text: String,
        confidence: Option<Confidence>,
    ) -> Result<(), AnswerError> {
        let item = self.open_item(question)?;
        if item.draft.as_ref().is_some_and(|draft| draft.revealed) {
            return Err(AnswerError::Revealed);
        }
        item.draft = Some(Draft {
            text,
            confidence,
            revealed: false,
        });
        Ok(())
    }

    /// Keeps what the learner remembers. After the comparison with the goals, the text is fixed.
    pub fn keep_recall(&mut self, text: String, compared: bool) {
        if !self.recall.compared {
            self.recall = Recall { text, compared };
        }
    }

    /// Stores a text answer until it is marked. With `reveal`, the learner is going to mark it
    /// and may see the rubric; the text is fixed from then on.
    pub fn submit_text(
        &mut self,
        package: &Package,
        question: &str,
        text: &str,
        confidence: Confidence,
        reveal: bool,
    ) -> Result<(), AnswerError> {
        let definition = package
            .question(question)
            .ok_or(AnswerError::UnknownQuestion)?;
        if definition.kind != QuestionKind::Text {
            return Err(AnswerError::WrongType);
        }
        let item = self.open_item(question)?;
        let text = text.trim();
        if text.is_empty() {
            return Err(AnswerError::Empty);
        }
        if item.draft.as_ref().is_some_and(|draft| draft.revealed) {
            return Err(AnswerError::Revealed);
        }
        item.draft = Some(Draft {
            text: text.to_owned(),
            confidence: Some(confidence),
            revealed: reveal,
        });
        Ok(())
    }

    /// Completes a stored text answer with its marking.
    pub fn mark_draft(
        &mut self,
        package: &Package,
        question: &str,
        marking: Marking,
    ) -> Result<&Outcome, AnswerError> {
        let definition = package
            .question(question)
            .ok_or(AnswerError::UnknownQuestion)?;
        let item = self.open_item(question)?;
        let draft = item.draft.as_ref().ok_or(AnswerError::Empty)?;
        let confidence = draft.confidence.ok_or(AnswerError::Empty)?;
        let score = rubric_score(definition, &marking)?;
        let outcome = Outcome {
            answer: Answer::Text(draft.text.clone()),
            confidence,
            score,
            correct: score >= TEXT_CORRECT_FROM,
            slip: None,
            marking: Some(marking),
            at: Timestamp::now(),
        };
        item.draft = None;
        Ok(item.outcome.insert(outcome))
    }

    fn open_item(&mut self, question: &str) -> Result<&mut Item, AnswerError> {
        let item = self
            .items
            .iter_mut()
            .find(|item| item.question == question)
            .ok_or(AnswerError::UnknownQuestion)?;
        if item.outcome.is_some() {
            Err(AnswerError::AlreadyAnswered)
        } else {
            Ok(item)
        }
    }
}

/// Checksum of everything that decides about the answer to a question. Explanations, feedback and
/// hints may change without ending a session.
fn form(question: &Question) -> String {
    let options: Vec<_> = question
        .options
        .iter()
        .flatten()
        .map(|option| (&option.id, &option.text, option.correct))
        .collect();
    let decisive = (
        &question.prompt,
        options,
        (question.answer, question.tolerance, &question.unit),
        &question.rubric,
    );
    checksum(&serde_json::to_vec(&decisive).unwrap_or_default())
}

/// Questions of the first quiz, in the order chosen by the author.
pub fn quiz_questions(package: &Package) -> Vec<String> {
    package
        .questions
        .iter()
        .filter(|question| question.set == QuestionSet::Core)
        .map(|question| question.id.clone())
        .collect()
}

/// Chooses the questions of a refresher.
///
/// 1. Up to three questions from earlier results: wrong with high confidence, wrong, and right
///    with low confidence, in this order.
/// 2. Reserve questions that were never answered, first for goals that are not covered yet.
/// 3. Questions that were answered longest ago, then questions that were never answered.
pub fn refresher_questions(
    package: &Package,
    history: &History,
    rng: &mut fastrand::Rng,
) -> Vec<String> {
    let mut chosen: Vec<&Question> = Vec::new();

    let mut weak: Vec<(u8, Timestamp, &Question)> = package
        .questions
        .iter()
        .filter_map(|question| {
            let last = history.last_answer(&question.id)?;
            let rank = match (last.correct, last.confidence.is_sure()) {
                (false, true) => 0,
                (false, false) => 1,
                (true, false) => 2,
                (true, true) => return None,
            };
            Some((rank, last.at, question))
        })
        .collect();
    weak.sort_by_key(|&(rank, at, _)| (rank, at));
    chosen.extend(
        weak.into_iter()
            .take(REFRESHER_REPEATS)
            .map(|(_, _, question)| question),
    );

    let mut reserve: Vec<&Question> = package
        .questions
        .iter()
        .filter(|question| {
            question.set == QuestionSet::Refresh && history.last_answer(&question.id).is_none()
        })
        .collect();
    while chosen.len() < REFRESHER_QUESTIONS && !reserve.is_empty() {
        let next = reserve
            .iter()
            .position(|question| chosen.iter().all(|other| other.goal != question.goal))
            .unwrap_or(0);
        chosen.push(reserve.remove(next));
    }

    let mut rest: Vec<&Question> = package
        .questions
        .iter()
        .filter(|question| chosen.iter().all(|other| other.id != question.id))
        .collect();
    rest.sort_by_key(|question| {
        let last = history.last_answer(&question.id).map(|record| record.at);
        (last.is_none(), last)
    });
    chosen.extend(
        rest.into_iter()
            .take(REFRESHER_QUESTIONS.saturating_sub(chosen.len())),
    );

    let mut ids: Vec<String> = chosen
        .into_iter()
        .map(|question| question.id.clone())
        .collect();
    rng.shuffle(&mut ids);
    ids
}

// ---------------------------------------------------------------------------------------------
// Marking
// ---------------------------------------------------------------------------------------------

/// Marks the answer to a choice or number question.
fn mark(
    question: &Question,
    answer: Answer,
    confidence: Confidence,
) -> Result<Outcome, AnswerError> {
    let mut slip = None;
    let correct = match (&answer, question.kind) {
        (Answer::Choice(chosen), QuestionKind::Choice) => {
            let mut options = question.options.iter().flatten();
            let option = options.find(|option| option.id == *chosen);
            option.ok_or(AnswerError::UnknownOption)?.correct
        }
        (Answer::Number(input), QuestionKind::Number) => {
            let value = parse_number(input, question.unit.as_deref(), question.decimals)?;
            let expected = question.answer.ok_or(AnswerError::WrongType)?;
            let tolerance = question.tolerance.ok_or(AnswerError::WrongType)?;
            let correct = within(value, expected, tolerance);
            if !correct {
                let mut slips = question.slips.iter().flatten();
                slip = slips.position(|slip| within(value, slip.value, tolerance));
            }
            correct
        }
        _ => return Err(AnswerError::WrongType),
    };
    Ok(Outcome {
        answer,
        confidence,
        score: if correct { 1.0 } else { 0.0 },
        correct,
        slip,
        marking: None,
        at: Timestamp::now(),
    })
}

/// Compares numbers with a tolerance. A tiny margin absorbs binary rounding, so that 0.15 counts
/// as 0.05 away from 0.10.
fn within(value: f64, expected: f64, tolerance: f64) -> bool {
    (value - expected).abs() <= tolerance * (1.0 + 1e-9)
}

fn rubric_score(question: &Question, marking: &Marking) -> Result<f64, AnswerError> {
    let rubric = question.rubric.as_deref().ok_or(AnswerError::WrongType)?;
    let same = rubric.len() == marking.criteria.len()
        && rubric
            .iter()
            .zip(&marking.criteria)
            .all(|(criterion, result)| criterion.id == result.id);
    if !same {
        return Err(AnswerError::WrongMarking);
    }
    let total: f64 = rubric
        .iter()
        .map(|criterion| f64::from(criterion.points))
        .sum();
    let reached: f64 = rubric
        .iter()
        .zip(&marking.criteria)
        .map(|(criterion, result)| f64::from(criterion.points) * result.verdict.share())
        .sum();
    Ok(if total > 0.0 { reached / total } else { 0.0 })
}

/// Reads a number as people type it: decimal comma or point, Unicode minus, spaces, a percent
/// sign, the unit, a simple fraction such as `2/3`, or a full stop at the end.
///
/// If the question has no unit, `17 %` is read as `0.17`. `5,000` can be five thousand or five, so
/// the learner is asked, unless the question wants three decimals.
pub fn parse_number(
    input: &str,
    unit: Option<&str>,
    decimals: Option<u8>,
) -> Result<f64, AnswerError> {
    let compact = |text: &str| -> String {
        text.chars()
            .filter(|character| !character.is_whitespace())
            .map(|character| match character {
                '\u{2212}' | '\u{2013}' => '-',
                other => other,
            })
            .collect()
    };
    let unit = compact(unit.unwrap_or("")).to_lowercase();
    let mut text = compact(input).to_lowercase();
    if let Some(rest) = text.strip_suffix('.') {
        text.truncate(rest.len());
    }
    let mut percent = false;
    if let Some(rest) = text.strip_suffix('%') {
        text.truncate(rest.len());
        percent = unit.is_empty();
    } else if let Some(rest) = text.strip_suffix(&unit) {
        text.truncate(rest.len());
    }
    if let Some((whole, fraction)) = text.split('/').find_map(two_readings)
        && decimals != Some(3)
    {
        let places = usize::from(decimals.unwrap_or(2));
        return Err(AnswerError::Ambiguous(
            whole.to_string(),
            format!("{fraction:.places$}"),
        ));
    }
    let value = match text.split_once('/') {
        Some((above, below)) => plain_number(above)
            .zip(plain_number(below).filter(|below| *below != 0.0))
            .map(|(above, below)| above / below),
        None => plain_number(&text),
    };
    value
        .map(|value| if percent { value / 100.0 } else { value })
        .ok_or(AnswerError::NotANumber)
}

/// Recognises inputs such as `5,000` or `1.234` and returns both readings.
fn two_readings(text: &str) -> Option<(f64, f64)> {
    let digits = |text: &str| text.bytes().all(|byte| byte.is_ascii_digit());
    let (before, after) = text.split_once([',', '.'])?;
    let whole = before.trim_start_matches(['+', '-']);
    let grouped = (1..=3).contains(&whole.len())
        && !whole.starts_with('0')
        && after.len() == 3
        && digits(whole)
        && digits(after);
    grouped
        .then(|| plain_number(&format!("{before}{after}")).zip(plain_number(text)))
        .flatten()
}

fn plain_number(text: &str) -> Option<f64> {
    if text.is_empty()
        || !text
            .chars()
            .all(|character| character.is_ascii_digit() || "+-.,eE".contains(character))
    {
        return None;
    }
    let commas = text.matches(',').count();
    let points = text.matches('.').count();
    let cleaned = match (text.rfind(','), text.rfind('.')) {
        // Both signs: the last one separates the decimals.
        (Some(comma), Some(point)) if comma > point => text.replace('.', "").replace(',', "."),
        (Some(_), None) if commas == 1 => text.replace(',', "."),
        (Some(_), _) => text.replace(',', ""),
        (None, Some(_)) if points > 1 => text.replace('.', ""),
        _ => text.to_owned(),
    };
    cleaned
        .parse::<f64>()
        .ok()
        .filter(|value| value.is_finite())
}

// ---------------------------------------------------------------------------------------------
// Views for the window
// ---------------------------------------------------------------------------------------------

/// A question as the learner sees it. It never contains the answer key of an open question.
#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct QuestionView {
    /// Identifier of the question.
    pub id: String,
    /// Type of question.
    pub kind: QuestionKind,
    /// Text of the learning goal.
    pub goal: String,
    /// Question as HTML.
    pub prompt: String,
    /// Options in the order of the session.
    pub options: Vec<OptionView>,
    /// Unit of a number.
    pub unit: Option<String>,
    /// Requested decimals of a number.
    pub decimals: Option<u8>,
    /// Hints that were opened, as HTML.
    pub hints: Vec<String>,
    /// Number of hints that exist.
    pub hints_available: usize,
    /// Text answer that waits for its marking.
    pub draft: Option<Draft>,
    /// Rubric and model answer, once the learner has decided to mark the text.
    pub self_marking: Option<SelfMarking>,
    /// Result, once the question has been answered.
    pub feedback: Option<Feedback>,
}

/// What learners need to mark their own text.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct SelfMarking {
    /// Criteria as HTML, with their points.
    pub rubric: Vec<RubricView>,
    /// Example of a complete answer, as HTML.
    pub model_answer: String,
}

/// Option of a choice question.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct OptionView {
    /// Identifier of the option.
    pub id: String,
    /// Option as HTML.
    pub text: String,
}

/// Everything the learner sees after answering.
#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct Feedback {
    /// Answer, confidence and score.
    pub outcome: Outcome,
    /// Explanation as HTML.
    pub explanation: String,
    /// Explanation of every option.
    pub options: Vec<OptionFeedback>,
    /// Correct number with its unit.
    pub expected: Option<String>,
    /// Explanation of a typical error, as HTML.
    pub slip: Option<String>,
    /// Criteria of a text question as HTML, with their points.
    pub rubric: Vec<RubricView>,
    /// Example of a complete text answer, as HTML.
    pub model_answer: Option<String>,
    /// Section to read again.
    pub review: Review,
    /// Statements that support the answer key.
    pub claims: Vec<String>,
}

/// Option with its explanation.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct OptionFeedback {
    /// Identifier of the option.
    pub id: String,
    /// Whether the option is correct.
    pub correct: bool,
    /// Explanation as HTML.
    pub text: String,
}

/// Criterion of a text question.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct RubricView {
    /// Identifier of the criterion.
    pub id: String,
    /// Criterion as HTML.
    pub text: String,
    /// Weight.
    pub points: u8,
}

/// Link to a section.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Review {
    /// Part of the package.
    pub part: Part,
    /// Identifier of the section.
    pub section: String,
    /// Title of the section.
    pub title: String,
}

/// Creates the view of a question. `figure_address` turns the path of a picture into an address that
/// the window can load.
pub fn view(
    package: &Package,
    item: &Item,
    figure_address: &dyn Fn(&str) -> String,
) -> Option<QuestionView> {
    let question = package.question(&item.question)?;
    let html = |text: &str| render_fragment(text).html;
    let options = item
        .options
        .iter()
        .filter_map(|id| {
            question
                .options
                .iter()
                .flatten()
                .find(|option| option.id == *id)
        })
        .map(|option| OptionView {
            id: option.id.clone(),
            text: html(&option.text),
        })
        .collect();
    Some(QuestionView {
        id: question.id.clone(),
        kind: question.kind,
        goal: package
            .manifest
            .goals
            .iter()
            .find(|goal| goal.id == question.goal)
            .map(|goal| goal.text.clone())
            .unwrap_or_default(),
        prompt: render_prompt(&question.prompt, figure_address).html,
        options,
        unit: question.unit.clone(),
        decimals: question.decimals,
        hints: question
            .hints
            .iter()
            .take(item.hints)
            .map(|hint| html(hint))
            .collect(),
        hints_available: question.hints.len(),
        draft: item.draft.clone(),
        self_marking: item
            .draft
            .as_ref()
            .filter(|draft| draft.revealed)
            .map(|_| SelfMarking {
                rubric: rubric_view(question),
                model_answer: html(question.model_answer.as_deref().unwrap_or_default()),
            }),
        feedback: item
            .outcome
            .as_ref()
            .map(|outcome| feedback(package, question, outcome)),
    })
}

fn feedback(package: &Package, question: &Question, outcome: &Outcome) -> Feedback {
    let html = |text: &str| render_fragment(text).html;
    Feedback {
        outcome: outcome.clone(),
        explanation: html(&question.explanation),
        options: question
            .options
            .iter()
            .flatten()
            .map(|option| OptionFeedback {
                id: option.id.clone(),
                correct: option.correct,
                text: html(&option.feedback),
            })
            .collect(),
        expected: question
            .answer
            .map(|answer| format_number(answer, question)),
        slip: outcome
            .slip
            .and_then(|index| question.slips.as_ref()?.get(index))
            .map(|slip| html(&slip.feedback)),
        rubric: rubric_view(question),
        model_answer: question.model_answer.as_deref().map(html),
        review: review(package, question),
        claims: question.claims.clone(),
    }
}

fn rubric_view(question: &Question) -> Vec<RubricView> {
    question
        .rubric
        .iter()
        .flatten()
        .map(|criterion| RubricView {
            id: criterion.id.clone(),
            text: render_fragment(&criterion.criterion).html,
            points: criterion.points,
        })
        .collect()
}

fn format_number(value: f64, question: &Question) -> String {
    let decimals = usize::from(question.decimals.unwrap_or(2));
    let number = format!("{value:.decimals$}").replace('-', "\u{2212}");
    match question.unit.as_deref() {
        Some("%") => format!("{number}%"),
        Some(unit) => format!("{number} {unit}"),
        None => number,
    }
}

fn review(package: &Package, question: &Question) -> Review {
    let (part, section) = Package::split_review(&question.review).unwrap_or((Part::Explainer, ""));
    let same = |path: &str| path.to_owned();
    let document = if part == Part::Case {
        package.render_case(&same)
    } else {
        package.render_explainer(&same)
    };
    let title = document
        .sections
        .into_iter()
        .find(|known| known.id == section)
        .map(|known| known.title)
        .unwrap_or_default();
    Review {
        part,
        section: section.to_owned(),
        title,
    }
}

// ---------------------------------------------------------------------------------------------
// Summary
// ---------------------------------------------------------------------------------------------

/// Result of a session.
#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct Summary {
    /// Quiz or refresher.
    pub mode: Mode,
    /// Points reached.
    pub score: f64,
    /// Number of questions.
    pub total: usize,
    /// Result for each learning goal that was tested.
    pub goals: Vec<GoalResult>,
    /// Confidence against correctness.
    pub table: ConfidenceTable,
    /// Points to revisit, most important first.
    pub revisit: Vec<Revisit>,
}

/// Result for a learning goal.
#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct GoalResult {
    /// Identifier of the goal.
    pub id: String,
    /// Text of the goal.
    pub text: String,
    /// Points reached.
    pub score: f64,
    /// Number of questions.
    pub total: usize,
}

/// Numbers of answers by confidence and correctness.
#[derive(Debug, Clone, Copy, Default, PartialEq, Eq, Serialize)]
pub struct ConfidenceTable {
    /// Sure and right.
    pub sure_right: usize,
    /// Sure and wrong.
    pub sure_wrong: usize,
    /// Unsure and right.
    pub unsure_right: usize,
    /// Unsure and wrong.
    pub unsure_wrong: usize,
}

/// A point to revisit.
#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct Revisit {
    /// Identifier of the question.
    pub question: String,
    /// Question as HTML.
    pub prompt: String,
    /// Whether the learner was sure.
    pub sure: bool,
    /// Whether the answer was correct.
    pub correct: bool,
    /// Section to read again.
    pub review: Review,
}

/// Summarises the answered questions of a session. `figure_address` works as in [`view`].
pub fn summarise(
    package: &Package,
    session: &Session,
    figure_address: &dyn Fn(&str) -> String,
) -> Summary {
    let answered: Vec<(&Question, &Outcome)> = session
        .items
        .iter()
        .filter_map(|item| Some((package.question(&item.question)?, item.outcome.as_ref()?)))
        .collect();

    let mut table = ConfidenceTable::default();
    for (_, outcome) in &answered {
        let cell = match (outcome.confidence.is_sure(), outcome.correct) {
            (true, true) => &mut table.sure_right,
            (true, false) => &mut table.sure_wrong,
            (false, true) => &mut table.unsure_right,
            (false, false) => &mut table.unsure_wrong,
        };
        *cell += 1;
    }

    let goals = package
        .manifest
        .goals
        .iter()
        .filter_map(|goal| {
            let scores: Vec<f64> = answered
                .iter()
                .filter(|(question, _)| question.goal == goal.id)
                .map(|(_, outcome)| outcome.score)
                .collect();
            (!scores.is_empty()).then(|| GoalResult {
                id: goal.id.clone(),
                text: goal.text.clone(),
                score: scores.iter().sum(),
                total: scores.len(),
            })
        })
        .collect();

    let mut revisit: Vec<Revisit> = answered
        .iter()
        .filter(|(_, outcome)| !(outcome.correct && outcome.confidence.is_sure()))
        .map(|(question, outcome)| Revisit {
            question: question.id.clone(),
            prompt: render_prompt(&question.prompt, figure_address).html,
            sure: outcome.confidence.is_sure(),
            correct: outcome.correct,
            review: review(package, question),
        })
        .collect();
    revisit.sort_by_key(|point| Reverse((!point.correct, point.sure)));

    Summary {
        mode: session.mode,
        score: answered.iter().map(|(_, outcome)| outcome.score).sum(),
        total: answered.len(),
        goals,
        table,
        revisit,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn numbers_are_read_as_people_type_them() {
        let parse_number = |input: &str| parse_number(input, None, None).ok();
        let cases = [
            ("0.25", 0.25),
            ("0,25", 0.25),
            (" -0,039 ", -0.039),
            ("\u{2212}0.039", -0.039),
            ("1.234,5", 1234.5),
            ("1,234.5", 1234.5),
            ("1,234,567", 1_234_567.0),
            ("1.234.567", 1_234_567.0),
            ("1e-3", 0.001),
            ("+3", 3.0),
            ("2/3", 2.0 / 3.0),
            ("17%", 0.17),
            ("17 %", 0.17),
            ("0.18.", 0.18),
            ("0,125", 0.125),
            ("12.", 12.0),
        ];
        for (input, expected) in cases {
            let value = parse_number(input).unwrap_or_else(|| panic!("{input} should be a number"));
            assert!(
                (value - expected).abs() < 1e-12,
                "{input} was read as {value}"
            );
        }
        for input in ["", ".", "abc", "1/0", "12abc", "--2", "%", "3 people"] {
            assert_eq!(parse_number(input), None, "{input}");
        }
    }

    #[test]
    fn units_are_ignored() {
        let points = Some("percentage points");
        for (input, unit) in [
            ("3 %", Some("%")),
            ("3", Some("%")),
            ("3 percentage points", points),
            ("3 Percentage Points.", points),
            ("3 %", points),
            ("3", points),
        ] {
            assert_eq!(parse_number(input, unit, None), Ok(3.0), "{input}");
        }
    }

    #[test]
    fn a_separator_with_two_meanings_is_questioned() {
        let ambiguous = |whole: &str, fraction: &str| {
            Err(AnswerError::Ambiguous(whole.into(), fraction.into()))
        };
        assert_eq!(parse_number("5,000", None, Some(0)), ambiguous("5000", "5"));
        assert_eq!(
            parse_number("-1.234", None, Some(2)),
            ambiguous("-1234", "-1.23")
        );
        assert_eq!(
            parse_number("5,000/2", None, None),
            ambiguous("5000", "5.00")
        );
        assert_eq!(parse_number("1.234", None, Some(3)), Ok(1.234));
        assert_eq!(parse_number("12,34", None, Some(0)), Ok(12.34));
        assert_eq!(parse_number("5000", None, Some(0)), Ok(5000.0));
    }

    #[test]
    fn tolerance_includes_its_limit() {
        assert!(within(0.15, 0.10, 0.05));
        assert!(within(0.05, 0.10, 0.05));
        assert!(!within(0.1501, 0.10, 0.05));
    }

    #[test]
    fn confidence_is_ordered() {
        assert!(Confidence::Certain > Confidence::FairlySure);
        assert!(Confidence::FairlySure.is_sure());
        assert!(!Confidence::Unsure.is_sure());
    }

    /// A session with one question: its start, its input, and the time of its answer.
    fn session(started: i64, draft: &str, answered: Option<i64>) -> Session {
        let time = |second| Timestamp::from_second(second).expect("valid");
        Session {
            id: Uuid::new_v4(),
            package: "mean".into(),
            version: "1.0.0".into(),
            mode: Mode::Quiz,
            started: time(started),
            recall: Recall::default(),
            items: vec![Item {
                question: "q1".into(),
                form: String::new(),
                options: Vec::new(),
                hints: 0,
                draft: Some(Draft {
                    text: draft.into(),
                    ..Draft::default()
                }),
                outcome: answered.map(|second| Outcome {
                    answer: Answer::Number("1".into()),
                    confidence: Confidence::Certain,
                    score: 1.0,
                    correct: true,
                    slip: None,
                    marking: None,
                    at: time(second),
                }),
            }],
        }
    }

    #[test]
    fn the_session_with_the_latest_work_goes_on() {
        let (answered, typed, opened) = (
            session(10, "", Some(20)),
            session(30, "a long text", None),
            session(40, " ", None),
        );
        assert!(typed.is_ahead_of(&answered) && !answered.is_ahead_of(&typed));
        for other in [&answered, &typed] {
            assert!(!opened.is_ahead_of(other) && other.is_ahead_of(&opened));
        }
        let later = session(5, "", Some(50));
        assert!(later.is_ahead_of(&typed), "the start does not matter");
    }
}
