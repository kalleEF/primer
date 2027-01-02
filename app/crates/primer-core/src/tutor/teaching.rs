//! Texts that turn Claude into the tutor of a package.

use super::{Author, Message};
use crate::package::{Basis, Package, Part, Question, ReadDepth};
use crate::practice::{Step, StepKind, Workbook};
use crate::quiz::{Answer, Session};
use serde::Deserialize;
use std::fmt::Write as _;

/// The teaching rules. The skill uses the same file when Claude teaches in a normal conversation.
const RULES: &str = include_str!("../../../../../skill/primer-package/references/tutor-rules.md");

/// Longest selection that is passed on, in characters.
const SELECTION_LIMIT: usize = 4000;

/// Longest code and output of an attached step, in characters.
const STEP_LIMIT: usize = 8000;

/// Number of earlier messages that a new session receives.
const REPEATED_MESSAGES: usize = 12;

/// What the learner has on screen.
#[derive(Debug, Clone, Default, PartialEq, Deserialize)]
#[serde(default, deny_unknown_fields)]
pub struct Situation {
    /// Part on screen.
    pub part: Option<Part>,
    /// Title of the visible section.
    pub section: Option<String>,
    /// Text that the learner has selected.
    pub selection: Option<String>,
    /// State of the toy example as reported by the figure.
    pub toy: Option<serde_json::Value>,
    /// Question on screen.
    pub question: Option<String>,
    /// Step of the R practice that the learner has attached.
    pub step: Option<AttachedStep>,
}

/// Code cell with its output. The learner decides for each question whether to attach one.
#[derive(Debug, Clone, Default, PartialEq, Eq, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct AttachedStep {
    /// Label of the cell.
    pub label: String,
    /// Code as it is on screen.
    pub code: String,
    /// Text that R has printed.
    pub output: String,
}

/// What the learner has done so far, as far as the tutor needs to know it.
#[derive(Debug, Clone, Copy, Default)]
pub struct Work<'a> {
    /// Quiz or refresher with the question on screen.
    pub quiz: Option<&'a Session>,
    /// Code and tasks of the R practice.
    pub practice: Option<&'a Workbook>,
}

/// Where a package stands in the skill tree, so that the tutor can point to what comes before and after.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Surroundings {
    /// Name of the section. Without a name, the tutor hears nothing about the tree.
    pub section: String,
    /// The question of the section.
    pub question: String,
    /// Primers on which the package builds.
    pub before: Vec<Neighbour>,
    /// Primers that build on it.
    pub after: Vec<Neighbour>,
}

/// Primer beside a package in the skill tree.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Neighbour {
    /// Identifier.
    pub id: String,
    /// Name.
    pub title: String,
    /// What it is for.
    pub why: String,
    /// Whether it is released, so that the learner can open it.
    pub released: bool,
}

/// Writes the instructions for the tutor: rules, package data, place in the skill tree, texts,
/// statements, sources and questions. The answer key is left out.
pub fn instructions(package: &Package, surroundings: &Surroundings) -> String {
    let manifest = &package.manifest;
    let mut out = String::from(RULES);
    let _ = write!(
        out,
        "\n# Package: {}\n\n{}\n\nField: {}. Version {}. Written for a learner with basic knowledge in the area: {}\n",
        manifest.title, manifest.subtitle, manifest.field, manifest.version, manifest.learner.note
    );

    out.push_str("\n## Learning goals\n\n");
    for goal in &manifest.goals {
        let _ = writeln!(out, "- {}: {}", goal.id, goal.text);
    }
    out.push_str("\n## Outside the scope\n\n");
    for exclusion in &manifest.scope.excludes {
        let _ = writeln!(out, "- {}: {}", exclusion.topic, exclusion.reason);
    }
    out.push_str("\n## Follow-up topics\n\n");
    for topic in &manifest.follow_ups {
        let _ = writeln!(out, "- {}: {}", topic.title, topic.why);
    }
    write_surroundings(&mut out, surroundings);

    section(&mut out, "Part 1: explainer", &package.explainer);
    let _ = write!(
        out,
        "\n## Part 2: toy example\n\nThe learner sees an interactive figure. This R script calculates the same numbers:\n\n```r\n{}\n```\n",
        package.toy_script.trim()
    );
    section(&mut out, "Part 3: real-world example", &package.case);

    out.push_str("\n## Part 4: quiz questions\n\nThe answer key is withheld on purpose.\n\n");
    for question in &package.questions {
        write_question(&mut out, question);
    }

    write_practice(&mut out, package);

    out.push_str("\n## Checked statements\n\n");
    for claim in &package.claims {
        let places: Vec<String> = claim
            .support
            .iter()
            .map(|support| format!("{}, {}", support.source, support.locator))
            .collect();
        let _ = write!(
            out,
            "- {}: {} (Source: {}",
            claim.id,
            claim.text,
            places.join("; ")
        );
        match claim.basis {
            Basis::FullText => {
                let in_full = claim.support.iter().any(|support| {
                    package.sources.iter().any(|source| {
                        source.id == support.source && source.read == ReadDepth::FullText
                    })
                });
                if !in_full {
                    out.push_str("; only parts of the source were read");
                }
            }
            Basis::Abstract => out.push_str("; only the abstract was read"),
            Basis::Computed => out.push_str("; calculated for this package"),
        }
        if let Some(note) = &claim.note {
            let _ = write!(out, "; note: {note}");
        }
        out.push_str(")\n");
    }

    out.push_str("\n## Sources\n\n");
    for source in &package.sources {
        let note = if source.read == ReadDepth::NotRead {
            " (further reading, not checked)"
        } else {
            ""
        };
        let _ = writeln!(out, "- {}: {}{note}", source.id, source.reference());
    }
    if !package.manifest.open_points.is_empty() {
        out.push_str("\n## Open points of the package\n\n");
        for point in &package.manifest.open_points {
            let _ = writeln!(out, "- {point}");
        }
    }
    section(&mut out, "Briefing for this package", &package.tutor);
    out
}

fn write_surroundings(out: &mut String, place: &Surroundings) {
    if place.section.is_empty() {
        return;
    }
    let _ = write!(
        out,
        "\n## Place in the skill tree\n\nThe package belongs to the section \"{}\": {}\n",
        place.section, place.question
    );
    for (heading, primers) in [
        ("It builds on", &place.before),
        ("What builds on it", &place.after),
    ] {
        if primers.is_empty() {
            continue;
        }
        let _ = write!(out, "\n{heading}:\n\n");
        for Neighbour {
            id,
            title,
            why,
            released,
        } in primers
        {
            let _ = if *released {
                writeln!(out, "- [{title}](primer:{id}): {why}")
            } else {
                writeln!(
                    out,
                    "- {title} (planned, the learner cannot open it yet): {why}"
                )
            };
        }
    }
}

/// Writes the R practice: document, data, hints. The solutions are left out.
fn write_practice(out: &mut String, package: &Package) {
    let practice = &package.practice;
    // The header is for knitr and says nothing that the tutor needs.
    let document = practice
        .source
        .strip_prefix("---\n")
        .and_then(|text| text.split_once("\n---\n"))
        .map_or(practice.source.as_str(), |(_, text)| text);
    section(out, "Part 5: R practice", document);
    out.push_str("\n### Data\n\n");
    for file in &practice.data.files {
        let _ = writeln!(
            out,
            "`{}`: {} ({} rows, source {}). {}",
            file.file, file.title, file.rows, file.source, file.preparation
        );
        for variable in &file.variables {
            let _ = writeln!(out, "- `{}`: {}", variable.name, variable.description);
        }
    }
    out.push_str("\n### Tasks\n\nThe solutions are withheld on purpose.\n\n");
    for task in &practice.tasks.tasks {
        let _ = writeln!(out, "- {} (goal {}): {}", task.chunk, task.goal, task.title);
        for hint in &task.hints {
            let _ = writeln!(out, "  - Prepared hint: {hint}");
        }
    }
}

fn section(out: &mut String, title: &str, text: &str) {
    let _ = write!(out, "\n## {title}\n\n{}\n", demote_headings(text.trim()));
}

/// Moves headings two levels down, so that the structure of the instructions stays clear.
fn demote_headings(text: &str) -> String {
    let mut in_fence = false;
    let mut out = String::with_capacity(text.len() + 64);
    for line in text.lines() {
        if line.trim_start().starts_with("```") {
            in_fence = !in_fence;
        }
        if !in_fence && line.starts_with('#') {
            out.push_str("##");
        }
        out.push_str(line);
        out.push('\n');
    }
    out.truncate(out.trim_end().len());
    out
}

fn write_question(out: &mut String, question: &Question) {
    let _ = writeln!(
        out,
        "- {} (goal {}): {}",
        question.id, question.goal, question.prompt
    );
    for option in question.options.iter().flatten() {
        let _ = writeln!(out, "  - Option: {}", option.text);
    }
    for hint in &question.hints {
        let _ = writeln!(out, "  - Prepared hint: {hint}");
    }
}

/// Combines the learner's text with the situation report.
pub fn message(package: &Package, situation: &Situation, work: Work<'_>, text: &str) -> String {
    let mut out = String::from("<situation>\n");
    if let Some(part) = situation.part {
        let name = match part {
            Part::Explainer => "explainer",
            Part::Toy => "toy example",
            Part::Case => "real-world example",
            Part::Quiz => "quiz",
            Part::Practice => "R practice",
        };
        let _ = writeln!(out, "Part on screen: {name}");
    }
    if let Some(section) = situation
        .section
        .as_deref()
        .filter(|section| !section.is_empty())
    {
        let _ = writeln!(out, "Section: {section}");
    }
    if let Some(toy) = &situation.toy {
        let _ = writeln!(out, "State of the toy example: {toy}");
    }
    if let Some(selection) = situation
        .selection
        .as_deref()
        .map(str::trim)
        .filter(|text| !text.is_empty())
    {
        let shortened: String = selection.chars().take(SELECTION_LIMIT).collect();
        let _ = writeln!(out, "Selected text: \"{shortened}\"");
    }
    if let Some(question) = situation
        .question
        .as_deref()
        .and_then(|id| package.question(id))
    {
        write_question_state(&mut out, question, work.quiz);
    }
    if let Some(attached) = &situation.step
        && let Some(step) = package.practice.worksheet.step(&attached.label)
        && step.kind != StepKind::OwnData
    {
        write_step(&mut out, package, step, attached, work.practice);
    }
    if out == "<situation>\n" {
        out.push_str("Overview of the package\n");
    }
    let _ = write!(out, "</situation>\n\n{}", text.trim());
    out
}

/// Tells the tutor whether the question on screen is open, and the result once it is answered.
fn write_question_state(out: &mut String, question: &Question, session: Option<&Session>) {
    let outcome = session
        .and_then(|session| {
            session
                .items
                .iter()
                .find(|item| item.question == question.id)
        })
        .and_then(|item| item.outcome.as_ref());
    let Some(outcome) = outcome else {
        let _ = writeln!(
            out,
            "Quiz question on screen: {} is still open. Give hints and do not reveal the answer.",
            question.id
        );
        return;
    };
    let option = |id: &str| {
        question
            .options
            .iter()
            .flatten()
            .find(|option| option.id == id)
            .map_or("", |option| option.text.as_str())
    };
    let answer = match &outcome.answer {
        Answer::Choice(id) => option(id),
        Answer::Number(text) | Answer::Text(text) => text.as_str(),
    };
    let _ = writeln!(
        out,
        "Quiz question on screen: {} has been answered and may be discussed freely.\nLearner's answer: {answer}\nResult: {} ({:.0} per cent of the point), stated confidence: {:?}\nExplanation in the package: {}",
        question.id,
        if outcome.correct {
            "correct"
        } else {
            "not correct"
        },
        outcome.score * 100.0,
        outcome.confidence,
        question.explanation
    );
    if let Some(correct) = question
        .options
        .iter()
        .flatten()
        .find(|option| option.correct)
    {
        let _ = writeln!(out, "Correct option: {}", correct.text);
    }
    if let Some(answer) = question.answer {
        let _ = writeln!(out, "Correct number: {answer}");
    }
}

/// Passes on an attached step. For an open task, the tutor is reminded to give hints only.
fn write_step(
    out: &mut String,
    package: &Package,
    step: &Step,
    attached: &AttachedStep,
    workbook: Option<&Workbook>,
) {
    let task = package.practice.task(&step.label);
    let title = task.map_or(step.label.as_str(), |task| task.title.as_str());
    let _ = writeln!(
        out,
        "Attached step of the R practice: {title} (chunk {})",
        step.label
    );
    let attempt = workbook.map(|book| book.attempt(&step.label));
    let state = attempt.and_then(|attempt| {
        if attempt.solved.is_some() {
            Some("The learner has solved this task")
        } else if attempt.solution {
            Some("The learner has opened the solution of this task")
        } else {
            None
        }
    });
    if let Some(task) = task {
        if let Some(state) = state {
            let _ = writeln!(
                out,
                "{state}, so it may be discussed freely.\nExplanation in the package: {}",
                task.explanation
            );
        } else {
            out.push_str(
                "This task is still open. Give hints and do not write the code that completes it.\n",
            );
        }
    }
    let _ = writeln!(
        out,
        "Code of the learner:\n```r\n{}\n```",
        shorten(&attached.code)
    );
    let output = shorten(&attached.output);
    if output.is_empty() {
        out.push_str("The learner has not run this step, or it printed nothing.\n");
    } else {
        let _ = writeln!(out, "Output of R:\n```text\n{output}\n```");
    }
}

/// Keeps the beginning and the end of a long text. An error message, for example, stands at the end.
fn shorten(text: &str) -> String {
    let text = text.trim_end();
    let length = text.chars().count();
    if length <= STEP_LIMIT {
        return text.to_owned();
    }
    let half = STEP_LIMIT / 2;
    let start: String = text.chars().take(half).collect();
    let end: String = text.chars().skip(length - half).collect();
    format!(
        "{start}\n[… {} characters left out …]\n{end}",
        length - 2 * half
    )
}

/// Starts a new session with the last messages, for the case that the earlier session is gone.
pub fn resumed_message(earlier: &[Message], message: &str) -> String {
    let start = earlier.len().saturating_sub(REPEATED_MESSAGES);
    let earlier = &earlier[start..];
    if earlier.is_empty() {
        return message.to_owned();
    }
    let mut out = String::from("<earlier_conversation>\n");
    for entry in earlier {
        let name = match entry.author {
            Author::Learner => "Learner",
            Author::Tutor => "Tutor",
        };
        let _ = writeln!(out, "{name}: {}\n", entry.text.trim());
    }
    let _ = write!(out, "</earlier_conversation>\n\n{message}");
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    use jiff::Timestamp;

    #[test]
    fn headings_are_moved_down_outside_code() {
        assert_eq!(
            demote_headings("## A\ntext\n```r\n# comment\n```\n"),
            "#### A\ntext\n```r\n# comment\n```"
        );
    }

    #[test]
    fn a_new_session_receives_the_last_messages() {
        let entry = |number: usize| Message {
            author: if number.is_multiple_of(2) {
                Author::Learner
            } else {
                Author::Tutor
            },
            text: format!("message {number}"),
            selection: None,
            web: Vec::new(),
            at: Timestamp::UNIX_EPOCH,
        };
        let earlier: Vec<Message> = (0..20).map(entry).collect();
        let text = resumed_message(&earlier, "new question");
        assert!(!text.contains("message 7\n"));
        assert!(text.contains("Learner: message 8\n"));
        assert!(text.contains("Tutor: message 19\n"));
        assert!(text.ends_with("</earlier_conversation>\n\nnew question"));
        assert_eq!(resumed_message(&[], "new question"), "new question");
    }
}
