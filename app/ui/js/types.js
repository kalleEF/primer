// @ts-check
/**
 * Data that the core sends to the interface. The Rust structures in `primer-commands` and
 * `primer-core` are the reference. Fields described as HTML come from the renderer of the core, which
 * escapes all text, and are safe to insert.
 *
 * @typedef {"explainer" | "toy" | "case" | "quiz" | "practice"} Part
 * @typedef {"quiz" | "refresh"} Mode
 * @typedef {"guessing" | "unsure" | "fairly_sure" | "certain"} Confidence
 * @typedef {"met" | "partly" | "missing"} Verdict
 *
 * @typedef {{ kind: string, message: string }} Problem
 * @typedef {{ code: string, file: string, message: string }} Issue
 *
 * @typedef {{
 *   repository: string, claude_path: string, r_path: string, model: string, web_search: boolean,
 *   theme: "system" | "light" | "dark", text_size: number, open_all: boolean
 * }} Settings
 * @typedef {{
 *   settings: Settings, version: string, place: "program" | "browser", data_folder: string
 * }} Start
 *
 * @typedef {{
 *   id: string, reference: string, address: string | null, reasons: string[]
 * }} MissingSource
 * @typedef {{ state: "open", since: string }
 *   | { state: "missing_sources", sources: MissingSource[] }
 *   | { state: "in_review" }
 *   | { state: "changed" }
 *   | { state: "unsafe" }} Release
 * @typedef {{ version: string | null, release: Release | null, issues: Issue[] }} Upcoming
 *
 * @typedef {{ at: string, mode: Mode, score: number, total: number }} SessionRecord
 * @typedef {{
 *   id: string, title: string, version: string | null, subtitle: string, field: string,
 *   minutes: number, practice_minutes: number, origin: "git_hub" | "imported", release: Release | null,
 *   parts: Part[], last_session: SessionRecord | null, last_activity: string | null,
 *   issues: Issue[], upcoming: Upcoming | null
 * }} PackageCard
 * @typedef {{
 *   best_quiz: number | null, quiz: boolean, practice: boolean, complete: boolean
 * }} Completion
 * @typedef {{ id: string, title: string }} Named
 * @typedef {{
 *   id: string, title: string, why: string, state: "planned" | "preparing" | "locked" | "open",
 *   overview: boolean, started: boolean, completion: Completion, builds_on: string[], waits_for: Named[],
 *   after: Named[], waiting: Named[]
 * }} Primer
 * @typedef {{ section: Named, primer: Primer, opened: Primer[] }} CompletionView
 * @typedef {{ id: string, title: string, question: string, primers: Primer[] }} Section
 * @typedef {{ id: string, title: string, description: string, sections: Section[] }} Area
 * @typedef {{
 *   area: Named, section: Named, primer: Primer, builds_on: Primer[], after: Primer[], leads_to: Primer[]
 * }} Place
 * @typedef {{ id: string, kind: "continue" | "start" | "refresh" }} NextStep
 * @typedef {{
 *   fetched: boolean, packages: PackageCard[], areas: Area[], steps: NextStep[], next: string[],
 *   damaged_events: number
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
 *   notice: string | null
 * }} Source
 * @typedef {{ claims: Claim[], sources: Source[] }} Material
 * @typedef {{
 *   id: string, title: string, version: string, question: string, needs: string, gives: string,
 *   alternative: string, formula: string, code: string, reading: string, mistakes: string,
 *   paper: string, references: Source[]
 * } & Material} SheetEntry
 * @typedef {{
 *   id: string, title: string, question: string, entries: SheetEntry[], closed: Primer[]
 * }} Sheet
 * @typedef {{
 *   file: string, title: string, source: string, licence: string, rows: number,
 *   preparation: string, variables: { name: string, description: string }[]
 * }} DataFile
 * @typedef {{
 *   manifest: Manifest, imported: boolean, explainer: DocumentView, case: DocumentView,
 *   toy: { address: string, script: string }, claims: Claim[], sources: Source[],
 *   follow_ups: { title: string, why: string, primer: Primer | null }[],
 *   place: Place, completion: CompletionView, data: DataFile[], open_points: string[], released: string, parts: Part[],
 *   plan: Part[] | null, sessions: SessionRecord[], revisit: Review[]
 * }} PackageView
 *
 * @typedef {{
 *   number: number, title: string, goal: string, hints: string[], hints_available: number,
 *   may_see_solution: boolean, solution: string | null, solved: boolean,
 *   explanation: string | null, claims: string[]
 * }} Task
 * @typedef {{
 *   label: string, kind: "worked" | "task" | "own_data", original: string, code: string,
 *   outdated: boolean, alt: string, task: Task | null
 * }} Step
 * @typedef {{
 *   blocks: ({ type: "text", html: string } | ({ type: "step" } & Step))[],
 *   sections: { id: string, title: string }[], packages: string[]
 * }} Practice
 * @typedef {{
 *   path: string, version: string, packages: { name: string, version: string | null }[],
 *   session: string | null
 * }} RStatus
 * @typedef {{ passed: boolean, result: string, advice: string | null, expression: string }} CheckResult
 * @typedef {{ passed: boolean, checks: CheckResult[] }} Judgement
 * @typedef {"text" | "message" | "warning" | "error"} OutputKind
 * @typedef {{ type: "started", step: string }
 *   | { type: "output", step: string, kind: OutputKind, text: string }
 *   | { type: "plot", step: string, image: string }
 *   | { type: "finished", step: string, ok: boolean }} RunUpdate
 * @typedef {{
 *   ok: boolean, stopped: boolean, blocked_by: string | null,
 *   judgement: Judgement | null, task: Task | null
 * }} RunResult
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
 *   draft: { text: string, confidence: Confidence | null, revealed: boolean } | null,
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
 *   id: string, mode: Mode, questions: Question[], recall: { text: string, compared: boolean },
 *   goals: Goal[], summary: Summary | null
 * }} Session
 *
 * @typedef {"wrong" | "unclear" | "other"} RemarkKind
 * @typedef {{
 *   package: string, part: string, section: string | null, place: string, passage: string | null,
 *   kind: RemarkKind, comment: string
 * }} RemarkEntry
 * @typedef {{
 *   id: string, at: string, title: string, version: string, copied: string | null
 * } & RemarkEntry} Remark
 *
 * @typedef {{ kind: "search" | "page", value: string }} WebUse
 * @typedef {{
 *   author: "learner" | "tutor", text: string, selection: string | null, web: WebUse[], at: string
 * }} Message
 * @typedef {{ label: string, code: string, output: string }} AttachedStep
 * @typedef {{
 *   part: Part | null, section: string | null, selection: string | null, toy: unknown,
 *   question: string | null, step: AttachedStep | null
 * }} Situation
 */

export {};
