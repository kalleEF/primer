//! Data types of a package. They mirror `docs/package-format.md`.

use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;

/// The four parts a learner works through.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Part {
    /// Part 1, the text that builds the mental model.
    Explainer,
    /// Part 2, the interactive figure and its R script.
    Toy,
    /// Part 3, the published study or policy document.
    Case,
    /// Part 4, the quiz.
    Quiz,
}

/// Contents of `package.json`.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Manifest {
    /// Always `primer-package`.
    pub format: String,
    /// Always `1` in this version of the format.
    pub format_version: u32,
    /// Identifier, equal to the folder name.
    pub id: String,
    /// Version of the package, `MAJOR.MINOR.PATCH`.
    pub version: String,
    /// Name of the concept.
    pub title: String,
    /// One line that explains the title.
    pub subtitle: String,
    /// Field the concept belongs to.
    pub field: String,
    /// Language tag, for example `en-GB`.
    pub language: String,
    /// Date of creation.
    pub created: String,
    /// Prior knowledge the package was written for.
    pub learner: Learner,
    /// Expected duration of each part.
    pub minutes: Minutes,
    /// Learning goals.
    pub goals: Vec<Goal>,
    /// Terms the learner should know beforehand.
    pub prerequisites: Vec<Prerequisite>,
    /// What the package covers and leaves out.
    pub scope: Scope,
    /// Topics that could come next.
    pub follow_ups: Vec<FollowUp>,
}

/// Prior knowledge stated in the intake.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Learner {
    /// Level of prior knowledge.
    pub level: Level,
    /// One sentence about the learner's starting point.
    pub note: String,
}

/// Level of prior knowledge.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Level {
    /// The concept is new.
    New,
    /// The idea is known, the details are not.
    Rusty,
    /// The concept has been used before.
    Experienced,
}

/// Expected minutes for each part.
#[derive(Debug, Clone, Copy, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Minutes {
    /// Minutes for the explainer.
    pub explainer: u32,
    /// Minutes for the toy example.
    pub toy: u32,
    /// Minutes for the real-world example.
    pub case: u32,
    /// Minutes for the quiz.
    pub quiz: u32,
}

impl Minutes {
    /// Duration of the whole package.
    pub fn total(self) -> u32 {
        self.explainer + self.toy + self.case + self.quiz
    }
}

/// One learning goal.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Goal {
    /// `G1`, `G2`, …
    pub id: String,
    /// What the learner can do afterwards.
    pub text: String,
}

/// A term the learner should know beforehand.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Prerequisite {
    /// The term.
    pub term: String,
    /// A short explanation.
    pub explanation: String,
}

/// Limits of the package.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Scope {
    /// Topics that are covered.
    pub includes: Vec<String>,
    /// Topics that are left out on purpose.
    pub excludes: Vec<Exclusion>,
}

/// A topic that is left out.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Exclusion {
    /// The topic.
    pub topic: String,
    /// Why it is left out.
    pub reason: String,
}

/// Suggestion for a later package.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct FollowUp {
    /// Name of the topic.
    pub title: String,
    /// Why it is a useful next topic.
    pub why: String,
    /// How it relates to this package.
    pub relation: Relation,
}

/// Relation of a follow-up topic to the package.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Relation {
    /// Builds on the package.
    NextStep,
    /// Explains something the package takes for granted.
    Background,
    /// Solves a similar problem in another way.
    Alternative,
}

/// Contents of `claims.json`.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Claims {
    /// All checked statements.
    pub claims: Vec<Claim>,
}

/// A statement that was checked against its source.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Claim {
    /// `C1`, `C2`, …
    pub id: String,
    /// The statement in the package's own words.
    pub text: String,
    /// Type of statement.
    pub kind: ClaimKind,
    /// Sources and places that support it.
    pub support: Vec<Support>,
    /// What the check relied on.
    pub basis: Basis,
    /// Condition, limit or calculation.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub note: Option<String>,
    /// Date of the check.
    pub checked: String,
}

/// Type of a statement.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ClaimKind {
    /// Meaning of a term.
    Definition,
    /// Established knowledge.
    Fact,
    /// A published or derived number.
    Number,
    /// How a result should be read.
    Interpretation,
    /// Held by some experts and disputed by others.
    Position,
}

/// A place in a source.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Support {
    /// Identifier of the source.
    pub source: String,
    /// Page, section, equation or table.
    pub locator: String,
}

/// What a check relied on.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Basis {
    /// The passage in the full text was read.
    FullText,
    /// Only the abstract was available.
    Abstract,
    /// Derived from published numbers by calculation.
    Computed,
}

/// Contents of `sources.json`.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Sources {
    /// All sources, further reading included.
    pub sources: Vec<Source>,
}

/// A source with its identity check.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Source {
    /// `S1`, `S2`, …
    pub id: String,
    /// Type of source.
    #[serde(rename = "type")]
    pub kind: SourceKind,
    /// Authors in the form `O'Donnell O`.
    pub authors: Vec<String>,
    /// Year of publication.
    pub year: u16,
    /// Title.
    pub title: String,
    /// Journal or publisher.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub container: Option<String>,
    /// Volume.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub volume: Option<String>,
    /// Issue.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub issue: Option<String>,
    /// Pages or article number.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub pages: Option<String>,
    /// Digital object identifier without the resolver address.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub doi: Option<String>,
    /// Address of the text or its landing page.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub url: Option<String>,
    /// Whether everyone can read the full text free of charge.
    pub open: bool,
    /// How much of the source was read for the check.
    pub read: ReadDepth,
    /// Role of the source in the package.
    pub used_for: String,
    /// Result of the identity check.
    pub identity: Identity,
    /// Corrections or other notices.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub notice: Option<String>,
}

/// Type of source.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum SourceKind {
    /// Textbook.
    Textbook,
    /// Handbook or practical guide.
    Handbook,
    /// Original or leading methods paper.
    Methods,
    /// Course, tutorial paper or similar.
    Teaching,
    /// Study that applies the concept.
    Application,
    /// Policy document.
    Policy,
    /// Software documentation.
    Software,
}

/// How much of a source was read.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ReadDepth {
    /// The complete text.
    FullText,
    /// The parts that the package uses.
    Part,
    /// The abstract.
    Abstract,
    /// Nothing; the source is further reading.
    NotRead,
}

/// Result of the identity check.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Identity {
    /// Status, always `confirmed` in a finished package.
    pub status: IdentityStatus,
    /// Registry that confirmed the source.
    pub registry: Registry,
    /// Date of the check.
    pub checked: String,
}

/// Status of the identity check.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum IdentityStatus {
    /// Title, first author and year match the registry.
    Confirmed,
}

/// Registry that confirmed a source.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum Registry {
    /// crossref.org
    Crossref,
    /// openalex.org
    OpenAlex,
    /// datacite.org
    DataCite,
    /// pubmed.ncbi.nlm.nih.gov
    PubMed,
    /// The page of the publisher or institution.
    #[serde(rename = "Publisher page")]
    PublisherPage,
}

/// Contents of `quiz.json`.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Quiz {
    /// All questions of both sets.
    pub questions: Vec<Question>,
}

/// A quiz question. The fields for the three types are optional here and checked on loading.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Question {
    /// `Q1`, `Q2`, …
    pub id: String,
    /// First quiz or reserve for refreshers.
    pub set: QuestionSet,
    /// Type of question.
    #[serde(rename = "type")]
    pub kind: QuestionKind,
    /// Learning goal the question tests.
    pub goal: String,
    /// The question.
    pub prompt: String,
    /// Hints from gentle to strong.
    pub hints: Vec<String>,
    /// Why the correct answer is correct.
    pub explanation: String,
    /// Section to read again, for example `explainer#binary`.
    pub review: String,
    /// Statements that support the answer key.
    pub claims: Vec<String>,
    /// Options of a choice question.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub options: Option<Vec<ChoiceOption>>,
    /// Correct number.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub answer: Option<f64>,
    /// Largest accepted difference from the correct number.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub tolerance: Option<f64>,
    /// Requested number of decimals.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub decimals: Option<u8>,
    /// Unit of the number.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub unit: Option<String>,
    /// Typical wrong numbers with feedback.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub slips: Option<Vec<Slip>>,
    /// Criteria for a text answer.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub rubric: Option<Vec<Criterion>>,
    /// Example of a complete text answer.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub model_answer: Option<String>,
}

/// Question set.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum QuestionSet {
    /// Part of the first quiz.
    Core,
    /// Reserved for refreshers.
    Refresh,
}

/// Type of question.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum QuestionKind {
    /// One correct option.
    Choice,
    /// A number with a tolerance.
    Number,
    /// An answer in the learner's own words.
    Text,
}

/// Option of a choice question.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ChoiceOption {
    /// `a`, `b`, …
    pub id: String,
    /// The option.
    pub text: String,
    /// Whether this is the correct option.
    pub correct: bool,
    /// Explanation shown after the answer.
    pub feedback: String,
}

/// A typical wrong number.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Slip {
    /// The wrong number.
    pub value: f64,
    /// What went wrong.
    pub feedback: String,
}

/// Criterion for a text answer.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Criterion {
    /// `r1`, `r2`, …
    pub id: String,
    /// What the answer has to contain.
    pub criterion: String,
    /// Weight, 1 or 2.
    pub points: u8,
}

/// Contents of `verification.json`.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Verification {
    /// Date of completion.
    pub completed: String,
    /// Who carried out the support check.
    pub checked_by: CheckedBy,
    /// The five steps in fixed order.
    pub steps: Vec<Step>,
    /// Remaining uncertainties.
    pub open_points: Vec<String>,
}

/// Who carried out the support check.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum CheckedBy {
    /// An agent that had not seen the writing process.
    SeparateAgent,
    /// The author in a separate second pass.
    SecondPass,
}

/// One verification step.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Step {
    /// Which step.
    pub id: StepId,
    /// Result.
    pub result: StepResult,
    /// What was done and found.
    pub details: String,
}

/// The five verification steps.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum StepId {
    /// Sources exist and match.
    Identity,
    /// Statements are supported by their sources.
    Support,
    /// Numbers were calculated again.
    Numbers,
    /// Questions were solved without the key.
    Quiz,
    /// The files follow the format.
    Structure,
}

impl StepId {
    /// All steps in the required order.
    pub const ORDER: [Self; 5] = [
        Self::Identity,
        Self::Support,
        Self::Numbers,
        Self::Quiz,
        Self::Structure,
    ];
}

/// Result of a verification step.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum StepResult {
    /// Passed.
    Passed,
    /// Passed; the details name a limit.
    PassedWithNotes,
}

/// Contents of `toy/reference.json`.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Reference {
    /// Largest accepted difference.
    pub tolerance: f64,
    /// Expected values for chosen states.
    pub cases: Vec<ReferenceCase>,
}

/// Expected values for one state of the toy example.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ReferenceCase {
    /// Name of the case.
    pub case: String,
    /// State of the controls.
    pub state: serde_json::Map<String, serde_json::Value>,
    /// Expected results.
    pub values: BTreeMap<String, f64>,
}

/// Contents of `seal.json`.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SealFile {
    /// Always `primer-seal`.
    pub format: String,
    /// Always `sha256`.
    pub algorithm: String,
    /// Date of the seal.
    pub sealed: String,
    /// Checksum of every file.
    pub files: BTreeMap<String, String>,
}
