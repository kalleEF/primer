//! Marking of text answers with a rubric.

use crate::package::Question;
use crate::quiz::{CriterionResult, Marker, Marking};
use serde::Deserialize;
use serde_json::{Value, json};
use std::fmt::Write as _;
use thiserror::Error;

/// The marking of the tutor does not fit the rubric.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Error)]
#[error("The tutor's marking could not be read.")]
pub struct UnreadableMarking;

/// The rules for marking. The skill tests the rubrics of a package with the same file.
const RULES: &str = include_str!("../../../../../skill/primer-package/references/marking-rules.md");

/// Instructions for marking.
pub fn marking_instructions() -> &'static str {
    RULES
}

/// Question, rubric, model answer and the learner's answer.
pub fn marking_message(question: &Question, answer: &str) -> String {
    let mut out = format!(
        "<question>\n{}\n</question>\n\n<rubric>\n",
        question.prompt.trim()
    );
    for criterion in question.rubric.iter().flatten() {
        let _ = writeln!(out, "{}: {}", criterion.id, criterion.criterion);
    }
    let _ = write!(
        out,
        "</rubric>\n\n<model_answer>\n{}\n</model_answer>\n\n<learner_answer>\n{}\n</learner_answer>",
        question.model_answer.as_deref().unwrap_or_default().trim(),
        answer.trim()
    );
    out
}

/// JSON schema for the marking.
pub fn marking_schema(question: &Question) -> String {
    let ids: Vec<&str> = question
        .rubric
        .iter()
        .flatten()
        .map(|criterion| criterion.id.as_str())
        .collect();
    json!({
        "type": "object",
        "additionalProperties": false,
        "required": ["criteria", "advice"],
        "properties": {
            "criteria": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": false,
                    "required": ["id", "verdict", "reason", "evidence"],
                    "properties": {
                        "id": { "type": "string", "enum": ids },
                        "verdict": { "type": "string", "enum": ["met", "partly", "missing"] },
                        "reason": { "type": "string" },
                        "evidence": { "type": "string" }
                    }
                }
            },
            "advice": { "type": "string" }
        }
    })
    .to_string()
}

#[derive(Deserialize)]
struct Reply {
    criteria: Vec<CriterionResult>,
    #[serde(default)]
    advice: String,
}

/// Reads the result of Claude Code and brings the criteria into the order of the rubric.
pub fn read_marking(
    question: &Question,
    result: Option<&Value>,
) -> Result<Marking, UnreadableMarking> {
    let reply = result.ok_or(UnreadableMarking)?.clone();
    let reply: Reply = serde_json::from_value(reply).map_err(|_| UnreadableMarking)?;
    let mut given = reply.criteria;
    let criteria: Option<Vec<CriterionResult>> = question
        .rubric
        .iter()
        .flatten()
        .map(|criterion| {
            let position = given.iter().position(|result| result.id == criterion.id)?;
            Some(given.swap_remove(position))
        })
        .collect();
    match criteria {
        Some(criteria) if !criteria.is_empty() && given.is_empty() => Ok(Marking {
            by: Marker::Tutor,
            criteria,
            advice: reply.advice,
        }),
        _ => Err(UnreadableMarking),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::quiz::Verdict;

    fn question() -> Question {
        serde_json::from_value(json!({
            "id": "Q1", "set": "core", "type": "text", "goal": "G1", "prompt": "Why?",
            "hints": ["Think."], "explanation": "Because.", "review": "explainer#a", "claims": ["C1"],
            "rubric": [
                { "id": "r1", "criterion": "Names the cause", "points": 2 },
                { "id": "r2", "criterion": "Names the effect", "points": 1 }
            ],
            "model_answer": "Because of this."
        }))
        .expect("valid question")
    }

    fn result(criteria: &Value) -> Value {
        json!({ "criteria": criteria, "advice": "Name the effect." })
    }

    #[test]
    fn criteria_are_sorted_like_the_rubric() {
        let result = result(&json!([
            { "id": "r2", "verdict": "missing", "reason": "b", "evidence": "" },
            { "id": "r1", "verdict": "met", "reason": "a", "evidence": "x" }
        ]));
        let marking = read_marking(&question(), Some(&result)).expect("readable");
        assert_eq!(marking.criteria[0].id, "r1");
        assert_eq!(marking.criteria[0].verdict, Verdict::Met);
        assert_eq!(marking.criteria[1].id, "r2");
        assert_eq!(marking.advice, "Name the effect.");
    }

    #[test]
    fn incomplete_or_repeated_criteria_are_rejected() {
        let one = json!({ "id": "r1", "verdict": "met", "reason": "a", "evidence": "" });
        for criteria in [json!([one]), json!([one, one]), json!("met")] {
            assert_eq!(
                read_marking(&question(), Some(&result(&criteria))),
                Err(UnreadableMarking)
            );
        }
        assert_eq!(read_marking(&question(), None), Err(UnreadableMarking));
    }

    #[test]
    fn schema_lists_the_criteria() {
        let schema: Value = serde_json::from_str(&marking_schema(&question())).expect("valid JSON");
        assert_eq!(
            schema["properties"]["criteria"]["items"]["properties"]["id"]["enum"],
            json!(["r1", "r2"])
        );
    }
}
