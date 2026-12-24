// @ts-check
/** Quiz and refresher. The program marks every answer; this view only shows the results. */

import { api } from "../api.js";
import { announce, app, asProblem, go, openPackage, points, problemBox } from "../app.js";
import { byId, fill, h, rendered, symbol } from "../dom.js";
import { connectCites } from "../evidence.js";

/** @import * as T from "../types.js" */

const CONFIDENCE = /** @type {[T.Confidence, string][]} */ ([
  ["guessing", "Guessing"],
  ["unsure", "Unsure"],
  ["fairly_sure", "Fairly sure"],
  ["certain", "Certain"],
]);

const VERDICTS = /** @type {[T.Verdict, string][]} */ ([
  ["met", "Met"],
  ["partly", "Partly met"],
  ["missing", "Missing"],
]);

/**
 * @param {HTMLElement} page
 * @param {T.Mode} mode
 */
export async function quizView(page, mode) {
  const id = openPackage().manifest.id;
  const session = await api.openSession(id, mode, false);
  new SessionView(page, id, session).open();
}

/** Input that has not been submitted yet. @typedef {{ answer: string, confidence: T.Confidence | null }} Entry */

class SessionView {
  /**
   * @param {HTMLElement} page
   * @param {string} id
   * @param {T.Session} session
   */
  constructor(page, id, session) {
    this.page = page;
    this.id = id;
    this.session = session;
    this.index = 0;
    /** @type {Map<string, Entry>} */
    this.entries = new Map();
    this.busy = false;
    this.keys = (/** @type {KeyboardEvent} */ event) => this.pressKey(event);
  }

  open() {
    addEventListener("keydown", this.keys);
    const started = this.session.questions.some((question) => question.feedback || question.draft);
    if (this.session.summary) this.drawSummary(this.session.summary);
    else if (this.session.mode === "refresh" && !started) this.drawRecall();
    else this.drawNext();
  }

  get title() {
    return this.session.mode === "quiz" ? "Quiz" : "Refresher";
  }

  get question() {
    return this.session.questions[this.index];
  }

  /** @returns {Entry} */
  get entry() {
    const { id, draft } = this.question;
    let entry = this.entries.get(id);
    if (!entry) {
      entry = { answer: draft?.text ?? "", confidence: draft?.confidence ?? null };
      this.entries.set(id, entry);
    }
    return entry;
  }

  /** Goes to the first open question, or to the summary. */
  drawNext() {
    const next = this.session.questions.findIndex((question) => !question.feedback);
    if (next < 0 && this.session.summary) this.drawSummary(this.session.summary);
    else this.show(Math.max(next, 0));
  }

  /** @param {number} index */
  show(index) {
    this.index = index;
    this.draw();
    byId("desk").scrollTo({ top: 0 });
    byId("page").focus({ preventScroll: true });
  }

  /** Runs a command and redraws. Problems appear below the question. @param {() => Promise<T.Session>} command */
  async run(command) {
    if (this.busy) return;
    this.busy = true;
    try {
      this.session = await command();
      this.busy = false;
      this.draw();
      const view = openPackage();
      if (this.session.summary && this.session.mode === "quiz" && !view.parts.includes("quiz")) {
        view.parts = [...view.parts, "quiz"];
        announce("parts");
      }
    } catch (error) {
      this.busy = false;
      this.draw(error);
    }
  }

  // Free recall -----------------------------------------------------------------------------------

  drawRecall() {
    const view = openPackage();
    app.situation.question = null;
    const text = /** @type {HTMLTextAreaElement} */ (
      h("textarea", { id: "recall", placeholder: "Definition, formula, an example, a pitfall…" })
    );
    const goals = h(
      "section.recall-goals",
      { hidden: true },
      h("h2", {}, "Compare with the learning goals"),
      h(
        "ol.goals",
        {},
        this.session.goals.map((goal) => h("li", {}, goal.text)),
      ),
      h(
        "div.actions",
        { style: "margin-top: 1.5rem" },
        h("button.button.primary", { type: "button", onclick: () => this.drawNext() }, "Go to the questions"),
        h(
          "button.button",
          {
            type: "button",
            onclick: () =>
              announce("ask", {
                text: `This is what I remember without looking:\n\n${text.value.trim()}\n\nWhat is missing or wrong, measured against the learning goals?`,
              }),
          },
          "Ask the tutor about gaps",
        ),
      ),
    );
    const compare = h(
      "button.button.primary",
      {
        type: "button",
        onclick: async () => {
          await api.saveRecall(this.id, text.value);
          text.readOnly = true;
          compare.hidden = true;
          goals.hidden = false;
        },
      },
      "Compare",
    );
    this.page.replaceChildren(
      h("h1", {}, this.title),
      h(
        "p.lead",
        {},
        `What do you remember about "${view.manifest.title}"? Take two minutes and write it down without looking anything up.`,
      ),
      h("div.field.recall.block-of-page", {}, h("label", { for: "recall" }, "From memory"), text),
      h("div.actions", { style: "margin-top: 1.25rem" }, compare),
      goals,
    );
  }

  // Question --------------------------------------------------------------------------------------

  /** @param {unknown} [error] */
  draw(error) {
    const { question } = this;
    app.situation.question = question.id;
    const total = this.session.questions.length;
    const body = h(
      "section.question",
      { "data-question": question.id },
      h("p.number", {}, `Question ${this.index + 1} of ${total}`),
      rendered("div.prompt", question.prompt),
    );
    if (question.kind === "choice") body.append(this.drawOptions());
    if (!question.feedback) this.drawOpen(body, error);
    else this.drawResult(body, question.feedback);

    this.page.replaceChildren(h("h1", {}, this.title), this.drawSteps(), body);
    connectCites(body);
  }

  drawSteps() {
    return h(
      "div.steps",
      { role: "group", "aria-label": "Questions" },
      this.session.questions.map((question, index) => {
        const state = question.feedback ? (question.feedback.outcome.correct ? "right" : "wrong") : "";
        const words = { right: "right", wrong: "to revisit", "": "open" }[state];
        return h("button", {
          type: "button",
          class: state,
          "aria-label": `Question ${index + 1}, ${words}`,
          "aria-current": index === this.index ? "step" : null,
          onclick: () => this.show(index),
        });
      }),
    );
  }

  drawOptions() {
    const { question } = this;
    const feedback = question.feedback;
    const chosen = feedback ? feedback.outcome.answer.value : this.entry.answer;
    return h(
      "div.options",
      { role: "radiogroup", "aria-label": "Options" },
      question.options.map((option, index) => {
        const result = feedback?.options.find((entry) => entry.id === option.id);
        const selected = option.id === chosen;
        const state = result?.correct ? "right" : result && selected ? "wrong" : "";
        const text = h("div", {}, rendered("div", option.text));
        if (result && (result.correct || selected)) text.append(rendered("div.why", result.text));
        else if (result) {
          text.append(
            h(
              "details.answer",
              {},
              h("summary", {}, "Why this is not the answer"),
              rendered("div", result.text),
            ),
          );
        }
        // An answered option contains a link to its explanation, so it is no button any more.
        return h(
          feedback ? "div.option" : "button.option",
          {
            type: feedback ? null : "button",
            class: state,
            role: feedback ? null : "radio",
            "data-option": option.id,
            "aria-checked": feedback ? null : String(selected),
            onclick: feedback
              ? null
              : () => {
                  this.entry.answer = option.id;
                  this.draw();
                },
          },
          h("span.key", { "aria-hidden": "true" }, String.fromCharCode(65 + index)),
          text,
        );
      }),
    );
  }

  /**
   * @param {HTMLElement} body
   * @param {unknown} error
   */
  drawOpen(body, error) {
    const { question, entry } = this;
    if (question.self_marking) {
      body.append(this.drawSelfMarking(question.self_marking));
      return;
    }
    if (question.kind === "number") body.append(this.drawNumber());
    if (question.kind === "text") body.append(this.drawText());
    body.append(this.drawConfidence());

    const actions = h("div.actions");
    if (question.kind === "text") {
      actions.append(
        h(
          "button.button.primary",
          { type: "button", id: "check", onclick: () => this.submit() },
          this.busy ? "The tutor is reading your answer…" : "Let the tutor mark it",
        ),
        h(
          "button.button",
          { type: "button", id: "mark-myself", onclick: () => this.reveal() },
          "Mark it myself",
        ),
      );
    } else {
      actions.append(
        h(
          "button.button.primary",
          { type: "button", id: "check", onclick: () => this.submit() },
          "Check answer",
        ),
      );
    }
    if (question.hints.length < question.hints_available) {
      actions.append(
        h(
          "button.button.plain",
          {
            type: "button",
            id: "hint",
            onclick: () => this.run(() => api.openHint(this.id, this.session.mode, question.id)),
          },
          question.hints.length === 0 ? "Show a hint" : "Show the next hint",
        ),
      );
    }
    body.append(actions);
    if (question.hints.length > 0) {
      body.append(
        h(
          "div.hints",
          { "aria-live": "polite" },
          question.hints.map((hint, index) =>
            h("div.hint", {}, h("strong", {}, `Hint ${index + 1}`), rendered("div", hint)),
          ),
        ),
      );
    }
    if (error) {
      const box = problemBox(error);
      if (question.kind === "text" && asProblem(error).kind.startsWith("tutor")) {
        box.append(
          h("p", {}, "Your answer is saved. You can try again or mark it yourself with the rubric."),
        );
      }
      body.append(h("div", { style: "margin-top: 1.25rem" }, box));
    }
    this.updateButtons(body, entry);
  }

  /**
   * An answer can be submitted once there is an input and a confidence.
   *
   * @param {HTMLElement} body
   * @param {Entry} entry
   */
  updateButtons(body, entry) {
    const ready = entry.answer.trim() !== "" && entry.confidence !== null && !this.busy;
    for (const button of body.querySelectorAll("#check, #mark-myself")) {
      /** @type {HTMLButtonElement} */ (button).disabled = !ready;
    }
  }

  drawNumber() {
    const { question, entry } = this;
    const field = /** @type {HTMLInputElement} */ (
      h("input", {
        type: "text",
        id: "number",
        inputmode: "decimal",
        autocomplete: "off",
        value: entry.answer,
        "aria-label": "Your result",
        oninput: () => {
          entry.answer = field.value;
          this.updateButtons(this.page, entry);
        },
      })
    );
    const decimals = question.decimals ?? 0;
    const advice =
      decimals === 0 ? "as a whole number" : `with ${decimals} ${decimals === 1 ? "decimal" : "decimals"}`;
    return h(
      "div.number-answer",
      {},
      field,
      question.unit ? h("span", {}, question.unit) : null,
      h("span.soft", {}, advice),
    );
  }

  drawText() {
    const { entry } = this;
    const field = /** @type {HTMLTextAreaElement} */ (
      h("textarea", {
        id: "text",
        value: entry.answer,
        "aria-label": "Your answer",
        placeholder: "Two or three sentences are enough.",
        oninput: () => {
          entry.answer = field.value;
          this.updateButtons(this.page, entry);
        },
      })
    );
    field.readOnly = this.busy;
    return h("div.text-answer", {}, field);
  }

  drawConfidence() {
    const { entry } = this;
    return h(
      "fieldset.confidence",
      {},
      h("legend", {}, "How sure are you?"),
      h(
        "div.scale",
        { role: "radiogroup" },
        CONFIDENCE.map(([value, name]) =>
          h(
            "button",
            {
              type: "button",
              role: "radio",
              "data-confidence": value,
              "aria-checked": String(entry.confidence === value),
              onclick: () => {
                entry.confidence = value;
                this.draw();
              },
            },
            name,
          ),
        ),
      ),
    );
  }

  submit() {
    const { question, entry } = this;
    const { confidence } = entry;
    if (!confidence || entry.answer.trim() === "" || this.busy) return;
    if (question.kind === "text") {
      this.run(() => api.answerText(this.id, this.session.mode, question.id, entry.answer, confidence));
      this.draw(); // shows that the tutor is reading
      return;
    }
    const answer = { type: question.kind, value: entry.answer };
    this.run(() => api.answer(this.id, this.session.mode, question.id, answer, confidence));
  }

  reveal() {
    const { question, entry } = this;
    const { confidence } = entry;
    if (!confidence) return;
    this.run(() => api.revealRubric(this.id, this.session.mode, question.id, entry.answer, confidence));
  }

  /** @param {{ rubric: T.Criterion[], model_answer: string }} marking */
  drawSelfMarking(marking) {
    const { question } = this;
    /** @type {Map<string, T.Verdict>} */
    const verdicts = new Map();
    const save = /** @type {HTMLButtonElement} */ (
      h(
        "button.button.primary",
        {
          type: "button",
          id: "save-marking",
          onclick: () => {
            const criteria = marking.rubric.map(({ id }) => ({ id, verdict: verdicts.get(id) ?? "missing" }));
            this.run(() => api.markOwnText(this.id, this.session.mode, question.id, criteria));
          },
        },
        "Save my marking",
      )
    );
    save.disabled = true;
    return h(
      "div",
      {},
      h(
        "div.model-answer",
        {},
        h("h3", {}, "Your answer"),
        h("p", { style: "white-space: pre-wrap" }, question.draft?.text ?? ""),
      ),
      h(
        "div.model-answer",
        {},
        h("h3", {}, "Example of a complete answer"),
        rendered("div", marking.model_answer),
      ),
      h(
        "p",
        { style: "margin-top: 1.25rem" },
        "Compare your answer with each criterion. The content counts; wording and style do not matter.",
      ),
      h(
        "ul.rubric",
        {},
        marking.rubric.map((criterion) =>
          h(
            "li",
            {},
            rendered("div", criterion.text),
            h(
              "div.choices",
              { role: "radiogroup" },
              VERDICTS.map(([value, name]) =>
                h(
                  "label",
                  {},
                  h("input", {
                    type: "radio",
                    name: `criterion-${criterion.id}`,
                    value,
                    onchange: () => {
                      verdicts.set(criterion.id, value);
                      save.disabled = verdicts.size < marking.rubric.length;
                    },
                  }),
                  name,
                ),
              ),
            ),
          ),
        ),
      ),
      h("div.actions", { style: "margin-top: 1.25rem" }, save),
    );
  }

  // Result ----------------------------------------------------------------------------------------

  /**
   * @param {HTMLElement} body
   * @param {T.Feedback} feedback
   */
  drawResult(body, feedback) {
    const { question } = this;
    const { outcome } = feedback;
    const confidence = CONFIDENCE.find(([value]) => value === outcome.confidence)?.[1].toLowerCase();
    if (question.kind === "text" && outcome.marking?.by === "tutor") {
      body.append(
        h(
          "div.model-answer",
          {},
          h("h3", {}, "Your answer"),
          h("p", { style: "white-space: pre-wrap" }, outcome.answer.value),
        ),
      );
    }
    const words = outcome.correct ? "Correct" : outcome.score > 0 ? "Partly correct" : "Not correct";
    const result = h(
      "div.result",
      { "aria-live": "polite" },
      h(
        "p.verdict",
        { class: outcome.correct ? "right" : "wrong" },
        symbol(outcome.correct ? "right" : "wrong"),
        words,
      ),
      h("p.soft", {}, `${points(outcome.score)} of 1 point. You were ${confidence}.`),
    );
    if (feedback.expected) {
      result.append(
        h(
          "p",
          { style: "margin-top: 0.7rem" },
          `You entered ${outcome.answer.value}. The result is ${feedback.expected}.`,
        ),
      );
    }
    if (feedback.slip) result.append(rendered("div.explanation", feedback.slip));
    if (outcome.marking) result.append(this.drawMarking(outcome.marking, feedback));
    if (feedback.model_answer && outcome.marking?.by === "tutor") {
      result.append(
        h(
          "div.model-answer",
          {},
          h("h3", {}, "Example of a complete answer"),
          rendered("div", feedback.model_answer),
        ),
      );
    }
    result.append(rendered("div.explanation", feedback.explanation));

    const { review } = feedback;
    result.append(
      h(
        "p.cites",
        {},
        h("span", {}, "Evidence:"),
        feedback.claims.map((claim) => h("button.cite", { type: "button", "data-claims": claim }, claim)),
        h(
          "a",
          { href: `#/package/${this.id}/${review.part}/${review.section}` },
          `Read again: ${review.title}`,
        ),
      ),
    );
    const last = this.session.questions.every((entry) => entry.feedback);
    result.append(
      h(
        "div.actions",
        { style: "margin-top: 1.6rem" },
        h(
          "button.button.primary",
          { type: "button", id: "next", onclick: () => this.advance() },
          last ? "Show the summary" : "Next question",
        ),
        h("button.button", { type: "button", onclick: () => announce("ask", {}) }, "Discuss with the tutor"),
      ),
    );
    body.append(result);
  }

  /**
   * @param {T.Marking} marking
   * @param {T.Feedback} feedback
   */
  drawMarking(marking, feedback) {
    return h(
      "div",
      {},
      h(
        "ul.rubric",
        {},
        marking.criteria.map((entry) => {
          const criterion = feedback.rubric.find((candidate) => candidate.id === entry.id);
          const name = VERDICTS.find(([value]) => value === entry.verdict)?.[1];
          return h(
            "li",
            { class: entry.verdict },
            h("strong", {}, `${name}: `),
            criterion ? rendered("div", criterion.text) : null,
            entry.reason ? h("p.soft", {}, entry.reason) : null,
            entry.evidence ? h("p.own", {}, `"${entry.evidence}"`) : null,
          );
        }),
      ),
      marking.advice
        ? h("p", { style: "margin-top: 1rem" }, h("strong", {}, "To improve: "), marking.advice)
        : null,
      h(
        "p.soft",
        { style: "margin-top: 0.75rem" },
        marking.by === "tutor" ? "Marked by the tutor." : "Marked by yourself.",
      ),
    );
  }

  advance() {
    const open = this.session.questions.findIndex(
      (question, index) => index > this.index && !question.feedback,
    );
    if (open >= 0) this.show(open);
    else this.drawNext();
  }

  // Summary ---------------------------------------------------------------------------------------

  /** @param {T.Summary} summary */
  drawSummary(summary) {
    app.situation.question = null;
    const { table } = summary;
    const cell = (/** @type {number} */ count, /** @type {string} */ text, alert = false) =>
      h("td", { class: alert && count > 0 ? "alert" : "" }, h("strong", {}, count), text);
    fill(
      this.page,
      h("h1", {}, `${this.title}: summary`),
      h("p.score", {}, `You reached ${points(summary.score)} of ${summary.total} points.`),
      h(
        "section.block-of-page",
        {},
        h("h2", {}, "Result for each learning goal"),
        h(
          "ul.goal-results",
          {},
          summary.goals.map((goal) =>
            h(
              "li",
              {},
              h("span", {}, goal.text),
              h(
                "div.bar",
                {},
                h(
                  "div.track",
                  { "aria-hidden": "true" },
                  h("div.fill", { style: `width: ${(100 * goal.score) / goal.total}%` }),
                ),
                h("span", {}, `${points(goal.score)} of ${goal.total}`),
              ),
            ),
          ),
        ),
      ),
      h(
        "section.block-of-page",
        {},
        h("h2", {}, "Confidence and result"),
        h(
          "table.confidence-table",
          {},
          h(
            "thead",
            {},
            h("tr", {}, h("td"), h("th", { scope: "col" }, "Right"), h("th", { scope: "col" }, "Wrong")),
          ),
          h(
            "tbody",
            {},
            h(
              "tr",
              {},
              h("th", { scope: "row" }, "You were sure"),
              cell(table.sure_right, "secure knowledge"),
              cell(table.sure_wrong, "revisit these first", true),
            ),
            h(
              "tr",
              {},
              h("th", { scope: "row" }, "You were unsure"),
              cell(table.unsure_right, "worth consolidating"),
              cell(table.unsure_wrong, "known gaps"),
            ),
          ),
        ),
      ),
      summary.revisit.length > 0
        ? h(
            "section.block-of-page",
            {},
            h("h2", {}, "Points to revisit"),
            h(
              "ol.revisit",
              {},
              summary.revisit.map((point) => this.drawRevisit(point)),
            ),
          )
        : h("p.block-of-page", {}, "All answers were right, and you were sure of them."),
      this.session.mode === "quiz" && !openPackage().parts.includes("practice")
        ? h(
            "section.block-of-page",
            { id: "second-session" },
            h("h2", {}, "Second session: R practice"),
            h(
              "p",
              {},
              `In about ${openPackage().manifest.minutes.practice} minutes, you apply the concept to real data in R. After a break of a day or more, you will remember it better.`,
            ),
            h(
              "div.actions",
              { style: "margin-top: 1rem" },
              h(
                "button.button.primary",
                { type: "button", onclick: () => go("package", this.id, "practice") },
                "Go to the R practice",
              ),
            ),
          )
        : null,
      h(
        "div.actions.block-of-page",
        {},
        h("button.button", { type: "button", onclick: () => this.show(0) }, "Look at my answers"),
        h(
          "button.button",
          { type: "button", id: "again", onclick: () => this.restart() },
          this.session.mode === "quiz" ? "Take the quiz again" : "Start a new refresher",
        ),
        h("button.button.plain", { type: "button", onclick: () => go() }, "Back to the library"),
      ),
    );
    byId("desk").scrollTo({ top: 0 });
  }

  /** @param {T.Summary["revisit"][number]} point */
  drawRevisit(point) {
    const reason = point.correct
      ? "Right, although you were unsure."
      : point.sure
        ? "Wrong, although you were sure."
        : "Wrong, and you were unsure.";
    const index = this.session.questions.findIndex((question) => question.id === point.question);
    return h(
      "li",
      {},
      rendered("div.prompt", point.prompt),
      h("p.soft", {}, reason),
      h(
        "div.actions",
        {},
        h(
          "a",
          { href: `#/package/${this.id}/${point.review.part}/${point.review.section}` },
          `Read again: ${point.review.title}`,
        ),
        h("button.button.plain.small", { type: "button", onclick: () => this.show(index) }, "Show my answer"),
      ),
    );
  }

  async restart() {
    this.session = await api.openSession(this.id, this.session.mode, true);
    this.entries.clear();
    if (this.session.mode === "refresh") this.drawRecall();
    else this.show(0);
  }

  // Keyboard --------------------------------------------------------------------------------------

  /** Letters choose an option, digits a confidence, Enter goes on. @param {KeyboardEvent} event */
  pressKey(event) {
    if (!this.page.querySelector(".question")) {
      if (!this.page.isConnected || !/\/(quiz|refresher)$/.test(location.hash))
        removeEventListener("keydown", this.keys);
      return;
    }
    const target = /** @type {HTMLElement} */ (event.target);
    const typing = target.closest("input, textarea, select, #tutor");
    if (event.ctrlKey || event.altKey || event.metaKey) return;
    if (event.key === "Enter") {
      if (target.closest("button, a, summary, textarea, #tutor")) return;
      const button = this.page.querySelector("#next, #check:not(:disabled)");
      if (button instanceof HTMLButtonElement) {
        event.preventDefault();
        button.click();
      }
      return;
    }
    if (typing || this.question.feedback) return;
    const option = this.question.options[event.key.toLowerCase().charCodeAt(0) - 97];
    const confidence = CONFIDENCE[Number(event.key) - 1];
    if (event.key.length === 1 && option) this.entry.answer = option.id;
    else if (confidence) this.entry.confidence = confidence[0];
    else return;
    event.preventDefault();
    this.draw();
  }
}
