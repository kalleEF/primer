//! Rules for authors. The Python validator of the skill applies the same rules, and the shared
//! examples in `fixtures/` keep both in agreement.

use super::load::read_files;
use super::model::{
    Basis, ClaimKind, Manifest, Question, QuestionKind, QuestionSet, ReadDepth, Source, SourceKind,
    StepId,
};
use super::{Issue, IssueCode, Package, Seal};
use crate::markdown::{Problem, Rendered, count_words, render_fragment};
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
        r#"<(?:img|audio|video|source)\b[^>]*\ssrc\s*=\s*["']?(?:https?:)?//|"#,
        r#"\burl\(\s*["']?(?:https?:)?//"#,
    ))
});
static TOY_MODEL: LazyLock<Regex> = LazyLock::new(|| {
    pattern(r#"(?s)<script\b[^>]*\bid\s*=\s*["']toy-model["'][^>]*>(.*?)</script>"#)
});

/// Headings that the tutor briefing contains, in this order.
const BRIEFING_SECTIONS: [&str; 4] = [
    "## Misunderstandings",
    "## Other explanations",
    "## Toy example",
    "## Limits",
];

fn pattern(source: &str) -> Regex {
    Regex::new(source).expect("the pattern is a constant and was tested")
}

/// Checks a package folder against all rules. `with_seal` also compares the checksums.
pub fn validate_folder(folder: &Path, with_seal: bool) -> Vec<Issue> {
    let package = match Package::load(folder) {
        Ok(package) => package,
        Err(issues) => return issues,
    };
    let mut report = Report::default();
    check_manifest(&package.manifest, &mut report);
    check_texts(&package, folder, &mut report);
    check_sources(&package.sources, &mut report);
    check_claims(&package, &mut report);
    check_quiz(&package, &mut report);
    check_toy(&package, &mut report);
    check_briefing(&package.tutor, &mut report);
    check_verification(&package, &mut report);
    if with_seal {
        check_seal(&package.seal, &mut report);
    }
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
        let valid = DATE.is_match(text) && text.parse::<Date>().is_ok();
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
        manifest.format == "primer-package" && manifest.format_version == 1,
        IssueCode::ManifestFormat,
        FILE,
        "format must be \"primer-package\" and format_version must be 1.",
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
        (40..=80).contains(&minutes.total()) && each.iter().all(|&part| part > 0),
        IssueCode::Minutes,
        FILE,
        format!(
            "The parts take {} minutes; 40 to 80 are allowed.",
            minutes.total()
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
}

fn check_texts(package: &Package, folder: &Path, report: &mut Report) {
    // Reading problems were reported by `Package::load`, so they can be ignored here.
    let files = read_files(folder, &mut Vec::new());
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
    check("explainer.md", &explainer, (900, 1800), 700);
    check("case.md", &case, (450, 1100), 700);
}

fn check_sources(sources: &[Source], report: &mut Report) {
    const FILE: &str = "sources.json";
    for source in sources {
        let id = &source.id;
        report.require(
            !source.authors.is_empty()
                && source
                    .authors
                    .iter()
                    .all(|author| !author.trim().is_empty()),
            IssueCode::TextLength,
            FILE,
            format!("{id} has no authors."),
        );
        report.length(FILE, &format!("title of {id}"), &source.title, 400);
        report.length(FILE, &format!("used_for of {id}"), &source.used_for, 400);
        report.date(
            FILE,
            &format!("identity.checked of {id}"),
            &source.identity.checked,
        );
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
    let read = |kinds: &[SourceKind]| {
        sources
            .iter()
            .any(|source| source.read != ReadDepth::NotRead && kinds.contains(&source.kind))
    };
    for (kinds, name) in [
        (
            &[SourceKind::Textbook, SourceKind::Handbook][..],
            "textbook or handbook",
        ),
        (&[SourceKind::Methods][..], "methods paper"),
        (
            &[SourceKind::Teaching, SourceKind::Software][..],
            "teaching resource or software documentation",
        ),
        (
            &[SourceKind::Application, SourceKind::Policy][..],
            "application or policy document",
        ),
    ] {
        report.require(
            read(kinds),
            IssueCode::SourceMix,
            FILE,
            format!("The package has no {name} that was read."),
        );
    }
}

fn check_claims(package: &Package, report: &mut Report) {
    const FILE: &str = "claims.json";
    let mut used: BTreeSet<String> = BTreeSet::new();
    let same = |path: &str| path.to_owned();
    used.extend(package.render_explainer(&same).claims);
    used.extend(package.render_case(&same).claims);
    used.extend(
        package
            .questions
            .iter()
            .flat_map(|question| question.claims.iter().cloned()),
    );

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

fn check_quiz(package: &Package, report: &mut Report) {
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
        check_question(question, report);
    }
}

fn check_question(question: &Question, report: &mut Report) {
    const FILE: &str = "quiz.json";
    let id = &question.id;
    let mut texts: Vec<(String, &str)> = vec![
        (format!("{id} prompt"), &question.prompt),
        (format!("{id} explanation"), &question.explanation),
    ];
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
    if let Some(found) = TOY_NETWORK.find(&package.toy_page) {
        report.add(
            IssueCode::ToyNetwork,
            PAGE,
            format!(
                "The page must not load anything: \"{}\"",
                found.as_str().trim()
            ),
        );
    }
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

fn check_briefing(text: &str, report: &mut Report) {
    let headings: Vec<&str> = text
        .lines()
        .map(str::trim_end)
        .filter(|line| line.starts_with("## "))
        .collect();
    let words = count_words(text);
    report.require(
        headings == BRIEFING_SECTIONS && (300..=900).contains(&words),
        IssueCode::TutorBriefing,
        "tutor.md",
        format!(
            "The briefing needs the sections {} in this order and 300 to 900 words; it has {words}.",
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
            && verification.steps.iter().all(|step| !step.details.trim().is_empty()),
        IssueCode::VerificationSteps,
        FILE,
        "The steps identity, support, numbers, quiz and structure are needed in this order, each with details.",
    );
    for point in &verification.open_points {
        report.length(FILE, "open point", point, 600);
    }
}

fn check_seal(seal: &Seal, report: &mut Report) {
    match seal {
        Seal::Intact { .. } => {}
        Seal::Missing => report.add(
            IssueCode::SealMissing,
            "seal.json",
            "The package is not sealed.",
        ),
        Seal::Changed { differences, .. } => {
            for difference in differences {
                report.add(
                    IssueCode::SealMismatch,
                    "seal.json",
                    format!("{difference}."),
                );
            }
        }
    }
}
