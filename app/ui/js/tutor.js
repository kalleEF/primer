// @ts-check
/** The tutor panel: conversation, suggestions and questions about a passage or a step in R. */

import { api, stop } from "./api.js";
import { app, listen, PARTS, problemBox } from "./app.js";
import { byId, fill, h, rendered, symbol } from "./dom.js";
import { connectCites } from "./evidence.js";

/** @import * as T from "./types.js" */

const panel = byId("tutor");
const askSelection = byId("ask-selection");

/** Suggestions for each part. A quiz question gets suggestions that leave the answer open. */
const SUGGESTIONS = /** @type {Record<string, string[]>} */ ({
  overview: ["What should I pay most attention to?", "How does this relate to what I know about regression?"],
  explainer: [
    "Explain this section in other words.",
    "Give me an example from public health.",
    "Check my understanding of this section.",
  ],
  toy: [
    "What does the figure show at the moment?",
    "Which experiment should I try next?",
    "Explain the R script step by step.",
  ],
  case: [
    "What do these numbers mean in plain words?",
    "What can this study not tell us?",
    "Check my understanding of this example.",
  ],
  quiz: ["Give me a hint without the answer.", "Which section helps with this question?"],
  practice: [
    "Explain the code of this section line by line.",
    "What should I look for in the output?",
    "Give me a hint for the next task.",
  ],
  answered: ["Explain why the other answers are wrong.", "Give me a similar question."],
});

/**
 * What a question refers to: a selected passage, or a step of the practice with its output.
 *
 * @typedef {{ text: string, step: T.AttachedStep | null }} Subject
 */

/**
 * Conversation about one package. It has a page of its own in the panel, so a reply goes on while the
 * learner looks at another package.
 */
class Talk {
  /** @param {string} id */
  constructor(id) {
    this.id = id;
    /** @type {T.Message[]} */
    this.messages = [];
    /** Number of messages at the beginning that the tutor no longer knows. */
    this.forgotten = 0;
    /** @type {Subject | null} */
    this.subject = null;
    this.running = false;
    /** Number of questions so far, which tells the running reply from the next. */
    this.asked = 0;
    /** Whether the stored conversation has changed since it was read. */
    this.outdated = true;

    this.log = h("div.messages", { role: "log", "aria-label": "Conversation" });
    connectCites(this.log);
    this.chosen = h("div");
    this.context = h("span.soft");
    this.input = /** @type {HTMLTextAreaElement} */ (
      h("textarea", {
        id: "question-for-tutor",
        "aria-label": "Question for the tutor",
        placeholder: "What is unclear?",
        onkeydown: (/** @type {KeyboardEvent} */ event) => {
          if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
            event.preventDefault();
            this.ask(this.input.value);
          }
        },
      })
    );
    const press = () => {
      if (!this.running) return this.ask(this.input.value);
      const number = this.asked;
      return stop(
        () => api.stopTutor(this.id),
        () => this.running && this.asked === number,
      );
    };
    this.send = h("button.button.primary.small", { type: "button", id: "send", onclick: press }, "Ask");
    this.element = h(
      "div.talk",
      {},
      this.log,
      h("div.composer", {}, this.chosen, this.input, h("div.composer-foot", {}, this.context, this.send)),
    );
  }

  /** Reads the stored conversation. While a reply is written, this waits until it has ended. */
  async load() {
    if (!this.outdated || this.running) return;
    this.outdated = false;
    try {
      const { messages, forgotten } = await api.conversation(this.id);
      if (this.running) return;
      this.messages = messages;
      this.forgotten = forgotten;
      this.draw();
    } catch (error) {
      this.outdated = true;
      this.draw();
      throw error;
    }
  }

  // Messages --------------------------------------------------------------------------------------

  draw() {
    fill(this.log, this.messages.slice(0, this.forgotten).map(bubble));
    if (this.forgotten > 0) {
      this.log.append(
        h(
          "p.forgotten",
          {},
          "You have started a new quiz or refresher since then. The tutor no longer knows the messages above, so that it cannot give away an answer.",
        ),
      );
    }
    this.log.append(...this.messages.slice(this.forgotten).map(bubble));
    if (this.messages.length === 0) {
      this.log.append(
        h(
          "div.tutor-start",
          {},
          h(
            "p",
            {},
            "Ask about anything on this page. I explain first and then check whether it helped. For open quiz questions, I give hints.",
          ),
          h("p.soft", {}, "Tip: select a passage in the text to ask about exactly that."),
        ),
      );
    }
    this.log.append(this.suggestions());
    this.scrollToEnd();
  }

  scrollToEnd() {
    this.log.scrollTop = this.log.scrollHeight;
  }

  suggestions() {
    const key = suggestionsKey();
    return h(
      "div.suggestions",
      { "data-key": key },
      SUGGESTIONS[key].map((text) =>
        h("button.button.small", { type: "button", onclick: () => this.ask(text) }, text),
      ),
    );
  }

  /** Tells the learner what the tutor can see. */
  drawContext() {
    const { part, section } = app.situation;
    const place = part ? PARTS[part] : "Overview";
    this.context.textContent = `Sees: ${place}${section ? `, ${section}` : ""}`;
    const old = this.log.querySelector(".suggestions");
    if (old && old.getAttribute("data-key") !== suggestionsKey()) old.replaceWith(this.suggestions());
  }

  // Question --------------------------------------------------------------------------------------

  /** Attaches a passage or a step to the next question. @param {Subject | null} subject */
  choose(subject) {
    this.subject = subject;
    fill(
      this.chosen,
      subject
        ? h(
            "div.chosen",
            {},
            h("p", {}, subject.text, subject.step ? " (code and output are attached)" : ""),
            h(
              "button.icon-button",
              {
                type: "button",
                "aria-label": subject.step ? "Remove the attached step" : "Remove the selected passage",
                onclick: () => this.choose(null),
              },
              symbol("close"),
            ),
          )
        : null,
    );
  }

  /** @param {string} text */
  async ask(text) {
    const question = text.trim();
    const { subject } = this;
    if (question === "" || this.running) return;
    const about = subject?.text ?? null;
    const situation = {
      ...app.situation,
      selection: subject && !subject.step ? subject.text : null,
      step: subject?.step ?? null,
    };
    this.running = true;
    this.asked += 1;
    this.send.textContent = "Stop";
    this.input.value = "";
    this.choose(null);
    this.log.querySelectorAll(".tutor-start, .suggestions, .problem").forEach((part) => part.remove());

    const own = bubble({ author: "learner", text: question, selection: about, web: [], at: "" });
    const reply = h("div.message.tutor", {}, h("p.waiting", {}, "The tutor is thinking…"));
    this.log.append(own, reply);
    this.scrollToEnd();

    try {
      const answer = await api.askTutor(this.id, situation, question, (update) => {
        const { scrollHeight, scrollTop, clientHeight } = this.log;
        const follow = scrollHeight - scrollTop - clientHeight < 80;
        fill(
          reply,
          update.html
            ? rendered("div.reply", update.html)
            : h("p.waiting", {}, "The tutor is searching the web…"),
          webBox(update.web),
        );
        if (follow) this.scrollToEnd();
      });
      if (answer.text) {
        this.messages.push(
          { author: "learner", text: question, selection: about, web: [], at: answer.at },
          answer,
        );
        reply.replaceWith(bubble(answer));
      } else {
        // Stopped before the first word: the question goes back into the field.
        own.remove();
        reply.remove();
        this.restore(question, subject);
      }
    } catch (error) {
      own.remove();
      reply.replaceWith(problemBox(error));
      this.restore(question, subject);
    } finally {
      this.running = false;
      this.send.textContent = "Ask";
      this.log.append(this.suggestions());
      this.scrollToEnd();
    }
    await this.load();
  }

  /**
   * @param {string} question
   * @param {Subject | null} subject
   */
  restore(question, subject) {
    if (this.input.value === "") this.input.value = question;
    if (this.subject === null) this.choose(subject);
  }

  /** Asks before the conversation is deleted, because it cannot be brought back. */
  confirmClear() {
    if (this.running || this.messages.length === 0) return;
    this.log.querySelector(".confirm")?.remove();
    const keep = h("button.button.small", { type: "button", onclick: () => box.remove() }, "Keep it");
    const box = h(
      "div.confirm",
      { role: "group", "aria-label": "Delete the conversation" },
      h("p", {}, "Delete this conversation? The tutor then starts without any memory of it."),
      h(
        "div.actions",
        {},
        h("button.button.small", { type: "button", onclick: () => this.clear() }, "Delete it"),
        keep,
      ),
    );
    this.log.append(box);
    this.scrollToEnd();
    keep.focus();
  }

  async clear() {
    await api.clearConversation(this.id);
    this.messages = [];
    this.forgotten = 0;
    this.draw();
    this.input.focus();
  }
}

/** Suggestions that fit what is on screen. */
function suggestionsKey() {
  const { part, question } = app.situation;
  if (part !== "quiz") return part ?? "overview";
  if (question === null) return "overview";
  return document.querySelector(`[data-question="${question}"] .result`) ? "answered" : "quiz";
}

/** @param {T.Message} message */
function bubble(message) {
  if (message.author === "learner") {
    return h(
      "div.message.learner",
      {},
      message.selection ? h("div.about", {}, message.selection) : null,
      message.text,
    );
  }
  return h("div.message.tutor", {}, rendered("div.reply", message.text), webBox(message.web));
}

/** @param {T.WebUse[]} web */
function webBox(web) {
  if (web.length === 0) return null;
  return h(
    "div.web",
    {},
    h("strong", {}, "This reply used the web"),
    h(
      "ul",
      {},
      web.map((use) =>
        use.kind === "search"
          ? h("li", {}, `Searched for "${use.value}"`)
          : h(
              "li",
              {},
              "Read ",
              use.value.startsWith("https://") ? h("a", { href: use.value }, shorten(use.value)) : use.value,
            ),
      ),
    ),
  );
}

/** @param {string} url */
function shorten(url) {
  const text = url.replace(/^https:\/\/(www\.)?/, "");
  return text.length > 60 ? `${text.slice(0, 57)}…` : text;
}

// Panel -------------------------------------------------------------------------------------------

/** Conversations of all packages that were opened since the start. @type {Map<string, Talk>} */
const talks = new Map();

/** Conversation in the panel. @type {Talk | null} */
let talk = null;

const place = h("div.talk");
panel.append(
  h(
    "div.tutor-head",
    {},
    h("h2", {}, "Tutor"),
    h(
      "div",
      { style: "display: flex" },
      h(
        "button.icon-button",
        {
          type: "button",
          id: "clear-conversation",
          title: "Delete the conversation",
          "aria-label": "Delete the conversation",
          onclick: () => talk?.confirmClear(),
        },
        symbol("trash"),
      ),
      h(
        "button.icon-button",
        {
          type: "button",
          title: "Close",
          "aria-label": "Close the tutor",
          onclick: () => toggleTutor(false),
        },
        symbol("close"),
      ),
    ),
  ),
  place,
);

/**
 * Opens or closes the panel.
 *
 * @param {boolean} open
 */
export function toggleTutor(open) {
  const changed = panel.hidden === open;
  panel.hidden = !open;
  const button = document.getElementById("tutor-switch");
  button?.setAttribute("aria-expanded", String(open));
  if (open) {
    drawContext();
    talk?.scrollToEnd();
    talk?.input.focus();
  } else if (changed) {
    button?.focus({ preventScroll: true });
  }
}

export function tutorIsOpen() {
  return !panel.hidden;
}

/** Shows the conversation of the open package. */
export async function connectTutor() {
  const id = app.package?.manifest.id;
  if (!id) return;
  const next = talks.get(id) ?? new Talk(id);
  talks.set(id, next);
  if (next !== talk) {
    talk = next;
    fill(place, next.element);
    next.scrollToEnd();
  }
  next.drawContext();
  await next.load();
}

/** Tells the learner what the tutor can see. */
export function drawContext() {
  talk?.drawContext();
}

listen("new-session", async (/** @type {string} */ id) => {
  const affected = talks.get(id);
  if (!affected) return;
  affected.outdated = true;
  await affected.load();
});

// Questions about a passage -----------------------------------------------------------------------

/** Texts that the learner can ask about. */
const SUITABLE = ".prose, .prompt, .explanation, .script, .output, .reply";

let selected = "";

/**
 * Whether a selection contains anything of the step for own data, which stays on this computer.
 *
 * @param {Range} range
 */
function touchesOwnData(range) {
  const { commonAncestorContainer: root } = range;
  const element = root instanceof Element ? root : root.parentElement;
  if (element?.closest(".cell.own-data")) return true;
  // A selection of a whole paragraph ends at the start of the next element. The copy of its content
  // then holds this element without any text.
  return [...range.cloneContents().querySelectorAll(".cell.own-data")].some(
    (cell) => cell.textContent?.trim() !== "",
  );
}

document.addEventListener("selectionchange", () => {
  const selection = getSelection();
  const text = selection?.toString().trim() ?? "";
  const node = selection?.anchorNode;
  const element = node instanceof Element ? node : node?.parentElement;
  const suitable = text.length >= 3 && element?.closest(SUITABLE) && !touchesSelection(selection);
  if (!suitable || !selection || selection.rangeCount === 0) {
    askSelection.hidden = true;
    return;
  }
  selected = text;
  const box = selection.getRangeAt(0).getBoundingClientRect();
  askSelection.hidden = false;
  const { width, height } = askSelection.getBoundingClientRect();
  askSelection.style.left = `${Math.min(Math.max(8, box.left), innerWidth - width - 8)}px`;
  askSelection.style.top = `${box.bottom + height + 16 < innerHeight ? box.bottom + 8 : Math.max(8, box.top - height - 8)}px`;
});

/** @param {Selection | null} selection */
function touchesSelection(selection) {
  for (let index = 0; index < (selection?.rangeCount ?? 0); index += 1) {
    if (selection && touchesOwnData(selection.getRangeAt(index))) return true;
  }
  return false;
}

// The selection has to survive the click.
askSelection.addEventListener("pointerdown", (event) => event.preventDefault());
askSelection.addEventListener("click", () => {
  talk?.choose({ text: selected, step: null });
  getSelection()?.removeAllRanges();
  toggleTutor(true);
});
byId("desk").addEventListener("scroll", () => {
  askSelection.hidden = true;
});

/**
 * Other views ask here: `about` is a passage or the name of a step, `step` its code and output, and
 * `text` a question that is asked at once.
 */
listen("ask", (/** @type {{ about?: string, step?: T.AttachedStep, text?: string }} */ request) => {
  if (request.about) talk?.choose({ text: request.about, step: request.step ?? null });
  toggleTutor(true);
  if (request.text) talk?.ask(request.text);
});
