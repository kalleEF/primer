// @ts-check
/** Quiz and refresher. The program marks every answer; this view only shows the results. */

import { api, stop } from "../api.js";
import {
  address,
  announce,
  app,
  asProblem,
  go,
  inBrowser,
  notify,
  openPackage,
  points,
  problemBox,
  scroller,
  showDone,
} from "../app.js";
import { openedNote, PASS, waitingNote } from "../completion.js";
import { byId, fill, h, rendered, symbol } from "../dom.js";
import { citeButtons, connectCites } from "../evidence.js";
import { radioGroup } from "../radios.js";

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

/** Pause after the last change before the input is saved, in milliseconds. */
const SAVE_DELAY = 600;

/**
 * @param {HTMLElement} page
 * @param {T.Mode} mode
 */
export async function quizView(page, mode) {
  const { id } = openPackage().manifest;
  const session = await api.openSession(id, mode, false);
  announce("new-session", id);
  return new SessionView(page, session);
}

/** Input that has not been submitted yet. @typedef {{ answer: string, confidence: T.Confidence | null }} Entry */

/**
 * The page stays in memory while the learner looks something up. A marking can therefore arrive when
 * the page is not on screen.
 */
class SessionView {
  /**
   * @param {HTMLElement} page
   * @param {T.Session} session
   */
  constructor(page, session) {
    this.page = page;
    this.manifest = openPackage().manifest;
    this.id = this.manifest.id;
    this.session = session;
    this.index = 0;
    /** What the page shows at the moment. @type {"nothing" | "recall" | "question" | "summary"} */
    this.place = "nothing";
    /** @type {Map<string, Entry>} */
    this.entries = new Map();
    /** Whether a command is running that answers at once. */
    this.busy = false;
    /** Question that the tutor is marking. @type {string | null} */
    this.marking = null;
    /** Number of markings so far, which tells the running one from the next. */
    this.markings = 0;
    /** Input that waits to be saved. @type {(() => Promise<unknown>) | null} */
    this.unsaved = null;
    /** @type {ReturnType<typeof setTimeout> | undefined} */
    this.timer = undefined;

    this.actions = h("div.actions");
    this.hints = h("div.hints");
    this.problem = h("div");
  }

  /** Called whenever the page appears. @param {boolean} fresh Whether the learner wants a new refresher. */
  async resume(fresh) {
    app.pressKey = (event) => this.pressKey(event);
    const { summary, mode, questions } = this.session;
    if (fresh && summary) {
      await this.restart();
    } else if (summary && this.place !== "question") {
      // Drawn each time, because its advice depends on the parts that are done
      this.drawSummary(summary);
    } else if (this.place !== "nothing") {
      this.report();
    } else if (mode === "refresh" && !questions.some((question) => question.feedback || question.draft)) {
      this.drawRecall();
    } else {
      this.drawNext();
    }
  }

  /** Tells the tutor what is on screen. */
  report() {
    if (!this.page.isConnected) return;
    app.situation.question = this.place === "question" ? this.question.id : null;
    announce("situation");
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
    if (next < 0 && this.session.summary) {
      this.drawSummary(this.session.summary);
      this.toTop();
    } else {
      this.show(Math.max(next, 0));
    }
  }

  /** @param {number} index */
  show(index) {
    this.save();
    this.index = index;
    this.draw();
    this.toTop();
  }

  toTop() {
    if (!this.page.isConnected) return;
    scroller().scrollTo({ top: 0 });
    byId("page").focus({ preventScroll: true });
  }

  // Input -----------------------------------------------------------------------------------------

  /** Saves the input shortly after the last change, so that it survives a restart. @param {() => Promise<unknown>} store */
  keep(store) {
    clearTimeout(this.timer);
    this.unsaved = store;
    this.timer = setTimeout(() => this.save(), SAVE_DELAY);
  }

  /** Saves the input at once. */
  async save() {
    clearTimeout(this.timer);
    const store = this.unsaved;
    this.unsaved = null;
    await store?.();
  }

  /** Called after each change of the input. */
  changed() {
    const { question, entry } = this;
    this.updateButtons();
    this.keep(() => api.saveDraft(this.id, this.session.mode, question.id, entry.answer, entry.confidence));
  }

  /** An answer can be submitted once there is an input and a confidence. */
  get ready() {
    return this.entry.answer.trim() !== "" && this.entry.confidence !== null && !this.busy;
  }

  updateButtons() {
    for (const button of this.actions.querySelectorAll("#check, #mark-myself")) {
      /** @type {HTMLButtonElement} */ (button).disabled = !this.ready;
    }
  }

  // Commands --------------------------------------------------------------------------------------

  /**
   * Runs a command for the question on screen and shows its result.
   *
   * @param {() => Promise<T.Session>} command
   */
  async run(command) {
    if (this.busy) return;
    this.busy = true;
    this.updateButtons();
    const { id } = this.question;
    try {
      await this.save();
      this.accept(await command(), id);
    } catch (error) {
      this.explain(error, id);
    } finally {
      this.busy = false;
      this.updateButtons();
    }
  }

  /**
   * Takes over the new state after a command for a question.
   *
   * @param {T.Session} session
   * @param {string} id
   */
  accept(session, id) {
    this.session = session;
    const onScreen = this.place === "question" && this.question.id === id;
    if (onScreen) {
      this.draw();
      this.focusOn(".result, .self-marking, #check");
      this.page.querySelector(".result .verdict")?.scrollIntoView({ block: "nearest" });
    } else if (this.place === "question") {
      this.page.querySelector(".steps")?.replaceWith(this.drawSteps());
    }
    if (session.summary && session.mode === "quiz") showDone(this.id, "quiz");
  }

  /**
   * Shows a problem below its question.
   *
   * @param {unknown} error
   * @param {string} id
   */
  explain(error, id) {
    if (this.place !== "question" || this.question.id !== id) {
      notify(asProblem(error).message, { lasting: true });
      return;
    }
    const box = problemBox(error);
    if (this.question.kind === "text" && asProblem(error).kind.startsWith("tutor")) {
      box.append(h("p", {}, "Your answer is saved. You can try again or mark it yourself with the rubric."));
    }
    fill(this.problem, box);
  }

  /** Leads the keyboard to an element that has just appeared. @param {string} selector */
  focusOn(selector) {
    const element = this.page.querySelector(selector);
    if (!this.page.isConnected || !(element instanceof HTMLElement)) return;
    if (!element.matches("button")) element.tabIndex = -1;
    element.focus({ preventScroll: true });
  }

  // Free recall -----------------------------------------------------------------------------------

  drawRecall() {
    this.place = "recall";
    const { recall, goals } = this.session;
    const text = /** @type {HTMLTextAreaElement} */ (
      h("textarea", {
        id: "recall",
        placeholder: "Definition, formula, an example, a pitfall…",
        value: recall.text,
        readonly: recall.compared,
        oninput: () => this.keep(() => api.saveRecall(this.id, text.value, false)),
      })
    );
    const compare = async () => {
      await this.save();
      this.session = await api.saveRecall(this.id, text.value, true);
      this.drawRecall();
      this.focusOn(".recall-goals");
    };
    const ask = () =>
      announce("ask", {
        text: `This is what I remember without looking:\n\n${text.value.trim()}\n\nWhat is missing or wrong, measured against the learning goals?`,
      });
    fill(
      this.page,
      h("h1", {}, this.title),
      h(
        "p.lead",
        {},
        `What do you remember about "${this.manifest.title}"? Take two minutes and write it down without looking anything up.`,
      ),
      h("div.field.recall.block-of-page", {}, h("label", { for: "recall" }, "From memory"), text),
      recall.compared
        ? h(
            "section.recall-goals",
            {},
            h("h2", {}, "Compare with the learning goals"),
            h(
              "ol.goals",
              {},
              goals.map((goal) => h("li", {}, goal.text)),
            ),
            h(
              "div.actions",
              { style: "margin-top: 1.5rem" },
              h(
                "button.button.primary",
                { type: "button", onclick: () => this.drawNext() },
                "Go to the questions",
              ),
              recall.text.trim() && !inBrowser()
                ? h("button.button", { type: "button", onclick: ask }, "Ask the tutor about gaps")
                : null,
            ),
          )
        : h(
            "div.actions",
            { style: "margin-top: 1.25rem" },
            h("button.button.primary", { type: "button", onclick: compare }, "Compare"),
          ),
    );
    this.report();
  }

  // Question --------------------------------------------------------------------------------------

  draw() {
    this.place = "question";
    const { question } = this;
    const body = h(
      "section.question",
      { "data-question": question.id },
      h("p.number", {}, `Question ${this.index + 1} of ${this.session.questions.length}`),
      rendered("div.prompt", question.prompt),
    );
    if (question.feedback) {
      if (question.kind === "choice") body.append(this.drawAnswered(question.feedback));
      this.drawResult(body, question.feedback);
    } else if (question.self_marking) {
      body.append(this.drawSelfMarking(question.self_marking));
    } else {
      this.drawOpen(body);
    }
    fill(this.page, h("h1", {}, this.title), this.drawSteps(), body);
    connectCites(body);
    this.report();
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

  /** @param {HTMLElement} body */
  drawOpen(body) {
    const { question } = this;
    if (question.kind === "choice") body.append(this.drawOptions());
    if (question.kind === "number") body.append(this.drawNumber());
    if (question.kind === "text") body.append(this.drawText());
    body.append(this.drawConfidence(), this.actions, this.hints, this.problem);
    this.drawActions();
    this.drawHints();
    fill(this.problem);
    const keys = {
      choice: "Keys: A, B, C … for the answer, 1 to 4 for how sure you are, Enter to check.",
      number: "Enter checks your answer.",
      text: "",
    }[question.kind];
    if (keys) body.append(h("p.soft.keys", {}, keys));
  }

  drawOptions() {
    const { question, entry } = this;
    const buttons = question.options.map((option, index) =>
      h(
        "button.option",
        { type: "button", "data-option": option.id },
        h("span.key", { "aria-hidden": "true" }, letter(index)),
        rendered("div", option.text),
      ),
    );
    const group = radioGroup("div.options", "Options", buttons, {
      chosen: question.options.findIndex((option) => option.id === entry.answer),
      onChoose: (index) => {
        entry.answer = question.options[index].id;
        this.changed();
      },
    });
    this.chooseOption = group.choose;
    return group.element;
  }

  /** Options after the answer, each with its explanation. @param {T.Feedback} feedback */
  drawAnswered(feedback) {
    return h(
      "ul.options",
      {},
      this.question.options.map((option, index) => {
        const result = feedback.options.find((entry) => entry.id === option.id);
        const selected = option.id === feedback.outcome.answer.value;
        const state = result?.correct ? "right" : selected ? "wrong" : "";
        const note = [selected ? "Your answer" : "", result?.correct ? "Correct answer" : ""];
        const words = note.filter(Boolean).join(". ");
        return h(
          "li.option",
          { class: state, "data-option": option.id },
          h("span.key", { "aria-hidden": "true" }, letter(index)),
          h(
            "div",
            {},
            words ? h("p.soft.whose", {}, words) : null,
            rendered("div", option.text),
            state
              ? rendered("div.why", result?.text ?? "")
              : h(
                  "details.answer",
                  {},
                  h("summary", {}, "Why this is not the answer"),
                  rendered("div", result?.text ?? ""),
                ),
          ),
        );
      }),
    );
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
          this.changed();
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
        placeholder: "A few sentences are enough.",
        readonly: this.marking === this.question.id,
        oninput: () => {
          entry.answer = field.value;
          this.changed();
        },
      })
    );
    return h("div.text-answer", {}, field);
  }

  drawConfidence() {
    const { entry } = this;
    const name = "How sure are you?";
    const buttons = CONFIDENCE.map(([value, words]) =>
      h("button", { type: "button", "data-confidence": value }, words),
    );
    const group = radioGroup("div.scale", name, buttons, {
      chosen: CONFIDENCE.findIndex(([value]) => value === entry.confidence),
      onChoose: (index) => {
        entry.confidence = CONFIDENCE[index][0];
        this.changed();
      },
    });
    this.chooseConfidence = group.choose;
    return h("div.confidence", {}, h("p", {}, name), group.element);
  }

  drawActions() {
    const { question } = this;
    const button = (
      /** @type {string} */ id,
      /** @type {string} */ text,
      /** @type {() => void} */ onclick,
    ) => {
      const main = id === "check" || (id === "mark-myself" && inBrowser());
      return h("button.button", { type: "button", id, class: main ? "primary" : "", onclick }, text);
    };
    if (this.marking === question.id) {
      const number = this.markings;
      const running = () => this.marking !== null && this.markings === number;
      fill(
        this.actions,
        h("p.soft", { role: "status" }, "The tutor is reading your answer…"),
        button("stop-marking", "Stop", () => stop(() => api.stopMarking(this.id), running)),
      );
      return;
    }
    const text = question.kind === "text";
    const more = question.hints.length < question.hints_available;
    // Without the tutor, the learner compares the answer with the criteria
    const alone = text && inBrowser();
    fill(
      this.actions,
      alone
        ? button("mark-myself", "Compare with the criteria", () => this.reveal())
        : button("check", text ? "Let the tutor mark it" : "Check answer", () => this.submit()),
      text && !alone ? button("mark-myself", "Mark it myself", () => this.reveal()) : null,
      more
        ? h(
            "button.button.plain",
            { type: "button", id: "hint", onclick: () => this.openHint() },
            question.hints.length === 0 ? "Show a hint" : "Show the next hint",
          )
        : null,
    );
    this.updateButtons();
  }

  drawHints() {
    fill(
      this.hints,
      this.question.hints.map((hint, index) =>
        h("div.hint", {}, h("strong", {}, `Hint ${index + 1}`), rendered("div", hint)),
      ),
    );
    this.hints.hidden = this.question.hints.length === 0;
  }

  /** The input stays as it is, so only hints and buttons are drawn again. */
  async openHint() {
    const { question } = this;
    await this.save();
    this.session = await api.openHint(this.id, this.session.mode, question.id);
    if (this.question.id !== question.id) return;
    this.drawActions();
    this.drawHints();
    this.focusOn(".hint:last-child");
  }

  submit() {
    const { question, entry } = this;
    const { confidence } = entry;
    if (!this.ready || confidence === null) return;
    if (question.kind === "text") {
      this.letTutorMark(question.id, entry.answer, confidence);
      return;
    }
    const answer = { type: question.kind, value: entry.answer };
    this.run(() => api.answer(this.id, this.session.mode, question.id, answer, confidence));
  }

  /**
   * The learner can go on with other questions while the tutor is reading.
   *
   * @param {string} id
   * @param {string} answer
   * @param {T.Confidence} confidence
   */
  async letTutorMark(id, answer, confidence) {
    if (this.marking !== null) {
      notify("The tutor is still reading another answer. Your text is saved.");
      return;
    }
    this.marking = id;
    this.markings += 1;
    this.draw();
    try {
      await this.save();
      const session = await api.answerText(this.id, this.session.mode, id, answer, confidence);
      this.marking = null;
      this.accept(session, id);
      const marked = session.questions.findIndex((question) => question.id === id);
      const seen = this.page.isConnected && this.place === "question" && this.index === marked;
      if (!seen && session.questions[marked]?.feedback) {
        notify(
          `The tutor has marked your answer to question ${marked + 1} of the ${this.title.toLowerCase()}.`,
        );
      }
    } catch (error) {
      this.marking = null;
      if (this.place === "question" && this.question.id === id) this.draw();
      this.explain(error, id);
    }
  }

  reveal() {
    const { question, entry } = this;
    const { confidence } = entry;
    if (confidence === null) return;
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
          disabled: true,
          onclick: () => {
            const criteria = marking.rubric.map(({ id }) => ({ id, verdict: verdicts.get(id) ?? "missing" }));
            this.run(() => api.markOwnText(this.id, this.session.mode, question.id, criteria));
          },
        },
        "Save my marking",
      )
    );
    fill(this.problem);
    return h(
      "div.self-marking",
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
              { role: "radiogroup", "aria-label": "Your judgement" },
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
      this.problem,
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
    if (question.kind === "text") {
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
      {},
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
    if (feedback.model_answer) {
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
        citeButtons(feedback.claims),
        h(
          "a",
          { href: address("package", this.id, review.part, review.section) },
          `${verbOf(review.part)}: ${review.title}`,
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
        inBrowser()
          ? null
          : h(
              "button.button",
              { type: "button", onclick: () => announce("ask", {}) },
              "Discuss with the tutor",
            ),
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
    this.place = "summary";
    const { table } = summary;
    const practised = app.package?.manifest.id !== this.id || app.package.parts.includes("practice");
    const cell = (/** @type {number} */ count, /** @type {string} */ text, alert = false) =>
      h("td", { class: alert && count > 0 ? "alert" : "" }, h("strong", {}, count), text);
    fill(
      this.page,
      h("h1", {}, `${this.title}: summary`),
      h("p.score", {}, `You reached ${points(summary.score)} of ${summary.total} points.`),
      this.session.mode === "quiz" ? this.drawCompletion() : null,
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
      this.session.mode === "quiz" && !practised
        ? h(
            "section.block-of-page",
            { id: "second-session" },
            h("h2", {}, "Second session: R practice"),
            h(
              "p",
              {},
              `In about ${this.manifest.minutes.practice} minutes, you apply the concept to real data in R. After a break of a day or more, you will remember it better.`,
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
        h("button.button.plain", { type: "button", onclick: () => go() }, "Back to the skill tree"),
      ),
    );
    this.report();
  }

  /** What the result means for the cheat sheet. The program is asked, because an earlier quiz counts as well. */
  drawCompletion() {
    const place = h("div.completion");
    api.completion(this.id).then((view) => {
      const { quiz, practice, complete } = view.primer.completion;
      if (complete) place.append(openedNote(view));
      else if (!quiz) {
        place.append(
          h(
            "p",
            {},
            `This is not enough yet. You pass the quiz with ${PASS} per cent of the points. Go through the points below, and take it again.`,
          ),
        );
      } else if (!practice) {
        place.append(
          h(
            "p",
            {},
            `The quiz is passed. After the R practice, the entry of this primer on the cheat sheet “${view.section.title}” opens.${waitingNote(view.primer)}`,
          ),
        );
      }
    });
    return place;
  }

  /** @param {T.Summary["revisit"][number]} point */
  drawRevisit(point) {
    const reason = point.correct
      ? "Right, although you were unsure."
      : point.sure
        ? "Wrong, although you were sure."
        : "Wrong, and you were unsure.";
    const index = this.session.questions.findIndex((question) => question.id === point.question);
    const { part, section, title } = point.review;
    return h(
      "li",
      {},
      rendered("div.prompt", point.prompt),
      h("p.soft", {}, reason),
      h(
        "div.actions",
        {},
        h("a", { href: address("package", this.id, part, section) }, `${verbOf(part)}: ${title}`),
        h("button.button.plain.small", { type: "button", onclick: () => this.show(index) }, "Show my answer"),
      ),
    );
  }

  async restart() {
    this.session = await api.openSession(this.id, this.session.mode, true);
    this.entries.clear();
    this.unsaved = null;
    this.index = 0;
    announce("new-session", this.id);
    if (this.session.mode === "refresh") {
      this.drawRecall();
      this.toTop();
    } else {
      this.show(0);
    }
  }

  // Keyboard --------------------------------------------------------------------------------------

  /** Letters choose an option, digits a confidence, Enter goes on. @param {KeyboardEvent} event */
  pressKey(event) {
    const target = event.target instanceof Element ? event.target : document.body;
    if (this.place !== "question" || target.closest("#tutor, #evidence, #contents")) return;
    if (event.ctrlKey || event.altKey || event.metaKey || event.isComposing) return;
    if (event.key === "Enter") {
      // On a chosen option, Enter goes on. Everywhere else, buttons and links keep their own meaning.
      const chosen = target.closest('[role="radio"][aria-checked="true"]') && this.ready;
      if (!chosen && target.closest("button, a, summary, textarea")) return;
      const button = this.page.querySelector("#next, #check:not(:disabled)");
      if (button instanceof HTMLButtonElement) {
        event.preventDefault();
        button.click();
      }
      return;
    }
    if (this.question.feedback || target.closest("input, textarea") || event.key.length !== 1) return;
    const option = event.key.toLowerCase().charCodeAt(0) - 97;
    const confidence = Number(event.key) - 1;
    if (this.question.kind === "choice" && this.question.options[option]) this.chooseOption?.(option);
    else if (CONFIDENCE[confidence]) this.chooseConfidence?.(confidence);
    else return;
    event.preventDefault();
  }
}

/** Whoever starts with the quiz has not read the part yet. @param {T.Part} part */
function verbOf(part) {
  return app.package?.parts.includes(part) ? "Read again" : "Read";
}

/** Letter of an option. @param {number} index */
function letter(index) {
  return String.fromCharCode(65 + index);
}
