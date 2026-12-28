//! Reading a package from its folder.

use super::model::{
    Claims, DataFiles, Manifest, Question, QuestionKind, Quiz, Reference, Reviews, SealFile,
    Sources, Tasks, Verification,
};
use super::{Issue, IssueCode, Package, Seal, Sheet, seal, strict};
use crate::markdown::{claims_in, render_document};
use crate::practice::{Practice, StepKind};
use serde::Deserialize;
use serde::de::DeserializeOwned;
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::Path;
use std::sync::Arc;

/// Version of the package format that this program reads.
pub const FORMAT_VERSION: u32 = 5;

/// Files that every package contains.
pub const FILES: [&str; 18] = [
    "package.json",
    "explainer.md",
    "toy/index.html",
    "toy/toy.R",
    "toy/reference.json",
    "case.md",
    "quiz.json",
    "practice/practice.Rmd",
    "practice/tasks.json",
    "practice/solutions.R",
    "practice/second_route.R",
    "practice/sheet_test.R",
    "practice/data.json",
    "sources.json",
    "claims.json",
    "sheet.md",
    "tutor.md",
    "verification.json",
];

/// Folders of a package. The empty name stands for the package itself.
const FOLDERS: [&str; 5] = ["", "toy", "figures", "practice", "practice/data"];

/// Files that operating systems create on their own. They are ignored everywhere.
pub const IGNORED_FILES: [&str; 3] = ["desktop.ini", "Thumbs.db", ".DS_Store"];

/// Largest size of a single file.
pub const MAX_FILE_BYTES: u64 = 1024 * 1024;

/// Largest size of a package.
pub const MAX_PACKAGE_BYTES: u64 = 5 * 1024 * 1024;

/// Content of all files of a package, by path with forward slashes.
pub type FileMap = BTreeMap<String, Vec<u8>>;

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
    practice: Option<Practice>,
    sheet: Option<String>,
    sheet_test: Option<String>,
    verification: Option<Verification>,
    reviews: Option<Reviews>,
    seal: Option<SealFile>,
}

/// The only field of `package.json` that every version of the format has.
#[derive(Deserialize)]
struct Header {
    format_version: u32,
}

impl Package {
    /// Reads a package. The result can be shown safely: all files are readable and all
    /// references lead somewhere. Rules for authors, such as word limits, are checked by
    /// [`super::validate_folder`].
    pub fn load(folder: &Path) -> Result<Self, Vec<Issue>> {
        let mut issues = Vec::new();
        let files = read_files(folder, &mut issues);
        Self::from_content(folder, &files, issues)
    }

    /// Reads a package from the content of its files, as the web app receives them. `id` is the
    /// name that its folder has in the library.
    pub fn from_files(id: &str, files: FileMap) -> Result<Self, Vec<Issue>> {
        let unexpected = files.keys().filter(|name| !belongs_to_format(name));
        let issues = unexpected.map(|name| unexpected_file(name)).collect();
        let mut package = Self::from_content(Path::new(id), &files, issues)?;
        package.files = Some(Arc::new(files));
        Ok(package)
    }

    fn from_content(
        folder: &Path,
        files: &FileMap,
        mut issues: Vec<Issue>,
    ) -> Result<Self, Vec<Issue>> {
        if let Some(issue) = check_version(files) {
            return Err(vec![issue]);
        }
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
            manifest: json(files, "package.json", &mut issues),
            explainer: text(files, "explainer.md", &mut issues),
            case: text(files, "case.md", &mut issues),
            tutor: text(files, "tutor.md", &mut issues),
            toy_page: text(files, "toy/index.html", &mut issues),
            toy_script: text(files, "toy/toy.R", &mut issues),
            reference: json(files, "toy/reference.json", &mut issues),
            claims: json(files, "claims.json", &mut issues),
            sources: json(files, "sources.json", &mut issues),
            quiz: json(files, "quiz.json", &mut issues),
            practice: practice(files, &mut issues),
            sheet: text(files, "sheet.md", &mut issues),
            sheet_test: text(files, "practice/sheet_test.R", &mut issues),
            verification: json(files, "verification.json", &mut issues),
            reviews: json(files, "reviews.json", &mut issues),
            seal: json(files, "seal.json", &mut issues),
        };
        for name in files.keys().filter(|name| Package::is_data(name)) {
            text(files, name, &mut issues);
        }
        let checksums = seal::checksums(files);
        let seal = seal::compare(&checksums, parsed.seal.as_ref());

        let Some(package) = assemble(folder, parsed, seal, checksums) else {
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

/// Packages of another version have other files and fields. A single message says so, because all
/// further messages would only confuse.
fn check_version(files: &FileMap) -> Option<Issue> {
    let header: Header = serde_json::from_slice(files.get("package.json")?).ok()?;
    let message = match header.format_version {
        FORMAT_VERSION => return None,
        newer if newer > FORMAT_VERSION => "This package needs a newer version of Primer.",
        _ => {
            "This package was made for an older version of Primer. Ask Claude to bring it up to date."
        }
    };
    Some(Issue::new(
        IssueCode::ManifestFormat,
        "package.json",
        message,
    ))
}

fn practice(files: &FileMap, issues: &mut Vec<Issue>) -> Option<Practice> {
    let source = text(files, "practice/practice.Rmd", issues);
    let tasks: Option<Tasks> = json(files, "practice/tasks.json", issues);
    let solutions = text(files, "practice/solutions.R", issues);
    let second_route = text(files, "practice/second_route.R", issues);
    let data: Option<DataFiles> = json(files, "practice/data.json", issues);
    Some(Practice::new(
        source?,
        tasks?,
        &solutions?,
        second_route?,
        data?,
    ))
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

fn assemble(
    folder: &Path,
    parsed: Parsed,
    seal: Seal,
    checksums: seal::Checksums,
) -> Option<Package> {
    Some(Package {
        folder: folder.to_owned(),
        files: None,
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
        practice: parsed.practice?,
        sheet: Sheet::parse(&parsed.sheet?),
        sheet_test: parsed.sheet_test?,
        verification: parsed.verification?,
        reviews: parsed.reviews,
        content: seal::content(&checksums),
        seal,
        checksums,
    })
}

/// Reads all files of the folder and reports files that do not belong there.
pub(super) fn read_files(folder: &Path, issues: &mut Vec<Issue>) -> FileMap {
    let mut files = FileMap::new();
    let mut total = 0;
    for directory in FOLDERS {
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
            if metadata.is_dir() && FOLDERS.contains(&name.as_str()) {
                continue;
            }
            if !metadata.is_file() || !belongs_to_format(&name) {
                issues.push(unexpected_file(&name));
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

fn unexpected_file(name: &str) -> Issue {
    Issue::new(
        IssueCode::UnexpectedFile,
        name,
        "This file is not part of the package format.",
    )
}

/// Whether a path belongs to the package format.
pub(crate) fn belongs_to_format(name: &str) -> bool {
    FILES.contains(&name)
        || matches!(name, "reviews.json" | "seal.json")
        || Package::is_figure(name)
        || Package::is_data(name)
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
    match strict::check(&text).and_then(|()| serde_json::from_str(&text)) {
        Ok(value) => Some(value),
        Err(error) => {
            // A message of the parser can quote the file, and the learner does not see what
            // reviewers have written.
            let message = if matches!(name, "reviews.json" | "verification.json") {
                "The record of the checks cannot be read.".to_owned()
            } else {
                error.to_string()
            };
            issues.push(Issue::new(IssueCode::InvalidJson, name, message));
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
    for id in claims_in(&package.tutor) {
        if !claims.contains(id.as_str()) {
            unknown(
                "tutor.md",
                format!("The text refers to the unknown statement {id}."),
            );
        }
    }
    check_sheet(package, &sources, &claims, &mut unknown);
    check_practice(package, &goals, &sources, &claims, &mut unknown);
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

/// Checks what the cheat sheet refers to.
fn check_sheet(
    package: &Package,
    sources: &BTreeSet<&str>,
    claims: &BTreeSet<&str>,
    unknown: &mut impl FnMut(&str, String),
) {
    const FILE: &str = "sheet.md";
    for id in package.sheet.summary().claims {
        if !claims.contains(id.as_str()) {
            unknown(
                FILE,
                format!("The text refers to the unknown statement {id}."),
            );
        }
    }
    for id in package
        .sheet
        .references()
        .filter(|id| !sources.contains(id))
    {
        unknown(
            FILE,
            format!("The references name the unknown source {id}."),
        );
    }
}

/// Checks what the parts of the practice refer to. Tasks, cells and solutions belong together.
fn check_practice(
    package: &Package,
    goals: &BTreeSet<&str>,
    sources: &BTreeSet<&str>,
    claims: &BTreeSet<&str>,
    unknown: &mut impl FnMut(&str, String),
) {
    const TASKS: &str = "practice/tasks.json";
    let practice = &package.practice;
    for id in practice
        .render()
        .1
        .claims
        .iter()
        .filter(|id| !claims.contains(id.as_str()))
    {
        unknown(
            "practice/practice.Rmd",
            format!("The text refers to the unknown statement {id}."),
        );
    }
    let cells: Vec<&str> = practice
        .worksheet
        .steps()
        .filter(|step| step.kind == StepKind::Task)
        .map(|step| step.label.as_str())
        .collect();
    let tasks: Vec<&str> = practice
        .tasks
        .tasks
        .iter()
        .map(|task| task.chunk.as_str())
        .collect();
    if cells != tasks {
        unknown(
            TASKS,
            format!(
                "The tasks ({}) have to match the tasks in practice.Rmd ({}).",
                tasks.join(", "),
                cells.join(", ")
            ),
        );
    }
    for task in &practice.tasks.tasks {
        if !goals.contains(task.goal.as_str()) {
            unknown(
                TASKS,
                format!("{} refers to the unknown goal {}.", task.chunk, task.goal),
            );
        }
        for claim in task
            .claims
            .iter()
            .filter(|claim| !claims.contains(claim.as_str()))
        {
            unknown(
                TASKS,
                format!("{} refers to the unknown statement {claim}.", task.chunk),
            );
        }
    }
    for file in &practice.data.files {
        if !sources.contains(file.source.as_str()) {
            unknown(
                "practice/data.json",
                format!(
                    "{} refers to the unknown source {}.",
                    file.file, file.source
                ),
            );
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
