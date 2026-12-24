//! Texts that turn Claude into the tutor of a package.

use super::{Author, Message};
use crate::package::{Basis, Package, Part, Question, ReadDepth, Source};
use crate::quiz::{Answer, Session};
use serde::Deserialize;
use std::fmt::Write as _;

/// The teaching rules. The skill uses the same file when Claude teaches in a normal conversation.
const RULES: &str = include_str!("../../../../../skill/primer-package/references/tutor-rules.md");

/// Longest selection that is passed on, in characters.
const SELECTION_LIMIT: usize = 4000;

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
}

/// Writes the instructions for the tutor: rules, package data, texts, statements, sources and
/// questions. The answer key is left out.
pub fn instructions(package: &Package) -> String {
    let manifest = &package.manifest;
    let mut out = String::from(RULES);
    let _ = write!(
        out,
        "\n# Package: {}\n\n{}\n\nField: {}. Version {}. Written for a learner whose level is: {}\n",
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
            Basis::FullText => {}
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
        let _ = writeln!(out, "- {}: {}", source.id, citation(source));
    }
    if !package.verification.open_points.is_empty() {
        out.push_str("\n## Open points of the package\n\n");
        for point in &package.verification.open_points {
            let _ = writeln!(out, "- {point}");
        }
    }
    section(&mut out, "Briefing for this package", &package.tutor);
    out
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

/// Reference in Vancouver style.
fn citation(source: &Source) -> String {
    let mut out = String::new();
    let shown = source
        .authors
        .iter()
        .take(6)
        .cloned()
        .collect::<Vec<_>>()
        .join(", ");
    let _ = write!(
        out,
        "{shown}{}. {}.",
        if source.authors.len() > 6 {
            ", et al"
        } else {
            ""
        },
        source.title
    );
    if let Some(container) = &source.container {
        let _ = write!(out, " {container}.");
    }
    let _ = write!(out, " {}", source.year);
    if let Some(volume) = &source.volume {
        let _ = write!(out, ";{volume}");
        if let Some(issue) = &source.issue {
            let _ = write!(out, "({issue})");
        }
    }
    if let Some(pages) = &source.pages {
        let _ = write!(out, ":{pages}");
    }
    out.push('.');
    if let Some(doi) = &source.doi {
        let _ = write!(out, " https://doi.org/{doi}");
    } else if let Some(url) = &source.url {
        let _ = write!(out, " {url}");
    }
    if source.read == ReadDepth::NotRead {
        out.push_str(" (further reading, not checked)");
    }
    out
}

/// Combines the learner's text with the situation report.
pub fn message(
    package: &Package,
    situation: &Situation,
    session: Option<&Session>,
    text: &str,
) -> String {
    let mut out = String::from("<situation>\n");
    if let Some(part) = situation.part {
        let name = match part {
            Part::Explainer => "explainer",
            Part::Toy => "toy example",
            Part::Case => "real-world example",
            Part::Quiz => "quiz",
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
        write_question_state(&mut out, question, session);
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
