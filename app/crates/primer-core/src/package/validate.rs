//! Rules for authors. The Python validator of the skill applies the same rules, and the shared
//! examples in `fixtures/` keep both in agreement.

use super::load::{FORMAT_VERSION, FileMap, read_files};
use super::missing::MissingSource;
use super::model::{
    Artifact, Basis, Check, ClaimKind, DataFile, IdentityStatus, Manifest, Perspective, Question,
    QuestionKind, QuestionSet, ReadDepth, ReviewCriterion, Reviews, Severity, Source, SourceKind,
    StepId, StepResult, Task,
};
use super::{Issue, IssueCode, Package, Seal, SheetField};
use crate::markdown::{
    Problem, Rendered, count_words, render_fragment, render_prompt, wrong_marks,
};
use crate::practice::code::{
    Allowed, draws_a_plot, is_refused_package, safety_problems, style_problems,
};
use crate::practice::{Practice, StepKind, has_blank, has_open_step, sections};
use jiff::civil::Date;
use regex::Regex;
use std::collections::BTreeSet;
use std::path::Path;
use std::sync::LazyLock;

static VERSION: LazyLock<Regex> =
    LazyLock::new(|| pattern(r"^(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)$"));
static DATE: LazyLock<Regex> = LazyLock::new(|| pattern(r"^\d{4}-\d{2}-\d{2}$"));
static DOI: LazyLock<Regex> = LazyLock::new(|| pattern(r"^10\.\d{4,9}/\S+$"));
static TOY_NETWORK: LazyLock<Regex> = LazyLock::new(|| {
    pattern(concat!(
        r"(?i)<script\b[^>]*\ssrc\s*=|<(?:link|iframe|object|embed|base)\b|@import\b|\bfetch\s*\(|",
        r"\bXMLHttpRequest\b|\bWebSocket\b|\bEventSource\b|\bimportScripts\b|\bimport\s*\(|\bsendBeacon\b|",
        r"RTCPeerConnection\b|\bWebTransport\b|",
        r#"<(?:img|audio|video|source)\b[^>]*\ssrc\s*=\s*["']?(?:https?:)?//|"#,
        r#"\burl\(\s*["']?(?:https?:)?//"#,
    ))
});
static TOY_MODEL: LazyLock<Regex> = LazyLock::new(|| {
    pattern(r#"(?s)<script\b[^>]*\bid\s*=\s*["']toy-model["'][^>]*>(.*?)</script>"#)
});

static UNFINISHED: LazyLock<Regex> = LazyLock::new(|| pattern(r"\bTODO\b[^\n]*"));
static NUMBER_IN_TEXT: LazyLock<Regex> = LazyLock::new(|| pattern(r"[0-9]+(?:\.[0-9]+)?"));
static R_PACKAGE: LazyLock<Regex> = LazyLock::new(|| pattern(r"^[A-Za-z][A-Za-z0-9.]*$"));
static OWN_FILE: LazyLock<Regex> = LazyLock::new(|| pattern(r#"(?m)^my_file <- "[^"\n]*"$"#));

/// Headings that the tutor briefing contains, in this order.
const BRIEFING_SECTIONS: [&str; 7] = [
    "## Misunderstandings",
    "## Other explanations",
    "## Toy example",
    "## Real-world example",
    "## Quiz",
    "## R practice",
    "## Limits",
];

fn pattern(source: &str) -> Regex {
    Regex::new(source).expect("the pattern is a constant and was tested")
}

/// How far a package has come.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum Stage {
    /// Review and seal may be missing.
    Draft,
    /// The seal may be missing.
    Reviewed,
    /// Complete.
    Sealed,
}

/// Checks a package folder against all rules. A package that waits for an important source counts as
/// a draft at every stage.
pub fn validate_folder(folder: &Path, stage: Stage) -> Vec<Issue> {
    let package = match Package::load(folder) {
        Ok(package) => package,
        Err(issues) => return issues,
    };
    // Reading problems were reported by `Package::load`, so they can be ignored here.
    let files = read_files(folder, &mut Vec::new());
    let mut report = Report::default();
    check_manifest(&package.manifest, &mut report);
    check_unfinished(&files, &mut report);
    check_texts(&package, &files, &mut report);
    check_sources(&package.sources, &mut report);
    check_claims(&package, &mut report);
    check_quiz(&package, &files, &mut report);
    report.issues.extend(check_safety(&package));
    check_toy(&package, &mut report);
    check_practice(&package, &files, &mut report);
    check_sheet(&package, &mut report);
    check_briefing(&package.tutor, &mut report);
    check_verification(&package, &mut report);
    let locked = check_missing_sources(&package, &mut report);
    if stage >= Stage::Reviewed && !locked {
        check_reviews(&package, &mut report);
    }
    if stage == Stage::Sealed && !locked {
        check_seal(&package.seal, &mut report);
    }
    report.issues
}

/// Problems with the independent review. The list is empty if the package has passed it.
pub(super) fn review_issues(package: &Package) -> Vec<Issue> {
    let mut report = Report::default();
    check_reviews(package, &mut report);
    report.issues
}

#[derive(Default)]
struct Report {
    issues: Vec<Issue>,
}

impl Report {
    fn add(&mut self, code: IssueCode, file: &str, message: impl Into<String>) {
        self.issues.push(Issue::new(code, file, message));
    }

    fn require(
        &mut self,
        condition: bool,
        code: IssueCode,
        file: &str,
        message: impl Into<String>,
    ) {
        if !condition {
            self.add(code, file, message);
        }
    }

    /// Checks that a text is present and not longer than `limit` characters.
    fn length(&mut self, file: &str, name: &str, text: &str, limit: usize) {
        let length = text.trim().chars().count();
        if length == 0 {
            self.add(IssueCode::TextLength, file, format!("{name} is empty."));
        } else if length > limit {
            self.add(
                IssueCode::TextLength,
                file,
                format!("{name} has {length} characters; the limit is {limit}."),
            );
        }
    }

    fn date(&mut self, file: &str, name: &str, text: &str) {
        let valid =
            DATE.is_match(text) && !text.starts_with("0000") && text.parse::<Date>().is_ok();
        self.require(
            valid,
            IssueCode::Date,
            file,
            format!("{name} is not a valid date: \"{text}\""),
        );
    }

    fn problems(&mut self, file: &str, name: &str, problems: &[Problem]) {
        for problem in problems {
            let place = if name.is_empty() {
                String::new()
            } else {
                format!("{name}: ")
            };
            self.add(problem.code, file, format!("{place}{}", problem.message));
        }
    }
}

fn check_manifest(manifest: &Manifest, report: &mut Report) {
    const FILE: &str = "package.json";
    report.require(
        manifest.format == "primer-package" && manifest.format_version == FORMAT_VERSION,
        IssueCode::ManifestFormat,
        FILE,
        format!("format must be \"primer-package\" and format_version must be {FORMAT_VERSION}."),
    );
    report.require(
        VERSION.is_match(&manifest.version),
        IssueCode::ManifestVersion,
        FILE,
        format!("\"{}\" is not a version such as 1.0.0.", manifest.version),
    );
    report.length(FILE, "title", &manifest.title, 80);
    report.length(FILE, "subtitle", &manifest.subtitle, 160);
    report.length(FILE, "field", &manifest.field, 80);
    report.length(FILE, "language", &manifest.language, 20);
    report.length(FILE, "learner.note", &manifest.learner.note, 300);
    report.date(FILE, "created", &manifest.created);

    let minutes = manifest.minutes;
    let each = [minutes.explainer, minutes.toy, minutes.case, minutes.quiz];
    report.require(
        (40..=120).contains(&minutes.first_session()) && each.iter().all(|&part| part > 0),
        IssueCode::Minutes,
        FILE,
        format!(
            "The parts from the explainer to the quiz take {} minutes; 40 to 120 are allowed.",
            minutes.first_session()
        ),
    );
    report.require(
        (15..=75).contains(&minutes.practice),
        IssueCode::Minutes,
        FILE,
        format!(
            "The practice takes {} minutes; 15 to 75 are allowed.",
            minutes.practice
        ),
    );
    report.require(
        (3..=5).contains(&manifest.goals.len()),
        IssueCode::Goals,
        FILE,
        format!(
            "Number of learning goals: {}. Three to five are allowed.",
            manifest.goals.len()
        ),
    );
    for goal in &manifest.goals {
        report.length(FILE, &format!("goal {}", goal.id), &goal.text, 240);
    }
    report.require(
        manifest.prerequisites.len() <= 6,
        IssueCode::Prerequisites,
        FILE,
        "At most six prerequisites are allowed.",
    );
    for prerequisite in &manifest.prerequisites {
        report.length(FILE, "prerequisite term", &prerequisite.term, 80);
        report.length(
            FILE,
            "prerequisite explanation",
            &prerequisite.explanation,
            400,
        );
    }
    report.require(
        !manifest.scope.includes.is_empty(),
        IssueCode::TextLength,
        FILE,
        "scope.includes is empty.",
    );
    for exclusion in &manifest.scope.excludes {
        report.length(FILE, "excluded topic", &exclusion.topic, 120);
        report.length(FILE, "reason for exclusion", &exclusion.reason, 300);
    }
    report.require(
        (2..=6).contains(&manifest.follow_ups.len()),
        IssueCode::FollowUps,
        FILE,
        format!(
            "Number of follow-up topics: {}. Two to six are allowed.",
            manifest.follow_ups.len()
        ),
    );
    for follow_up in &manifest.follow_ups {
        report.length(FILE, "follow-up title", &follow_up.title, 100);
        report.length(FILE, "follow-up reason", &follow_up.why, 300);
    }
    for point in &manifest.open_points {
        report.length(FILE, "open point", point, 600);
    }
}

/// The templates mark every place that needs content with TODO.
fn check_unfinished(files: &FileMap, report: &mut Report) {
    for (name, content) in files {
        let record = matches!(name.as_str(), "reviews.json" | "seal.json");
        if record || Package::is_figure(name) || Package::is_data(name) {
            continue;
        }
        let text = String::from_utf8_lossy(content);
        if let Some(found) = UNFINISHED.find(&text) {
            let start: String = found.as_str().chars().take(80).collect();
            report.add(
                IssueCode::Unfinished,
                name,
                format!("The file still contains a mark: {start}"),
            );
        }
    }
}

fn check_texts(package: &Package, files: &FileMap, report: &mut Report) {
    let same = |path: &str| path.to_owned();
    let explainer = package.render_explainer(&same);
    let case = package.render_case(&same);

    let mut check = |file: &str, document: &Rendered, main: (usize, usize), formal: usize| {
        report.problems(file, "", &document.problems);
        for image in document
            .images
            .iter()
            .filter(|image| !files.contains_key(image.as_str()))
        {
            report.add(
                IssueCode::Image,
                file,
                format!("The image {image} is missing."),
            );
        }
        let words = document.words;
        report.require(
            (main.0..=main.1).contains(&words.main) && words.formal <= formal,
            IssueCode::WordCount,
            file,
            format!(
                "{} words outside and {} inside formal blocks; allowed are {} to {} and at most {formal}.",
                words.main, words.formal, main.0, main.1
            ),
        );
    };
    check("explainer.md", &explainer, (900, 3000), 900);
    check("case.md", &case, (450, 1300), 900);
    // The part before the first heading comes first
    let motivation = explainer
        .html
        .split("<h2 ")
        .skip(1)
        .take(2)
        .find(|section| section.starts_with(r#"id="sec-motivation""#));
    report.require(
        motivation.is_some_and(|section| section.contains("data-claims=")),
        IssueCode::Motivation,
        "explainer.md",
        "The first or second section needs the identifier \"motivation\". It says why the topic matters and rests on at least one statement.",
    );
    report.require(
        explainer.skips >= 2,
        IssueCode::Skip,
        "explainer.md",
        format!(
            "Sections with a skip note: {}. At least two are needed, so that a learner who knows a part can pass it.",
            explainer.skips
        ),
    );
}

/// Whether an entry names somebody. References shorten long lists with "et al" on their own.
fn is_author(name: &str) -> bool {
    let name = name.trim().to_lowercase();
    !name.is_empty() && !name.starts_with("et al")
}

fn check_sources(sources: &[Source], report: &mut Report) {
    const FILE: &str = "sources.json";
    for source in sources {
        let id = &source.id;
        report.require(
            !source.authors.is_empty() && source.authors.iter().all(|name| is_author(name)),
            IssueCode::TextLength,
            FILE,
            format!("{id} needs all authors by name."),
        );
        report.length(FILE, &format!("title of {id}"), &source.title, 400);
        report.length(FILE, &format!("used_for of {id}"), &source.used_for, 400);
        let mut unconfirmed = |state: &str| {
            report.add(IssueCode::SourceIdentity, FILE, format!("{id} {state}."));
        };
        match source.identity.status {
            IdentityStatus::Confirmed => report.date(
                FILE,
                &format!("identity.checked of {id}"),
                &source.identity.checked,
            ),
            IdentityStatus::Open => unconfirmed("has not been confirmed yet"),
            IdentityStatus::Retracted => unconfirmed("was retracted"),
        }
        let doi = source.doi.as_deref();
        let url = source.url.as_deref();
        report.require(
            (doi.is_some() || url.is_some())
                && doi.is_none_or(|doi| DOI.is_match(doi))
                && url.is_none_or(|url| {
                    url.starts_with("https://") && !url.contains(char::is_whitespace)
                }),
            IssueCode::SourceAddress,
            FILE,
            format!(
                "{id} needs a DOI such as 10.1000/xyz or an address that starts with https://."
            ),
        );
    }
}

/// Reports important sources that are missing and returns whether there are any.
fn check_missing_sources(package: &Package, report: &mut Report) -> bool {
    const FILE: &str = "sources.json";
    for name in package.missing_kinds() {
        report.add(
            IssueCode::SourceMix,
            FILE,
            format!("The package has no {name} that was read."),
        );
    }
    let missing = package.missing_sources();
    for MissingSource { id, reasons, .. } in &missing {
        let reasons = reasons.join(" ");
        report.add(
            IssueCode::MissingFullText,
            FILE,
            format!("{id} is needed in full text. {reasons}"),
        );
    }
    !missing.is_empty()
}

/// Statements that are used in a part. The cheat sheet and the briefing only repeat them.
fn used_in_parts(package: &Package) -> BTreeSet<String> {
    let mut used: BTreeSet<String> = BTreeSet::new();
    let same = |path: &str| path.to_owned();
    used.extend(package.render_explainer(&same).claims);
    used.extend(package.render_case(&same).claims);
    used.extend(package.practice.render().1.claims);
    let tasks = package.practice.tasks.tasks.iter();
    used.extend(tasks.flat_map(|task| task.claims.iter().cloned()));
    let questions = package.questions.iter();
    used.extend(questions.flat_map(|question| question.claims.iter().cloned()));
    used
}

fn check_claims(package: &Package, report: &mut Report) {
    const FILE: &str = "claims.json";
    let used = used_in_parts(package);
    let questions = package.questions.iter();
    let answers: BTreeSet<&str> = questions
        .flat_map(|question| question.claims.iter().map(String::as_str))
        .collect();

    for claim in &package.claims {
        let id = &claim.id;
        report.length(FILE, &format!("text of {id}"), &claim.text, 500);
        report.date(FILE, &format!("checked of {id}"), &claim.checked);
        report.require(
            !claim.support.is_empty()
                && claim
                    .support
                    .iter()
                    .all(|support| !support.locator.trim().is_empty()),
            IssueCode::ClaimSupport,
            FILE,
            format!("{id} needs a source with an exact place."),
        );
        for support in &claim.support {
            if package
                .source(&support.source)
                .is_some_and(|source| source.read == ReadDepth::NotRead)
            {
                report.add(
                    IssueCode::UnreadSource,
                    FILE,
                    format!("{id} rests on {}, which was not read.", support.source),
                );
            }
        }
        report.require(
            claim.basis == Basis::Abstract
                || claim.support.iter().any(|support| {
                    package
                        .source(&support.source)
                        .is_some_and(|source| source.read.reached_the_text())
                }),
            IssueCode::UnreadSource,
            FILE,
            format!("{id} does not rest on an abstract according to its basis, but none of its sources was read in full text."),
        );
        report.require(
            claim.basis != Basis::Computed
                || claim
                    .note
                    .as_deref()
                    .is_some_and(|note| !note.trim().is_empty()),
            IssueCode::ComputedNote,
            FILE,
            format!("{id} is a calculated value and needs a note on the calculation."),
        );
        report.require(
            used.contains(id),
            IssueCode::UnusedClaim,
            FILE,
            format!("{id} is not used in any part."),
        );
        let central = matches!(claim.kind, ClaimKind::Definition | ClaimKind::Position)
            || answers.contains(id.as_str());
        let supported = claim.support.iter().any(|support| {
            package
                .source(&support.source)
                .is_some_and(|source| source.key)
        });
        report.require(
            !central || supported,
            IssueCode::SourceKey,
            FILE,
            format!("{id} is a definition, a position or part of an answer key, so at least one of its sources has to be marked as important (key)."),
        );
    }

    let positions: Vec<BTreeSet<&str>> = package
        .claims
        .iter()
        .filter(|claim| claim.kind == ClaimKind::Position)
        .map(|claim| {
            claim
                .support
                .iter()
                .map(|support| support.source.as_str())
                .collect()
        })
        .collect();
    let opposed = positions.iter().enumerate().any(|(index, first)| {
        positions[index + 1..]
            .iter()
            .any(|second| first.is_disjoint(second))
    });
    report.require(
        positions.is_empty() || opposed,
        IssueCode::PositionPair,
        FILE,
        "A disputed position needs at least one other position that rests on different sources.",
    );
}

/// A number in a text that shows the value with at least this many digits.
fn gives_away(text: &str, value: f64, digits: usize) -> Option<String> {
    let text = text.replace(',', "");
    NUMBER_IN_TEXT
        .find_iter(&text)
        .map(|found| found.as_str())
        .find(|number| {
            let decimals = number.split_once('.').map_or(0, |(_, rest)| rest.len());
            let factor = 10_f64.powi(i32::try_from(decimals).unwrap_or(0));
            let rounded = format!("{:.0}", (value.abs() * factor + 0.5).floor());
            let shown = number.replace('.', "");
            let shown = shown.trim_start_matches('0');
            shown.len() >= digits && shown == rounded
        })
        .map(str::to_owned)
}

/// The learner and the tutor can read every statement, so none may contain a result to be found.
fn check_answers(package: &Package, report: &mut Report) {
    let mut check = |place: &str, value: f64, named: &[String], everywhere: bool| {
        for claim in &package.claims {
            let own = named.contains(&claim.id);
            if !own && !everywhere {
                continue;
            }
            if let Some(found) = gives_away(&claim.text, value, if own { 2 } else { 3 }) {
                report.add(
                    IssueCode::ClaimAnswer,
                    "claims.json",
                    format!(
                        "{} contains {found}, the answer to {place}. Leave the number out.",
                        claim.id
                    ),
                );
            }
        }
    };
    for question in &package.questions {
        if let Some(answer) = question.answer {
            check(&question.id, answer, &question.claims, false);
        }
    }
    for task in &package.practice.tasks.tasks {
        for result in &task.checks {
            let place = format!("{}, {}", task.chunk, result.label);
            check(&place, result.expected, &task.claims, true);
        }
    }
}

fn check_quiz(package: &Package, files: &FileMap, report: &mut Report) {
    const FILE: &str = "quiz.json";
    let count = |set: QuestionSet, kind: Option<QuestionKind>| {
        package
            .questions
            .iter()
            .filter(|question| question.set == set && kind.is_none_or(|kind| question.kind == kind))
            .count()
    };
    let core = count(QuestionSet::Core, None);
    let refresh = count(QuestionSet::Refresh, None);
    let choice = count(QuestionSet::Core, Some(QuestionKind::Choice));
    let number = count(QuestionSet::Core, Some(QuestionKind::Number));
    let text = count(QuestionSet::Core, Some(QuestionKind::Text));
    report.require(
        (8..=12).contains(&core) && (4..=6).contains(&refresh) && choice >= 3 && number >= 2 && text >= 2,
        IssueCode::QuestionMix,
        FILE,
        format!(
            "Found {core} core questions ({choice} choice, {number} number, {text} text) and {refresh} for refreshers. Needed: 8 to 12 (at least 3, 2, 2) and 4 to 6."
        ),
    );
    for goal in &package.manifest.goals {
        let tested = |set: QuestionSet| {
            package
                .questions
                .iter()
                .filter(|question| question.set == set && question.goal == goal.id)
                .count()
        };
        report.require(
            tested(QuestionSet::Core) >= 2 && tested(QuestionSet::Refresh) >= 1,
            IssueCode::GoalCoverage,
            FILE,
            format!(
                "{} needs at least two core questions and one for refreshers.",
                goal.id
            ),
        );
    }
    for question in &package.questions {
        let name = format!("{} prompt", question.id);
        let prompt = render_prompt(&question.prompt, &|path| path.to_owned());
        report.length(FILE, &name, &question.prompt, 1500);
        report.problems(FILE, &name, &prompt.problems);
        for image in &prompt.images {
            report.require(
                files.contains_key(image),
                IssueCode::Image,
                FILE,
                format!("{name}: The image {image} is missing."),
            );
        }
        check_question(question, report);
    }
    check_answers(package, report);
}

fn check_question(question: &Question, report: &mut Report) {
    const FILE: &str = "quiz.json";
    let id = &question.id;
    let mut texts: Vec<(String, &str)> = vec![(format!("{id} explanation"), &question.explanation)];
    for hint in &question.hints {
        texts.push((format!("{id} hint"), hint));
    }
    report.require(
        (1..=3).contains(&question.hints.len()),
        IssueCode::Hints,
        FILE,
        format!("{id} needs one to three hints."),
    );
    report.require(
        !question.claims.is_empty(),
        IssueCode::ClaimSupport,
        FILE,
        format!("{id} names no statement that supports its answer key."),
    );

    if let Some(options) = &question.options {
        let ordered = options
            .iter()
            .zip('a'..='z')
            .all(|(option, letter)| option.id == letter.to_string());
        let correct = options.iter().filter(|option| option.correct).count();
        report.require(
            (3..=5).contains(&options.len()) && ordered && correct == 1,
            IssueCode::ChoiceOptions,
            FILE,
            format!("{id} needs three to five options with the ids a, b, c and so on, exactly one of them correct."),
        );
        for option in options {
            texts.push((format!("{id} option {}", option.id), &option.text));
            texts.push((format!("{id} feedback {}", option.id), &option.feedback));
        }
    }
    if let (Some(answer), Some(tolerance), Some(decimals)) =
        (question.answer, question.tolerance, question.decimals)
    {
        let factor = 10_f64.powi(i32::from(decimals));
        let rounded = (answer * factor).round() / factor;
        // The small margin absorbs binary rounding, for example 0.15 against 0.1500000001.
        let margin = tolerance * 1e-9;
        report.require(
            answer.is_finite()
                && tolerance > 0.0
                && decimals <= 6
                && (rounded - answer).abs() <= tolerance + margin,
            IssueCode::NumberAnswer,
            FILE,
            format!("{id}: the tolerance has to accept the answer rounded to {decimals} decimals."),
        );
        for slip in question.slips.iter().flatten() {
            report.require(
                (slip.value - answer).abs() > tolerance,
                IssueCode::NumberAnswer,
                FILE,
                format!(
                    "{id}: the typical error {} would be marked as correct.",
                    slip.value
                ),
            );
            texts.push((format!("{id} feedback on {}", slip.value), &slip.feedback));
        }
    }
    if let Some(rubric) = &question.rubric {
        let ordered = rubric
            .iter()
            .enumerate()
            .all(|(index, criterion)| criterion.id == format!("r{}", index + 1));
        report.require(
            (2..=4).contains(&rubric.len())
                && ordered
                && rubric.iter().all(|criterion| matches!(criterion.points, 1 | 2)),
            IssueCode::Rubric,
            FILE,
            format!("{id} needs two to four criteria with the ids r1, r2 and so on, each worth 1 or 2 points."),
        );
        for criterion in rubric {
            texts.push((
                format!("{id} criterion {}", criterion.id),
                &criterion.criterion,
            ));
        }
    }
    if let Some(model_answer) = &question.model_answer {
        texts.push((format!("{id} model answer"), model_answer));
    }
    for (name, text) in texts {
        report.length(FILE, &name, text, 1500);
        report.problems(FILE, &name, &render_fragment(text).problems);
    }
}

fn check_toy(package: &Package, report: &mut Report) {
    const PAGE: &str = "toy/index.html";
    let model = TOY_MODEL
        .captures(&package.toy_page)
        .map(|found| found[1].to_owned())
        .unwrap_or_default();
    report.require(
        model.contains("globalThis.toyModel") && package.toy_page.contains("primer-toy"),
        IssueCode::ToyModel,
        PAGE,
        "The page needs a script with the id toy-model that sets globalThis.toyModel, and it has to report its state with the source \"primer-toy\".",
    );
    report.require(
        package.toy_script.contains("library(data.table)")
            && package.toy_script.contains("results"),
        IssueCode::ToyModel,
        "toy/toy.R",
        "The script has to load data.table and create the table results.",
    );

    let reference = &package.reference;
    let names = |index: usize| {
        reference
            .cases
            .get(index)
            .map(|case| case.values.keys().collect::<Vec<_>>())
    };
    report.require(
        reference.tolerance > 0.0
            && reference.cases.iter().any(|case| case.case == "default")
            && reference.cases.iter().all(|case| !case.values.is_empty())
            && (0..reference.cases.len()).all(|index| names(index) == names(0)),
        IssueCode::ReferenceCases,
        "toy/reference.json",
        "A tolerance above zero and a case named default are needed, and all cases must have the same values.",
    );
}

/// Document of the practice.
const WORKSHEET: &str = "practice/practice.Rmd";

fn check_practice(package: &Package, files: &FileMap, report: &mut Report) {
    let practice = &package.practice;
    check_worksheet(practice, report);
    check_practice_code(practice, report);
    for (file, place, text, _) in code_of(package) {
        for problem in style_problems(text) {
            report.add(IssueCode::PracticeCode, file, format!("{place}: {problem}"));
        }
    }
    for task in &practice.tasks.tasks {
        check_task(task, report);
    }
    let labels = |entries: &[(String, String)]| -> Vec<String> {
        entries.iter().map(|(label, _)| label.clone()).collect()
    };
    let chunks: Vec<String> = practice
        .tasks
        .tasks
        .iter()
        .map(|task| task.chunk.clone())
        .collect();
    report.require(
        labels(&practice.solutions) == chunks
            && practice.solutions.iter().all(|(_, code)| !code.is_empty() && !has_blank(code)),
        IssueCode::PracticeSolution,
        "practice/solutions.R",
        "One complete solution is needed under \"## ---- label ----\" for each task, in the order of the tasks.",
    );
    report.require(
        practice.second_route.contains("library(data.table)")
            && practice.second_route.contains("results"),
        IssueCode::PracticeSolution,
        "practice/second_route.R",
        "The script has to load data.table and create the table results.",
    );
    check_data(package, files, report);
}

/// Texts of the practice, and the kinds of steps in it.
fn check_worksheet(practice: &Practice, report: &mut Report) {
    let (_, text) = practice.render();
    report.problems(WORKSHEET, "", &practice.problems);
    report.problems(WORKSHEET, "", &text.problems);
    if !practice.worksheet.title.is_empty() {
        // A missing title is reported as a problem of the header.
        report.length(WORKSHEET, "title", &practice.worksheet.title, 120);
    }
    report.require(
        (350..=2000).contains(&text.words.main),
        IssueCode::WordCount,
        WORKSHEET,
        format!(
            "{} words outside the code; allowed are 350 to 2000.",
            text.words.main
        ),
    );

    let steps: Vec<_> = practice.worksheet.steps().collect();
    let count = |kind| steps.iter().filter(|step| step.kind == kind).count();
    let last_is_own = steps
        .last()
        .is_some_and(|step| step.kind == StepKind::OwnData);
    report.require(
        count(StepKind::Worked) >= 3
            && (2..=5).contains(&count(StepKind::Task))
            && count(StepKind::OwnData) == 1
            && last_is_own,
        IssueCode::PracticeMix,
        WORKSHEET,
        format!(
            "Found {} worked steps, {} tasks and {} steps for own data. Needed: at least 3, 2 to 5, and one at the end.",
            count(StepKind::Worked),
            count(StepKind::Task),
            count(StepKind::OwnData)
        ),
    );
    report.require(
        steps
            .iter()
            .any(|step| step.kind == StepKind::Task && has_open_step(&step.code)),
        IssueCode::PracticeMix,
        WORKSHEET,
        "One task leaves a whole step to the learner: a line with nothing but ____ stands for code without a template.",
    );
}

/// Code that is meant for the learner's R: file, place and text. The last value says whether the
/// learner names the data file.
fn code_of(package: &Package) -> Vec<(&'static str, String, &str, bool)> {
    let practice = &package.practice;
    let mut code: Vec<_> = practice
        .worksheet
        .steps()
        .map(|step| {
            let own_data = step.kind == StepKind::OwnData;
            (WORKSHEET, step.label.clone(), step.code.as_str(), own_data)
        })
        .collect();
    for (label, solution) in &practice.solutions {
        code.push(("practice/solutions.R", label.clone(), solution, false));
    }
    code.push((
        "practice/second_route.R",
        "script".to_owned(),
        &practice.second_route,
        false,
    ));
    code.push((SHEET_TEST, "script".to_owned(), &package.sheet_test, false));
    // A missing block is a problem of the cheat sheet
    if let Some(lines) = package.sheet.code() {
        code.push((SHEET, "In R".to_owned(), lines, false));
    }
    code
}

/// Rules for everything that runs on the learner's computer. The program applies them as well, so a
/// package that breaks one stays closed.
pub(super) fn check_safety(package: &Package) -> Vec<Issue> {
    let mut report = Report::default();
    if let Some(found) = TOY_NETWORK.find(&package.toy_page) {
        report.add(
            IssueCode::ToyNetwork,
            "toy/index.html",
            format!(
                "The page must not load anything: \"{}\"",
                found.as_str().trim()
            ),
        );
    }
    let packages = &package.practice.tasks.packages;
    for name in packages.iter().filter(|name| is_refused_package(name)) {
        report.add(
            IssueCode::PracticeCode,
            "practice/tasks.json",
            format!("The package {name} reaches beyond R."),
        );
    }
    let data = package.practice.data.files.iter();
    let files: Vec<String> = data.map(|file| file.file.clone()).collect();
    let mut check = |file: &str, place: &str, text: &str, files: Option<&[String]>| {
        for problem in safety_problems(text, Allowed { packages, files }) {
            report.add(IssueCode::PracticeCode, file, format!("{place}: {problem}"));
        }
    };
    for (file, place, text, own_data) in code_of(package) {
        check(file, &place, text, (!own_data).then_some(files.as_slice()));
    }
    check("toy/toy.R", "script", &package.toy_script, Some(&[]));
    for task in &package.practice.tasks.tasks {
        for result in &task.checks {
            let place = format!("{}, {}", task.chunk, result.label);
            check("practice/tasks.json", &place, &result.value, Some(&[]));
        }
    }
    report.issues
}

/// Rules that make the code of the practice readable.
fn check_practice_code(practice: &Practice, report: &mut Report) {
    let packages = &practice.tasks.packages;
    report.require(
        packages.iter().any(|name| name == "data.table")
            && packages.iter().all(|name| R_PACKAGE.is_match(name)),
        IssueCode::PracticeTask,
        "practice/tasks.json",
        "packages lists names of packages on CRAN, data.table among them.",
    );
    for step in practice.worksheet.steps() {
        report.require(
            has_blank(&step.code) == (step.kind == StepKind::Task),
            IssueCode::PracticeTask,
            WORKSHEET,
            format!(
                "{}: tasks contain blanks (____), all other steps are complete.",
                step.label
            ),
        );
        report.require(
            !step.alt.trim().is_empty() || !draws_a_plot(&step.code),
            IssueCode::PracticeChunk,
            WORKSHEET,
            format!(
                "{}: a plot needs a description (fig.alt) for people who cannot see it.",
                step.label
            ),
        );
        report.require(
            step.kind != StepKind::OwnData || OWN_FILE.is_match(&step.code),
            IssueCode::PracticeChunk,
            WORKSHEET,
            format!(
                "{}: the step for own data needs the line my_file <- \"path\".",
                step.label
            ),
        );
    }
}

fn check_task(task: &Task, report: &mut Report) {
    const FILE: &str = "practice/tasks.json";
    let name = &task.chunk;
    report.length(FILE, &format!("title of {name}"), &task.title, 80);
    report.require(
        (1..=3).contains(&task.hints.len()),
        IssueCode::Hints,
        FILE,
        format!("{name} needs one to three hints."),
    );
    report.require(
        (1..=4).contains(&task.checks.len()),
        IssueCode::PracticeCheck,
        FILE,
        format!("{name} needs one to four checks."),
    );
    let mut texts: Vec<(String, &str)> =
        vec![(format!("explanation of {name}"), &task.explanation)];
    texts.extend(
        task.hints
            .iter()
            .map(|hint| (format!("hint of {name}"), hint.as_str())),
    );
    for check in &task.checks {
        check_check(name, check, report);
        let slips = check.slips.iter().flatten();
        texts.extend(slips.map(|slip| {
            (
                format!("feedback of {name} on {}", slip.value),
                slip.feedback.as_str(),
            )
        }));
    }
    for (name, text) in texts {
        report.length(FILE, &name, text, 1500);
        report.problems(FILE, &name, &render_fragment(text).problems);
    }
}

fn check_check(task: &str, check: &Check, report: &mut Report) {
    const FILE: &str = "practice/tasks.json";
    let name = format!("{task}, {}", check.label);
    report.length(
        FILE,
        &format!("label of a check of {task}"),
        &check.label,
        60,
    );
    report.length(FILE, &format!("needs of {name}"), &check.needs, 200);
    report.length(FILE, &format!("value of {name}"), &check.value, 300);
    report.require(
        !check.value.contains('\n') && check.expected.is_finite() && check.tolerance > 0.0,
        IssueCode::PracticeCheck,
        FILE,
        format!(
            "{name}: the expression has to fit in one line, and the tolerance has to be above zero."
        ),
    );
    for slip in check.slips.iter().flatten() {
        report.require(
            (slip.value - check.expected).abs() > 2.0 * check.tolerance,
            IssueCode::PracticeCheck,
            FILE,
            format!(
                "{name}: the typical error {} is too close to the expected value.",
                slip.value
            ),
        );
    }
}

fn check_data(package: &Package, files: &FileMap, report: &mut Report) {
    const FILE: &str = "practice/data.json";
    let described = &package.practice.data.files;
    let present: BTreeSet<&str> = files
        .keys()
        .filter_map(|name| {
            name.strip_prefix("practice/")
                .filter(|_| Package::is_data(name))
        })
        .collect();
    let named: BTreeSet<&str> = described.iter().map(|file| file.file.as_str()).collect();
    report.require(
        !named.is_empty() && named == present && named.len() == described.len(),
        IssueCode::PracticeData,
        FILE,
        "Every file in practice/data/ needs exactly one entry, and at least one file is needed.",
    );
    for file in described {
        check_data_file(
            package,
            file,
            files.get(&format!("practice/{}", file.file)),
            report,
        );
    }
}

fn check_data_file(
    package: &Package,
    file: &DataFile,
    content: Option<&Vec<u8>>,
    report: &mut Report,
) {
    const FILE: &str = "practice/data.json";
    let name = &file.file;
    report.length(FILE, &format!("title of {name}"), &file.title, 200);
    report.length(FILE, &format!("licence of {name}"), &file.licence, 300);
    report.length(
        FILE,
        &format!("preparation of {name}"),
        &file.preparation,
        1500,
    );
    report.date(FILE, &format!("retrieved of {name}"), &file.retrieved);
    for variable in &file.variables {
        report.length(
            FILE,
            &format!("description of {}", variable.name),
            &variable.description,
            300,
        );
    }
    report.require(
        package.source(&file.source).is_some_and(|source| {
            source.kind == SourceKind::Data && source.open && source.read != ReadDepth::NotRead
        }),
        IssueCode::PracticeData,
        FILE,
        format!("{name} needs an open source of the type data whose documentation was read."),
    );
    let Some(text) = content.and_then(|content| std::str::from_utf8(content).ok()) else {
        return;
    };
    let mut lines = text.lines();
    let header: Vec<&str> = lines
        .next()
        .unwrap_or("")
        .split(',')
        .map(|column| column.trim_matches('"'))
        .collect();
    let rows = lines.filter(|line| !line.is_empty()).count();
    report.require(
        header
            .iter()
            .copied()
            .eq(file.variables.iter().map(|variable| variable.name.as_str()))
            && rows == file.rows,
        IssueCode::PracticeData,
        FILE,
        format!(
            "{name} has {rows} rows and the columns {}. The entry has to state the same.",
            header.join(", ")
        ),
    );
}

/// Section for the cheat sheet, and the test of its R lines.
const SHEET: &str = "sheet.md";
const SHEET_TEST: &str = "practice/sheet_test.R";

/// Largest number of R lines on a cheat sheet, and their longest length in characters.
const SHEET_LINES: usize = 24;
const SHEET_LINE_LENGTH: usize = 80;

fn check_sheet(package: &Package, report: &mut Report) {
    let sheet = &package.sheet;
    let headings = SheetField::ORDER.map(SheetField::heading);
    report.require(
        sheet
            .sections
            .iter()
            .map(|(heading, _)| heading.as_str())
            .eq(headings)
            && !sheet.stray,
        IssueCode::Sheet,
        SHEET,
        format!(
            "The cheat sheet needs the headings {} in this order and no text before them.",
            headings.join(", ")
        ),
    );
    for (heading, text) in &sheet.sections {
        if let Some(field) = SheetField::ORDER
            .iter()
            .find(|field| field.heading() == heading)
        {
            report.length(SHEET, heading, text, field.limit());
        }
    }
    let text = sheet.summary();
    report.problems(SHEET, "", &text.problems);
    report.require(
        (120..=450).contains(&text.words.main),
        IssueCode::WordCount,
        SHEET,
        format!(
            "{} words outside code and references; allowed are 120 to 450.",
            text.words.main
        ),
    );
    let used = used_in_parts(package);
    let mut only_here = text.claims.clone();
    only_here.retain(|id| !used.contains(id));
    report.require(
        !text.claims.is_empty() && only_here.is_empty(),
        IssueCode::Sheet,
        SHEET,
        format!(
            "The cheat sheet needs at least one supported passage, and it repeats what another part teaches. Only here: {}",
            if only_here.is_empty() { "none".to_owned() } else { only_here.join(", ") }
        ),
    );
    check_sheet_fields(package, report);
}

/// Rules for the fields that are more than a text, and for the test of the R lines.
fn check_sheet_fields(package: &Package, report: &mut Report) {
    let sheet = &package.sheet;
    report.require(
        sheet.code().is_some_and(|code| {
            code.split('\n').count() <= SHEET_LINES
                && code
                    .split('\n')
                    .all(|line| line.chars().count() <= SHEET_LINE_LENGTH)
        }),
        IssueCode::Sheet,
        SHEET,
        format!(
            "In R holds one code block with the language r, at most {SHEET_LINES} lines of {SHEET_LINE_LENGTH} characters."
        ),
    );
    let entries = sheet
        .text(SheetField::Mistakes)
        .split('\n')
        .filter(|line| line.starts_with("- "))
        .count();
    report.require(
        (2..=5).contains(&entries),
        IssueCode::Sheet,
        SHEET,
        "Typical mistakes is a list with two to five entries.",
    );
    let references: Vec<&str> = sheet.references().collect();
    let different: BTreeSet<&str> = references.iter().copied().collect();
    report.require(
        (1..=4).contains(&references.len())
            && different.len() == references.len()
            && references.iter().all(|id| {
                package
                    .source(id)
                    .is_some_and(|source| source.read != ReadDepth::NotRead)
            }),
        IssueCode::Sheet,
        SHEET,
        "References names one to four different sources that were read.",
    );
    let test = sections(&package.sheet_test);
    report.require(
        test.iter().map(|(label, _)| label.as_str()).eq(["before", "after"])
            && test
                .last()
                .is_some_and(|(_, code)| code.contains("data.table(") && code.contains("results")),
        IssueCode::Sheet,
        SHEET_TEST,
        "The script needs the sections \"## ---- before ----\" and \"## ---- after ----\". The second one creates the table results.",
    );
}

/// Longest text of a reviewer, in characters.
const REVIEW_TEXT: usize = 5000;

fn check_reviews(package: &Package, report: &mut Report) {
    const FILE: &str = "reviews.json";
    let Some(reviews) = &package.reviews else {
        report.add(
            IssueCode::ReviewReviewer,
            FILE,
            "The independent review is missing.",
        );
        return;
    };
    report.require(
        reviews
            .reviewers
            .iter()
            .map(|reviewer| reviewer.id)
            .eq(Perspective::ALL),
        IssueCode::ReviewReviewer,
        FILE,
        "Three reviewers are needed in this order: learner, teaching, method.",
    );
    for reviewer in &reviews.reviewers {
        let name = format!("{:?}", reviewer.id).to_lowercase();
        report.date(FILE, "completed", &reviewer.completed);
        report.length(
            FILE,
            &format!("approach ({name})"),
            &reviewer.approach,
            REVIEW_TEXT,
        );
        report.length(
            FILE,
            &format!("verdict ({name})"),
            &reviewer.verdict,
            REVIEW_TEXT,
        );
        report.require(
            reviewer.independent && reviewer.approved,
            IssueCode::ReviewReviewer,
            FILE,
            format!("The reviewer \"{name}\" has to be independent and to approve the package."),
        );
        report.require(
            reviewer.content == package.content,
            IssueCode::ReviewOutdated,
            FILE,
            format!(
                "The content has changed since the reviewer \"{name}\" judged it. Its checksum is {}.",
                package.content
            ),
        );
    }

    for artifact in Artifact::ALL {
        for criterion in ReviewCriterion::ALL {
            check_ratings(reviews, artifact, criterion, report);
        }
    }

    for (index, finding) in reviews.findings.iter().enumerate() {
        let id = &finding.id;
        report.length(
            FILE,
            &format!("text of {id}"),
            &finding.finding,
            REVIEW_TEXT,
        );
        report.require(
            *id == format!("F{}", index + 1)
                && finding.criterion.reviewer() == finding.reviewer
                && (finding.settled || finding.severity == Severity::Minor),
            IssueCode::ReviewFinding,
            FILE,
            format!("{id}: findings are numbered F1, F2 and so on and name a criterion of their reviewer. For a release, the reviewer has settled every serious finding."),
        );
    }
}

fn check_ratings(
    reviews: &Reviews,
    artifact: Artifact,
    criterion: ReviewCriterion,
    report: &mut Report,
) {
    const FILE: &str = "reviews.json";
    let ratings: Vec<_> = reviews
        .ratings
        .iter()
        .filter(|rating| rating.artifact == artifact && rating.criterion == criterion)
        .collect();
    let expected = usize::from(criterion.applies_to(artifact));
    report.require(
        ratings.len() == expected,
        IssueCode::ReviewRating,
        FILE,
        format!(
            "Found {} ratings of {criterion:?} for {artifact:?}, but {expected} are needed.",
            ratings.len()
        ),
    );
    let required = criterion.required_rating();
    for rating in ratings {
        report.length(FILE, "reason of a rating", &rating.reason, REVIEW_TEXT);
        report.require(
            (required..=4).contains(&rating.rating),
            IssueCode::ReviewRating,
            FILE,
            format!(
                "{criterion:?} of {artifact:?} is rated {}; a release needs at least {required} of 4.",
                rating.rating
            ),
        );
    }
}

fn check_briefing(text: &str, report: &mut Report) {
    for mark in wrong_marks(text) {
        report.add(
            IssueCode::Passage,
            "tutor.md",
            format!("{mark} names no statement. Write identifiers such as {{C3}} or {{C3 C7}}."),
        );
    }
    let headings: Vec<&str> = text
        .lines()
        .map(str::trim_end)
        .filter(|line| line.starts_with("## "))
        .collect();
    let words = count_words(text);
    report.require(
        headings == BRIEFING_SECTIONS && (350..=1800).contains(&words),
        IssueCode::TutorBriefing,
        "tutor.md",
        format!(
            "The briefing needs the sections {} in this order and 350 to 1800 words; it has {words}.",
            BRIEFING_SECTIONS.map(|section| section.trim_start_matches("## ")).join(", ")
        ),
    );
}

fn check_verification(package: &Package, report: &mut Report) {
    const FILE: &str = "verification.json";
    let verification = &package.verification;
    report.date(FILE, "completed", &verification.completed);
    report.require(
        verification.steps.iter().map(|step| step.id).eq(StepId::ORDER)
            && verification.steps.iter().all(|step| {
                step.result != StepResult::Open && !step.details.trim().is_empty()
            }),
        IssueCode::VerificationSteps,
        FILE,
        "The steps identity, support, numbers, quiz and structure are needed in this order, each passed and with details.",
    );
}

fn check_seal(seal: &Seal, report: &mut Report) {
    const FILE: &str = "seal.json";
    let (sealed, differences) = match seal {
        Seal::Missing => {
            report.add(IssueCode::SealMissing, FILE, "The package is not sealed.");
            return;
        }
        Seal::Intact { sealed } => (sealed, &[][..]),
        Seal::Changed {
            sealed,
            differences,
        } => (sealed, &differences[..]),
    };
    report.date(FILE, "sealed", sealed);
    for difference in differences {
        report.add(IssueCode::SealMismatch, FILE, format!("{difference}."));
    }
}
