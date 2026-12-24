// @ts-check
/** The tutor panel: conversation, suggestions and questions about a passage or a step in R. */

import { api } from "./api.js";
import { app, asProblem, listen, notify, PARTS, problemBox } from "./app.js";
import { byId, h, rendered, symbol } from "./dom.js";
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

/** @type {{ id: string | null, messages: T.Message[], subject: Subject | null, running: boolean }} */
const state = { id: null, messages: [], subject: null, running: false };

const messages = h("div.messages", { role: "log", "aria-label": "Conversation" });
const chosen = h("div");
const context = h("span.soft");
const input = /** @type {HTMLTextAreaElement} */ (
  h("textarea", {
    id: "question-for-tutor",
    "aria-label": "Question for the tutor",
    placeholder: "What is unclear?",
    onkeydown: (/** @type {KeyboardEvent} */ event) => {
      if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
        event.preventDefault();
        ask(input.value);
      }
    },
  })
);
const send = /** @type {HTMLButtonElement} */ (
  h("button.button.primary.small", { type: "button", id: "send" }, "Ask")
);
send.addEventListener("click", () => {
  if (state.running && state.id) api.stopTutor(state.id);
  else ask(input.value);
});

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
          title: "Start a new conversation",
          "aria-label": "Start a new conversation",
          onclick: clear,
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
  messages,
  h("div.composer", {}, chosen, input, h("div.composer-foot", {}, context, send)),
);
connectCites(messages);

/**
 * Opens or closes the panel.
 *
 * @param {boolean} open
 */
export function toggleTutor(open) {
  panel.hidden = !open;
  document.getElementById("tutor-switch")?.setAttribute("aria-expanded", String(open));
  if (open) {
    drawContext();
    if (messages.childElementCount === 0) draw();
    messages.scrollTop = messages.scrollHeight;
    input.focus();
  }
}

export function tutorIsOpen() {
  return !panel.hidden;
}

/** Loads the conversation of the open package. */
export async function connectTutor() {
  const id = app.package?.manifest.id ?? null;
  if (id !== state.id) {
    state.id = id;
    state.messages = [];
    choose(null);
    if (id) {
      try {
        const loaded = await api.conversation(id);
        if (state.id === id) state.messages = loaded;
      } catch (error) {
        notify(asProblem(error).message);
      }
    }
  }
  if (!state.running) draw();
  drawContext();
}

function draw() {
  messages.replaceChildren(...state.messages.map(bubble));
  if (state.messages.length === 0) {
    messages.append(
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
  messages.append(drawSuggestions());
  messages.scrollTop = messages.scrollHeight;
}

function drawSuggestions() {
  const { part, question } = app.situation;
  const answered =
    question !== null && document.querySelector(`[data-question="${question}"] .result`) !== null;
  const key =
    part === "quiz" && answered
      ? "answered"
      : part === "quiz" && question === null
        ? "overview"
        : (part ?? "overview");
  return h(
    "div.suggestions",
    {},
    SUGGESTIONS[key].map((text) =>
      h("button.button.small", { type: "button", onclick: () => ask(text) }, text),
    ),
  );
}

/** Tells the learner what the tutor can see. */
export function drawContext() {
  const { part, section } = app.situation;
  const place = part ? PARTS[part] : "Overview";
  context.textContent = `Sees: ${place}${section ? `, ${section}` : ""}`;
  const suggestions = messages.querySelector(".suggestions");
  if (suggestions && !state.running) suggestions.replaceWith(drawSuggestions());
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

/** @param {Subject | null} subject */
function choose(subject) {
  state.subject = subject;
  chosen.replaceChildren(
    ...(subject
      ? [
          h(
            "div.chosen",
            {},
            h("p", {}, subject.text, subject.step ? " (code and output are attached)" : ""),
            h(
              "button.icon-button",
              {
                type: "button",
                "aria-label": subject.step ? "Remove the attached step" : "Remove the selected passage",
                onclick: () => choose(null),
              },
              symbol("close"),
            ),
          ),
        ]
      : []),
  );
}

/** @param {string} text */
async function ask(text) {
  const question = text.trim();
  const { id, subject } = state;
  if (!id || question === "" || state.running) return;
  const about = subject?.text ?? null;
  const situation = {
    ...app.situation,
    selection: subject && !subject.step ? subject.text : null,
    step: subject?.step ?? null,
  };
  state.running = true;
  send.textContent = "Stop";
  input.value = "";
  choose(null);
  messages.querySelector(".tutor-start")?.remove();
  messages.querySelector(".suggestions")?.remove();
  messages.querySelector(".problem")?.remove();

  const own = bubble({ author: "learner", text: question, selection: about, web: [], at: "" });
  const reply = h("div.message.tutor", {}, h("p.waiting", {}, "The tutor is thinking…"));
  messages.append(own, reply);
  messages.scrollTop = messages.scrollHeight;

  try {
    const answer = await api.askTutor(id, situation, question, (update) => {
      const follow = messages.scrollHeight - messages.scrollTop - messages.clientHeight < 80;
      const box = webBox(update.web);
      reply.replaceChildren(
        update.html
          ? rendered("div.reply", update.html)
          : h("p.waiting", {}, "The tutor is searching the web…"),
        ...(box ? [box] : []),
      );
      if (follow) messages.scrollTop = messages.scrollHeight;
    });
    if (answer.text) {
      const learner = /** @type {T.Message} */ ({
        author: "learner",
        text: question,
        selection: about,
        web: [],
        at: answer.at,
      });
      if (state.id === id) state.messages.push(learner, answer);
      reply.replaceWith(bubble(answer));
    } else {
      // Stopped before the first word: the question goes back into the field.
      own.remove();
      reply.remove();
      restore(question, subject);
    }
  } catch (error) {
    own.remove();
    reply.replaceWith(problemBox(error));
    restore(question, subject);
  } finally {
    state.running = false;
    send.textContent = "Ask";
    if (state.id !== id) draw();
    else messages.append(drawSuggestions());
    messages.scrollTop = messages.scrollHeight;
  }
}

/**
 * @param {string} question
 * @param {Subject | null} subject
 */
function restore(question, subject) {
  if (input.value === "") input.value = question;
  if (state.subject === null) choose(subject);
}

async function clear() {
  if (!state.id || state.running || state.messages.length === 0) return;
  await api.clearConversation(state.id);
  state.messages = [];
  draw();
  input.focus();
}

// Questions about a passage -----------------------------------------------------------------------

let selected = "";

document.addEventListener("selectionchange", () => {
  const selection = getSelection();
  const text = selection?.toString().trim() ?? "";
  const node = selection?.anchorNode;
  const element = node instanceof Element ? node : node?.parentElement;
  const suitable =
    text.length >= 3 &&
    element?.closest(".prose, .prompt, .explanation, .script, .output, .reply") &&
    // The learner's own data stay on this computer.
    !element.closest(".cell.own-data");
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
// The selection has to survive the click.
askSelection.addEventListener("pointerdown", (event) => event.preventDefault());
askSelection.addEventListener("click", () => {
  choose({ text: selected, step: null });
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
  if (request.about) choose({ text: request.about, step: request.step ?? null });
  toggleTutor(true);
  if (request.text) ask(request.text);
});
