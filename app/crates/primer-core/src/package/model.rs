//! Data types of a package. They mirror `docs/package-format.md`.

use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;

/// The five parts a learner works through.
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
    /// Part 5, the second session in R.
    Practice,
}

impl Part {
    /// All parts in the order in which they are meant to be worked through.
    pub const ORDER: [Self; 5] = [
        Self::Explainer,
        Self::Toy,
        Self::Case,
        Self::Quiz,
        Self::Practice,
    ];
}

/// Contents of `package.json`.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Manifest {
    /// Always `primer-package`.
    pub format: String,
    /// Always `2` in this version of the format.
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
    /// Remaining uncertainties in plain words.
    pub open_points: Vec<String>,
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
    /// Minutes for the practice, which is a session of its own.
    pub practice: u32,
}

impl Minutes {
    /// Duration of the first session, from the explainer to the quiz.
    pub fn first_session(self) -> u32 {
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
    /// Whether the package cannot do without the source.
    pub key: bool,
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
    /// Data set.
    Data,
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
    /// Nothing. The source is missing if it is a key source, and further reading otherwise.
    NotRead,
}

impl ReadDepth {
    /// Whether the text itself was read, at least where the package relies on it.
    pub fn reached_the_text(self) -> bool {
        matches!(self, Self::FullText | Self::Part)
    }
}

/// Result of the identity check.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Identity {
    /// Result of the check, `confirmed` in a finished package.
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
    /// Not looked up yet, or not found.
    Open,
    /// Title, first author and year match the registry.
    Confirmed,
    /// The registry says that the source was retracted.
    Retracted,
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
    /// Not done yet.
    Open,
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

/// Contents of `practice/tasks.json`.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Tasks {
    /// R packages from CRAN that the practice needs.
    pub packages: Vec<String>,
    /// All tasks in the order of the document.
    pub tasks: Vec<Task>,
}

/// A task of the practice.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Task {
    /// Label of the chunk that the learner completes.
    pub chunk: String,
    /// Title.
    pub title: String,
    /// Learning goal that the task practises.
    pub goal: String,
    /// Hints from gentle to strong.
    pub hints: Vec<String>,
    /// Results that are compared.
    pub checks: Vec<Check>,
    /// What the result means, shown after the task has been solved.
    pub explanation: String,
    /// Statements that the explanation rests on.
    pub claims: Vec<String>,
}

/// A result of a task that is compared with the correct number.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Check {
    /// Name of the result.
    pub label: String,
    /// R expression that returns the number.
    pub value: String,
    /// What the expression expects, in plain words.
    pub needs: String,
    /// Correct number.
    pub expected: f64,
    /// Largest accepted difference.
    pub tolerance: f64,
    /// Typical wrong results with feedback.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub slips: Option<Vec<Slip>>,
}

/// Contents of `practice/data.json`.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct DataFiles {
    /// All data files.
    pub files: Vec<DataFile>,
}

/// Origin and content of a data file.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct DataFile {
    /// Path as the code uses it, for example `data/nhanes.csv`.
    pub file: String,
    /// Name of the data set and what the rows are.
    pub title: String,
    /// Identifier of the source.
    pub source: String,
    /// Terms under which the data may be passed on.
    pub licence: String,
    /// Date on which the data were retrieved.
    pub retrieved: String,
    /// Number of rows without the header.
    pub rows: usize,
    /// How the file was made from the original.
    pub preparation: String,
    /// All columns in the order of the file.
    pub variables: Vec<Variable>,
}

/// Column of a data file.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Variable {
    /// Name of the column.
    pub name: String,
    /// Meaning, unit and codes.
    pub description: String,
}

/// Contents of `reviews.json`.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Reviews {
    /// The three reviewers.
    pub reviewers: Vec<Reviewer>,
    /// One rating for each artifact and criterion.
    pub ratings: Vec<Rating>,
    /// Everything the reviewers objected to.
    pub findings: Vec<Finding>,
}

/// A reviewer that has not taken part in writing the package.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Reviewer {
    /// Perspective of the reviewer.
    pub id: Perspective,
    /// Whether the reviewer worked without knowledge of the writing process and the other reports.
    pub independent: bool,
    /// Date on which the review was completed.
    pub completed: String,
    /// Checksum of the content that the reviewer has judged.
    pub content: String,
    /// What the reviewer did.
    pub approach: String,
    /// Judgement in a few sentences.
    pub verdict: String,
    /// Whether the reviewer would use the package unchanged in a course at a leading university.
    pub approved: bool,
}

/// Perspective of a reviewer.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Perspective {
    /// Works through the package like the learner it was written for.
    Learner,
    /// Judges the teaching.
    Teaching,
    /// Checks statements, numbers and code.
    Method,
}

impl Perspective {
    /// All perspectives.
    pub const ALL: [Self; 3] = [Self::Learner, Self::Teaching, Self::Method];
}

/// What a rating is about.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Artifact {
    /// Part 1.
    Explainer,
    /// Part 2.
    Toy,
    /// Part 3.
    Case,
    /// Part 4.
    Quiz,
    /// Part 5.
    Practice,
    /// The package as a whole.
    Package,
}

impl Artifact {
    /// The parts and the whole.
    pub const ALL: [Self; 6] = [
        Self::Explainer,
        Self::Toy,
        Self::Case,
        Self::Quiz,
        Self::Practice,
        Self::Package,
    ];
}

/// Criterion of the review. The skill explains what each rating means.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ReviewCriterion {
    /// Every sentence can be understood at the first reading.
    Clarity,
    /// Fits the prior knowledge and does not overload.
    Level,
    /// Keeps the learner thinking and interested.
    Engagement,
    /// The stated times are realistic.
    Pace,
    /// Builds understanding step by step.
    DidacticQuality,
    /// Follows teaching practice that is supported by research.
    TeachingPractice,
    /// One thread, one vocabulary, one set of symbols.
    Coherence,
    /// Can be used by everyone and speaks of people with respect.
    Accessibility,
    /// Questions, wrong options, hints and feedback.
    Assessment,
    /// Goals, teaching and tests belong together.
    Alignment,
    /// Bounded scope and sensible follow-up topics.
    Focus,
    /// The learner can use the concept in their own work.
    Transfer,
    /// Occasions to predict, recall and judge one's own certainty.
    SelfRegulation,
    /// The briefing prepares the tutor well.
    Tutoring,
    /// Statements and numbers are right.
    Correctness,
    /// Suitable, current sources with exact places, and a fair account of disagreement.
    Evidence,
    /// Assumptions, conditions and uncertainty are treated properly.
    MethodRigour,
    /// The code can be understood and reproduced.
    CodeTransparency,
    /// Explains why the method works and where it fails.
    Depth,
    /// Responsible use of data and careful causal language.
    Responsibility,
}

impl ReviewCriterion {
    /// All criteria.
    pub const ALL: [Self; 20] = [
        Self::Clarity,
        Self::Level,
        Self::Engagement,
        Self::Pace,
        Self::DidacticQuality,
        Self::TeachingPractice,
        Self::Coherence,
        Self::Accessibility,
        Self::Assessment,
        Self::Alignment,
        Self::Focus,
        Self::Transfer,
        Self::SelfRegulation,
        Self::Tutoring,
        Self::Correctness,
        Self::Evidence,
        Self::MethodRigour,
        Self::CodeTransparency,
        Self::Depth,
        Self::Responsibility,
    ];

    /// Reviewer who judges the criterion.
    pub fn reviewer(self) -> Perspective {
        match self {
            Self::Clarity | Self::Level | Self::Engagement | Self::Pace => Perspective::Learner,
            Self::DidacticQuality
            | Self::TeachingPractice
            | Self::Coherence
            | Self::Accessibility
            | Self::Assessment
            | Self::Alignment
            | Self::Focus
            | Self::Transfer
            | Self::SelfRegulation
            | Self::Tutoring => Perspective::Teaching,
            Self::Correctness
            | Self::Evidence
            | Self::MethodRigour
            | Self::CodeTransparency
            | Self::Depth
            | Self::Responsibility => Perspective::Method,
        }
    }

    /// Whether the criterion is rated for an artifact.
    pub fn applies_to(self, artifact: Artifact) -> bool {
        match self {
            Self::Pace
            | Self::Alignment
            | Self::Focus
            | Self::Transfer
            | Self::SelfRegulation
            | Self::Tutoring
            | Self::Depth
            | Self::Responsibility => artifact == Artifact::Package,
            Self::Assessment => matches!(artifact, Artifact::Quiz | Artifact::Practice),
            Self::CodeTransparency => matches!(artifact, Artifact::Toy | Artifact::Practice),
            // The whole package stands for the texts outside the parts, such as the briefing
            Self::Correctness => true,
            _ => artifact != Artifact::Package,
        }
    }

    /// Lowest rating with which a package may be released. The learner cannot notice errors, so
    /// facts and evidence have to be flawless.
    pub fn required_rating(self) -> u8 {
        match self {
            Self::Correctness | Self::Evidence => 4,
            _ => 3,
        }
    }
}

/// Rating of an artifact.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Rating {
    /// The artifact.
    pub artifact: Artifact,
    /// The criterion.
    pub criterion: ReviewCriterion,
    /// 1 harms learning, 2 needs work, 3 meets the standard, 4 exemplary.
    pub rating: u8,
    /// Evidence for the rating.
    pub reason: String,
}

/// Objection of a reviewer.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Finding {
    /// `F1`, `F2`, …
    pub id: String,
    /// Who raised it.
    pub reviewer: Perspective,
    /// The artifact.
    pub artifact: Artifact,
    /// The criterion.
    pub criterion: ReviewCriterion,
    /// Weight.
    pub severity: Severity,
    /// The objection.
    pub finding: String,
    /// What the author changed, or why nothing was changed.
    pub resolution: String,
    /// Answer of the reviewer to a resolution that was not enough.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub reply: Option<String>,
    /// Whether the reviewer accepts the resolution.
    pub settled: bool,
}

/// Weight of a finding.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Severity {
    /// Misleads the learner or blocks a learning goal.
    Serious,
    /// An improvement.
    Minor,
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
