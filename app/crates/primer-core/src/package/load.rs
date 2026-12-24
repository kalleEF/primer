//! Reading a package from its folder.

use super::model::{
    Claims, Manifest, Question, QuestionKind, Quiz, Reference, SealFile, Sources, Verification,
};
use super::{Issue, IssueCode, Package, Seal, seal};
use crate::markdown::render_document;
use serde::de::DeserializeOwned;
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::Path;

/// Files that every package contains.
pub const FILES: [&str; 11] = [
    "package.json",
    "explainer.md",
    "toy/index.html",
    "toy/toy.R",
    "toy/reference.json",
    "case.md",
    "quiz.json",
    "sources.json",
    "claims.json",
    "tutor.md",
    "verification.json",
];

/// Files that operating systems create on their own. They are ignored everywhere.
pub const IGNORED_FILES: [&str; 3] = ["desktop.ini", "Thumbs.db", ".DS_Store"];

/// Largest size of a single file.
pub const MAX_FILE_BYTES: u64 = 1024 * 1024;

/// Largest size of a package.
pub const MAX_PACKAGE_BYTES: u64 = 5 * 1024 * 1024;

/// Content of all files, by path with forward slashes.
pub(super) type FileMap = BTreeMap<String, Vec<u8>>;

/// Texts and structured files before references are checked.
struct Parsed {
    manifest: Option<Manifest>,
    explainer: Option<String>,
    case: Option<String>,
    tutor: Option<String>,
    toy_page: Option<String>,
    toy_script: Option<String>,
    reference: Option<Reference>,
    claims: Option<Claims>,
    sources: Option<Sources>,
    quiz: Option<Quiz>,
    verification: Option<Verification>,
    seal: Option<SealFile>,
}

impl Package {
    /// Reads a package. The result can be shown safely: all files are readable and all
    /// references lead somewhere. Rules for authors, such as word limits, are checked by
    /// [`super::validate_folder`].
    pub fn load(folder: &Path) -> Result<Self, Vec<Issue>> {
        let mut issues = Vec::new();
        let files = read_files(folder, &mut issues);
        for name in FILES {
            if !files.contains_key(name) && !issues.iter().any(|issue| issue.file == name) {
                issues.push(Issue::new(
                    IssueCode::MissingFile,
                    name,
                    "This file is missing.",
                ));
            }
        }

        let parsed = Parsed {
            manifest: json(&files, "package.json", &mut issues),
            explainer: text(&files, "explainer.md", &mut issues),
            case: text(&files, "case.md", &mut issues),
            tutor: text(&files, "tutor.md", &mut issues),
            toy_page: text(&files, "toy/index.html", &mut issues),
            toy_script: text(&files, "toy/toy.R", &mut issues),
            reference: json(&files, "toy/reference.json", &mut issues),
            claims: json(&files, "claims.json", &mut issues),
            sources: json(&files, "sources.json", &mut issues),
            quiz: json(&files, "quiz.json", &mut issues),
            verification: json(&files, "verification.json", &mut issues),
            seal: json(&files, "seal.json", &mut issues),
        };
        let seal = seal::compare(&files, parsed.seal.as_ref());

        let Some(package) = assemble(folder, parsed, seal) else {
            return Err(issues);
        };
        if issues.is_empty() {
            check_id(&package.manifest.id, folder, &mut issues);
            check_references(&package, &mut issues);
        }
        if issues.is_empty() {
            Ok(package)
        } else {
            Err(issues)
        }
    }
}

/// The identifier names files and folders, so it is checked before anything uses it.
fn check_id(id: &str, folder: &Path, issues: &mut Vec<Issue>) {
    let name = folder
        .file_name()
        .map(|name| name.to_string_lossy().into_owned())
        .unwrap_or_default();
    if !Package::is_valid_id(id) || id != name {
        issues.push(Issue::new(
            IssueCode::ManifestId,
            "package.json",
            format!("The id \"{id}\" must be lower case with hyphens and equal the folder name \"{name}\"."),
        ));
    }
}

fn assemble(folder: &Path, parsed: Parsed, seal: Seal) -> Option<Package> {
    Some(Package {
        folder: folder.to_owned(),
        manifest: parsed.manifest?,
        explainer: parsed.explainer?,
        case: parsed.case?,
        tutor: parsed.tutor?,
        toy_page: parsed.toy_page?,
        toy_script: parsed.toy_script?,
        reference: parsed.reference?,
        claims: parsed.claims?.claims,
        sources: parsed.sources?.sources,
        questions: parsed.quiz?.questions,
        verification: parsed.verification?,
        seal,
    })
}

/// Reads all files of the folder and reports files that do not belong there.
pub(super) fn read_files(folder: &Path, issues: &mut Vec<Issue>) -> FileMap {
    let mut files = FileMap::new();
    let mut total = 0;
    for directory in ["", "toy", "figures"] {
        let path = if directory.is_empty() {
            folder.to_owned()
        } else {
            folder.join(directory)
        };
        let Ok(entries) = fs::read_dir(&path) else {
            continue;
        };
        for entry in entries.flatten() {
            let file_name = entry.file_name().to_string_lossy().into_owned();
            let name = if directory.is_empty() {
                file_name.clone()
            } else {
                format!("{directory}/{file_name}")
            };
            if IGNORED_FILES.contains(&file_name.as_str()) {
                continue;
            }
            // `symlink_metadata` does not follow links, so a link never leads out of the folder.
            let Ok(metadata) = fs::symlink_metadata(entry.path()) else {
                continue;
            };
            if metadata.is_dir() && matches!(name.as_str(), "toy" | "figures") {
                continue;
            }
            if !metadata.is_file() || !belongs_to_format(&name) {
                issues.push(Issue::new(
                    IssueCode::UnexpectedFile,
                    name,
                    "This file is not part of the package format.",
                ));
                continue;
            }
            total += metadata.len();
            if metadata.len() > MAX_FILE_BYTES {
                issues.push(Issue::new(
                    IssueCode::FileSize,
                    name,
                    "This file is larger than 1 MB.",
                ));
                continue;
            }
            match fs::read(entry.path()) {
                Ok(content) => {
                    files.insert(name, content);
                }
                Err(error) => issues.push(Issue::new(
                    IssueCode::MissingFile,
                    name,
                    format!("This file cannot be read: {error}"),
                )),
            }
        }
    }
    if total > MAX_PACKAGE_BYTES {
        issues.push(Issue::new(
            IssueCode::FileSize,
            "",
            "The package is larger than 5 MB.",
        ));
    }
    files
}

/// Whether a path belongs to the package format.
pub(crate) fn belongs_to_format(name: &str) -> bool {
    FILES.contains(&name)
        || name == "seal.json"
        || name.strip_prefix("figures/").is_some_and(|figure| {
            !figure.starts_with('.')
                && !figure.contains(['/', '\\'])
                && Path::new(figure)
                    .extension()
                    .is_some_and(|ending| ending == "svg" || ending == "png")
        })
}

fn text(files: &FileMap, name: &str, issues: &mut Vec<Issue>) -> Option<String> {
    let content = files.get(name)?;
    match std::str::from_utf8(content) {
        Ok(text) if text.starts_with('\u{FEFF}') => {
            issues.push(Issue::new(
                IssueCode::Encoding,
                name,
                "Save the file as UTF-8 without a byte order mark.",
            ));
            None
        }
        Ok(text) if text.contains('\r') => {
            issues.push(Issue::new(
                IssueCode::Encoding,
                name,
                "Use LF line endings.",
            ));
            None
        }
        Ok(text) => Some(text.to_owned()),
        Err(_) => {
            issues.push(Issue::new(
                IssueCode::Encoding,
                name,
                "The file is not UTF-8.",
            ));
            None
        }
    }
}

fn json<T: DeserializeOwned>(files: &FileMap, name: &str, issues: &mut Vec<Issue>) -> Option<T> {
    let text = text(files, name, issues)?;
    match serde_json::from_str(&text) {
        Ok(value) => Some(value),
        Err(error) => {
            issues.push(Issue::new(IssueCode::InvalidJson, name, error.to_string()));
            None
        }
    }
}

/// Checks identifiers and everything that refers to them.
fn check_references(package: &Package, issues: &mut Vec<Issue>) {
    let goals = identifiers(
        package.manifest.goals.iter().map(|goal| &goal.id),
        "G",
        "package.json",
        issues,
    );
    let sources = identifiers(
        package.sources.iter().map(|source| &source.id),
        "S",
        "sources.json",
        issues,
    );
    let claims = identifiers(
        package.claims.iter().map(|claim| &claim.id),
        "C",
        "claims.json",
        issues,
    );
    identifiers(
        package.questions.iter().map(|question| &question.id),
        "Q",
        "quiz.json",
        issues,
    );

    let mut unknown = |file: &str, message: String| {
        issues.push(Issue::new(IssueCode::UnknownReference, file, message));
    };
    for claim in &package.claims {
        for support in claim
            .support
            .iter()
            .filter(|support| !sources.contains(support.source.as_str()))
        {
            unknown(
                "claims.json",
                format!(
                    "{} refers to the unknown source {}.",
                    claim.id, support.source
                ),
            );
        }
    }

    let explainer = render_document(&package.explainer, &|path| path.to_owned());
    let case = render_document(&package.case, &|path| path.to_owned());
    for (file, document) in [("explainer.md", &explainer), ("case.md", &case)] {
        for id in document
            .claims
            .iter()
            .filter(|id| !claims.contains(id.as_str()))
        {
            unknown(
                file,
                format!("The text refers to the unknown statement {id}."),
            );
        }
    }

    for question in &package.questions {
        let id = &question.id;
        if !goals.contains(question.goal.as_str()) {
            unknown(
                "quiz.json",
                format!("{id} refers to the unknown goal {}.", question.goal),
            );
        }
        for claim in question
            .claims
            .iter()
            .filter(|claim| !claims.contains(claim.as_str()))
        {
            unknown(
                "quiz.json",
                format!("{id} refers to the unknown statement {claim}."),
            );
        }
        let known = Package::split_review(&question.review).is_some_and(|(part, section)| {
            let document = if part == super::Part::Explainer {
                &explainer
            } else {
                &case
            };
            document.sections.iter().any(|known| known.id == section)
        });
        if !known {
            unknown(
                "quiz.json",
                format!(
                    "{id} refers to the unknown section \"{}\".",
                    question.review
                ),
            );
        }
    }
    for question in &package.questions {
        if let Err(message) = check_fields(question) {
            issues.push(Issue::new(
                IssueCode::QuestionFields,
                "quiz.json",
                format!("{}: {message}", question.id),
            ));
        }
    }
}

/// Checks the form of identifiers and returns the known ones.
fn identifiers<'a>(
    ids: impl Iterator<Item = &'a String>,
    prefix: &str,
    file: &str,
    issues: &mut Vec<Issue>,
) -> BTreeSet<&'a str> {
    let mut known = BTreeSet::new();
    for id in ids {
        let valid = id.strip_prefix(prefix).is_some_and(|number| {
            !number.starts_with('0')
                && !number.is_empty()
                && number.bytes().all(|byte| byte.is_ascii_digit())
        });
        if !valid {
            issues.push(Issue::new(
                IssueCode::DuplicateId,
                file,
                format!("\"{id}\" should have the form {prefix}1, {prefix}2 and so on."),
            ));
        } else if !known.insert(id.as_str()) {
            issues.push(Issue::new(
                IssueCode::DuplicateId,
                file,
                format!("{id} is used twice."),
            ));
        }
    }
    known
}

/// Makes sure that a question has exactly the fields of its type.
fn check_fields(question: &Question) -> Result<(), &'static str> {
    let choice = question.options.is_some();
    let number =
        question.answer.is_some() || question.tolerance.is_some() || question.decimals.is_some();
    let number_extra = question.unit.is_some() || question.slips.is_some();
    let text = question.rubric.is_some() || question.model_answer.is_some();
    match question.kind {
        QuestionKind::Choice if choice && !number && !number_extra && !text => Ok(()),
        QuestionKind::Choice => {
            Err("A choice question has the additional field options and no others.")
        }
        QuestionKind::Number
            if !choice
                && !text
                && question.answer.is_some()
                && question.tolerance.is_some()
                && question.decimals.is_some() =>
        {
            Ok(())
        }
        QuestionKind::Number => Err(
            "A number question has the additional fields answer, tolerance and decimals, optionally unit and slips.",
        ),
        QuestionKind::Text
            if !choice
                && !number
                && !number_extra
                && question.rubric.is_some()
                && question.model_answer.is_some() =>
        {
            Ok(())
        }
        QuestionKind::Text => {
            Err("A text question has the additional fields rubric and model_answer and no others.")
        }
    }
}
