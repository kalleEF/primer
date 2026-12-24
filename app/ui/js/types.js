// @ts-check
/**
 * Data that the program sends to the interface. The Rust structures in `src-tauri/src/views.rs`
 * and `primer-core` are the reference. Fields described as HTML come from the renderer of the
 * core, which escapes all text, and are safe to insert.
 *
 * @typedef {"explainer" | "toy" | "case" | "quiz"} Part
 * @typedef {"quiz" | "refresh"} Mode
 * @typedef {"guessing" | "unsure" | "fairly_sure" | "certain"} Confidence
 * @typedef {"met" | "partly" | "missing"} Verdict
 *
 * @typedef {{ kind: string, message: string }} Problem
 * @typedef {{ code: string, file: string, message: string }} Issue
 *
 * @typedef {{
 *   repository: string, claude_path: string, model: string, web_search: boolean,
 *   theme: "system" | "light" | "dark", text_size: number
 * }} Settings
 * @typedef {{ settings: Settings, version: string, data_folder: string, toy_origin: string }} Start
 *
 * @typedef {{ kind: "modified" | "added" | "removed", file: string }} SealDifference
 * @typedef {{ state: "intact", sealed: string }
 *   | { state: "changed", sealed: string, differences: SealDifference[] }
 *   | { state: "missing" }} Seal
 *
 * @typedef {{ at: string, mode: Mode, score: number, total: number }} SessionRecord
 * @typedef {{
 *   id: string, title: string, subtitle: string, field: string, minutes: number,
 *   origin: "git_hub" | "imported", seal: Seal | null, parts: Part[],
 *   last_session: SessionRecord | null, last_activity: string | null, issues: Issue[]
 * }} PackageCard
 * @typedef {{ title: string, why: string, from: string }} Topic
 * @typedef {{
 *   fetched: boolean, packages: PackageCard[], topics: Topic[], damaged_events: number
 * }} Library
 *
 * @typedef {{ id: string, text: string }} Goal
 * @typedef {{
 *   id: string, version: string, title: string, subtitle: string, field: string, created: string,
 *   minutes: Record<Part, number>, goals: Goal[],
 *   prerequisites: { term: string, explanation: string }[],
 *   scope: { includes: string[], excludes: { topic: string, reason: string }[] },
 *   follow_ups: { title: string, why: string, relation: string }[]
 * }} Manifest
 * @typedef {{ html: string, sections: { id: string, title: string }[] }} DocumentView
 * @typedef {{
 *   id: string, text: string, kind: string, basis: "full_text" | "abstract" | "computed",
 *   note: string | null, checked: string, support: { source: string, locator: string }[]
 * }} Claim
 * @typedef {{
 *   id: string, short: string, kind: string, reference: string, address: string | null,
 *   open: boolean, read: "full_text" | "part" | "abstract" | "not_read", used_for: string,
 *   identity: { status: string, registry: string, checked: string }, notice: string | null
 * }} Source
 * @typedef {{
 *   completed: string, checked_by: "separate_agent" | "second_pass",
 *   steps: { id: string, result: "passed" | "passed_with_notes", details: string }[],
 *   open_points: string[]
 * }} Verification
 * @typedef {{
 *   manifest: Manifest, explainer: DocumentView, case: DocumentView,
 *   toy: { address: string, script: string }, claims: Claim[], sources: Source[],
 *   verification: Verification, seal: Seal, issues: Issue[], parts: Part[],
 *   sessions: SessionRecord[]
 * }} PackageView
 *
 * @typedef {{ part: Part, section: string, title: string }} Review
 * @typedef {{ id: string, verdict: Verdict, reason: string, evidence: string }} CriterionResult
 * @typedef {{ by: "tutor" | "learner", criteria: CriterionResult[], advice: string }} Marking
 * @typedef {{ type: "choice" | "number" | "text", value: string }} Answer
 * @typedef {{
 *   answer: Answer, confidence: Confidence, score: number, correct: boolean, marking?: Marking
 * }} Outcome
 * @typedef {{ id: string, text: string, points: number }} Criterion
 * @typedef {{
 *   outcome: Outcome, explanation: string,
 *   options: { id: string, correct: boolean, text: string }[], expected: string | null,
 *   slip: string | null, rubric: Criterion[], model_answer: string | null, review: Review,
 *   claims: string[]
 * }} Feedback
 * @typedef {{
 *   id: string, kind: "choice" | "number" | "text", goal: string, prompt: string,
 *   options: { id: string, text: string }[], unit: string | null, decimals: number | null,
 *   hints: string[], hints_available: number,
 *   draft: { text: string, confidence: Confidence, revealed: boolean } | null,
 *   self_marking: { rubric: Criterion[], model_answer: string } | null,
 *   feedback: Feedback | null
 * }} Question
 * @typedef {{
 *   mode: Mode, score: number, total: number,
 *   goals: { id: string, text: string, score: number, total: number }[],
 *   table: { sure_right: number, sure_wrong: number, unsure_right: number, unsure_wrong: number },
 *   revisit: { question: string, prompt: string, sure: boolean, correct: boolean, review: Review }[]
 * }} Summary
 * @typedef {{
 *   id: string, mode: Mode, questions: Question[], goals: Goal[], summary: Summary | null
 * }} Session
 *
 * @typedef {{ kind: "search" | "page", value: string }} WebUse
 * @typedef {{
 *   author: "learner" | "tutor", text: string, selection: string | null, web: WebUse[], at: string
 * }} Message
 * @typedef {{
 *   part: Part | null, section: string | null, selection: string | null, toy: unknown,
 *   question: string | null
 * }} Situation
 */

export {};
