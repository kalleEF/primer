//! Packages: data types, reading, validation and seal.

mod load;
mod missing;
mod model;
mod reference;
mod release;
mod seal;
mod sheet;
mod strict;
mod validate;

#[cfg(not(target_family = "wasm"))]
pub(crate) use load::belongs_to_format;
pub use load::{FILES, FORMAT_VERSION, FileMap, IGNORED_FILES, MAX_FILE_BYTES, MAX_PACKAGE_BYTES};
pub use missing::MissingSource;
pub use model::*;
pub use release::Release;
pub(crate) use seal::checksum;
pub use seal::{Seal, SealDifference};
pub use sheet::{Sheet, SheetField};
pub use validate::{Stage, validate_folder};

use crate::markdown::Rendered;
use crate::practice::Practice;
use serde::Serialize;
use std::path::PathBuf;
use std::sync::Arc;
use std::{fmt, fs, io};

/// A package that was read completely and whose references fit together.
#[derive(Debug, Clone)]
pub struct Package {
    /// Folder of the package.
    pub folder: PathBuf,
    /// Content of all files, if the package was not read from a folder.
    files: Option<Arc<FileMap>>,
    /// `package.json`
    pub manifest: Manifest,
    /// `explainer.md`
    pub explainer: String,
    /// `case.md`
    pub case: String,
    /// `tutor.md`
    pub tutor: String,
    /// `toy/index.html`
    pub toy_page: String,
    /// `toy/toy.R`
    pub toy_script: String,
    /// `toy/reference.json`
    pub reference: Reference,
    /// `claims.json`
    pub claims: Vec<Claim>,
    /// `sources.json`
    pub sources: Vec<Source>,
    /// `quiz.json`
    pub questions: Vec<Question>,
    /// Folder `practice/`
    pub practice: Practice,
    /// `sheet.md`
    pub sheet: Sheet,
    /// `practice/sheet_test.R`, which shows that the R lines of the sheet work.
    pub sheet_test: String,
    /// `verification.json`
    pub verification: Verification,
    /// `reviews.json`. It is missing while the package waits for sources.
    pub reviews: Option<Reviews>,
    /// Checksum of everything that the reviewers judge.
    pub content: String,
    /// Comparison of the files with their checksums.
    pub seal: Seal,
    /// Checksum of every file at the time of reading.
    checksums: seal::Checksums,
}

impl Package {
    /// Whether a text can be the identifier of a package. Identifiers are used as names of files
    /// and folders, so they contain only lower-case letters, digits and single hyphens.
    pub fn is_valid_id(id: &str) -> bool {
        !id.is_empty()
            && id.len() <= 60
            && id.split('-').all(|part| {
                !part.is_empty()
                    && part
                        .bytes()
                        .all(|byte| byte.is_ascii_lowercase() || byte.is_ascii_digit())
            })
    }

    /// Whether a path leads to a figure: an `.svg` or `.png` file directly in `figures/`.
    pub fn is_figure(path: &str) -> bool {
        path.strip_prefix("figures/").is_some_and(|name| {
            !name.starts_with('.')
                && !name.contains(['/', '\\'])
                && [".svg", ".png"]
                    .iter()
                    .any(|ending| name.len() > ending.len() && name.ends_with(ending))
        })
    }

    /// Whether a path leads to a data file: a `.csv` file directly in `practice/data/`.
    pub fn is_data(path: &str) -> bool {
        path.strip_prefix("practice/data/").is_some_and(|name| {
            !name.starts_with('.')
                && !name.contains(['/', '\\'])
                && name
                    .strip_suffix(".csv")
                    .is_some_and(|stem| !stem.is_empty())
        })
    }

    /// Reads a file of the package. A file that has changed since the package was read is an error,
    /// so nothing is shown or calculated that the release does not cover.
    pub fn read(&self, name: &str) -> io::Result<Vec<u8>> {
        let content = match &self.files {
            Some(files) => files.get(name).cloned().ok_or(io::ErrorKind::NotFound)?,
            None => fs::read(self.folder.join(name))?,
        };
        if self.checksums.get(name) == Some(&checksum(&content)) {
            return Ok(content);
        }
        Err(io::Error::new(
            io::ErrorKind::InvalidData,
            format!("{name} has changed. Look for new packages to restore it."),
        ))
    }

    /// Finds a question by its identifier.
    pub fn question(&self, id: &str) -> Option<&Question> {
        self.questions.iter().find(|question| question.id == id)
    }

    /// Finds a statement by its identifier.
    pub fn claim(&self, id: &str) -> Option<&Claim> {
        self.claims.iter().find(|claim| claim.id == id)
    }

    /// Finds a source by its identifier.
    pub fn source(&self, id: &str) -> Option<&Source> {
        self.sources.iter().find(|source| source.id == id)
    }

    /// Renders the explainer. Image paths are turned into addresses by `figure_address`.
    pub fn render_explainer(&self, figure_address: &dyn Fn(&str) -> String) -> Rendered {
        crate::markdown::render_document(&self.explainer, figure_address)
    }

    /// Renders the real-world example. Image paths are turned into addresses by `figure_address`.
    pub fn render_case(&self, figure_address: &dyn Fn(&str) -> String) -> Rendered {
        crate::markdown::render_document(&self.case, figure_address)
    }

    /// Splits a reference such as `explainer#binary` into part and section.
    pub fn split_review(review: &str) -> Option<(Part, &str)> {
        let (part, section) = review.split_once('#')?;
        let part = match part {
            "explainer" => Part::Explainer,
            "case" => Part::Case,
            _ => return None,
        };
        (!section.is_empty()).then_some((part, section))
    }
}

/// A violation of the package format.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Issue {
    /// Code shared with the Python validator.
    pub code: IssueCode,
    /// File in which the problem lies.
    pub file: String,
    /// Explanation for the author.
    pub message: String,
}

impl Issue {
    /// Whether the issue only says that an important text is missing. Such a package is locked and
    /// otherwise fine.
    pub fn is_lock(&self) -> bool {
        self.code == IssueCode::MissingFullText
    }

    /// Creates an issue.
    pub fn new(code: IssueCode, file: impl Into<String>, message: impl Into<String>) -> Self {
        Self {
            code,
            file: file.into(),
            message: message.into(),
        }
    }
}

impl fmt::Display for Issue {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(formatter, "{} [{}] {}", self.file, self.code, self.message)
    }
}

macro_rules! issue_codes {
    ($($(#[$meta:meta])* $name:ident => $text:literal,)+) => {
        /// Code of a problem. The Python validator of the skill uses the same codes.
        #[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
        pub enum IssueCode {
            $($(#[$meta])* $name,)+
        }

        impl IssueCode {
            /// All codes.
            pub const ALL: &'static [Self] = &[$(Self::$name,)+];

            /// Text of the code, for example `raw-html`.
            pub const fn as_str(self) -> &'static str {
                match self {
                    $(Self::$name => $text,)+
                }
            }
        }
    };
}

issue_codes! {
    /// A required file is missing.
    MissingFile => "missing-file",
    /// The folder contains a file that does not belong to the format.
    UnexpectedFile => "unexpected-file",
    /// A file or the whole package is too large.
    FileSize => "file-size",
    /// A text file is not UTF-8 or uses Windows line endings.
    Encoding => "encoding",
    /// A JSON file cannot be read or does not follow the format.
    InvalidJson => "invalid-json",
    /// Name or version of the format is wrong.
    ManifestFormat => "manifest-format",
    /// The package identifier is invalid or differs from the folder name.
    ManifestId => "manifest-id",
    /// The package version is invalid.
    ManifestVersion => "manifest-version",
    /// A text is empty or too long.
    TextLength => "text-length",
    /// A date is invalid.
    Date => "date",
    /// The expected duration lies outside the limits.
    Minutes => "minutes",
    /// Number or numbering of the learning goals is wrong.
    Goals => "goals",
    /// Number of follow-up topics is wrong.
    FollowUps => "follow-ups",
    /// Too many prerequisites.
    Prerequisites => "prerequisites",
    /// A text contains HTML.
    RawHtml => "raw-html",
    /// A heading breaks the rules.
    Heading => "heading",
    /// A supported passage is written incorrectly.
    Passage => "passage",
    /// A dollar sign starts no formula, or an amount of money was read as one.
    Formula => "formula",
    /// A block is written incorrectly.
    Block => "block",
    /// A note on skipping a section is missing, stands in the wrong place or has the wrong form.
    Skip => "skip",
    /// A link neither starts with `https://` nor names a primer.
    Link => "link",
    /// The explainer does not say why its topic matters.
    Motivation => "motivation",
    /// An image is missing, has no description or lies outside `figures/`.
    Image => "image",
    /// A text is too short or too long.
    WordCount => "word-count",
    /// A file still contains a mark of the template.
    Unfinished => "unfinished",
    /// An identifier is used twice or has the wrong form.
    DuplicateId => "duplicate-id",
    /// Something refers to an identifier that does not exist.
    UnknownReference => "unknown-reference",
    /// A statement is not used anywhere.
    UnusedClaim => "unused-claim",
    /// A statement has no source or no exact place.
    ClaimSupport => "claim-support",
    /// A statement contains the answer to a question or a task.
    ClaimAnswer => "claim-answer",
    /// A central statement rests only on sources that are not marked as important.
    SourceKey => "source-key",
    /// A statement rests on a source that was not read.
    UnreadSource => "unread-source",
    /// A disputed position stands alone.
    PositionPair => "position-pair",
    /// A calculated value lacks a note on the calculation.
    ComputedNote => "computed-note",
    /// A required type of source is missing.
    SourceMix => "source-mix",
    /// An important source was not read in full text.
    MissingFullText => "missing-full-text",
    /// A source has no usable address.
    SourceAddress => "source-address",
    /// A source was not found in a registry, or it was retracted.
    SourceIdentity => "source-identity",
    /// The numbers of questions are wrong.
    QuestionMix => "question-mix",
    /// A learning goal is not tested often enough.
    GoalCoverage => "goal-coverage",
    /// The fields of a question do not fit its type.
    QuestionFields => "question-fields",
    /// The options of a choice question are wrong.
    ChoiceOptions => "choice-options",
    /// Answer, tolerance or typical errors of a number question are wrong.
    NumberAnswer => "number-answer",
    /// The rubric of a text question is wrong.
    Rubric => "rubric",
    /// The number of hints is wrong.
    Hints => "hints",
    /// The toy example refers to the network.
    ToyNetwork => "toy-network",
    /// The toy example lacks its calculation script or the exchange with the application.
    ToyModel => "toy-model",
    /// The reference values are incomplete.
    ReferenceCases => "reference-cases",
    /// The document of the practice breaks the rules for chunks.
    PracticeChunk => "practice-chunk",
    /// The practice has the wrong number of steps or tasks.
    PracticeMix => "practice-mix",
    /// A task does not fit its chunk, or its fields are wrong.
    PracticeTask => "practice-task",
    /// The expected value, tolerance or typical errors of a check are wrong.
    PracticeCheck => "practice-check",
    /// The code of the practice is hard to follow or reaches beyond its folder.
    PracticeCode => "practice-code",
    /// The solutions or the second route are incomplete.
    PracticeSolution => "practice-solution",
    /// The description of the data does not fit the files.
    PracticeData => "practice-data",
    /// The cheat sheet lacks a field, or a field breaks its rules.
    Sheet => "sheet",
    /// The tutor briefing lacks a section or has the wrong length.
    TutorBriefing => "tutor-briefing",
    /// The verification steps are incomplete.
    VerificationSteps => "verification-steps",
    /// A reviewer is missing, was not independent or has not approved the package.
    ReviewReviewer => "review-reviewer",
    /// The content has changed since a reviewer judged it.
    ReviewOutdated => "review-outdated",
    /// A rating is missing, appears twice or is too low.
    ReviewRating => "review-rating",
    /// A finding is incomplete or not settled.
    ReviewFinding => "review-finding",
    /// The seal is missing.
    SealMissing => "seal-missing",
    /// A file differs from its checksum.
    SealMismatch => "seal-mismatch",
}

impl fmt::Display for IssueCode {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str(self.as_str())
    }
}

impl Serialize for IssueCode {
    fn serialize<S: serde::Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        serializer.serialize_str(self.as_str())
    }
}
