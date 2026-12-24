// @ts-check
/** State and functions that several views share. */

import { byId, h } from "./dom.js";

/** @import * as T from "./types.js" */

export const app = {
  /** @type {T.Start} */
  start: /** @type {any} */ (null),
  /** @type {T.PackageView | null} */
  package: null,
  /** What the learner has on screen. The tutor receives it with every question. */
  /** @type {T.Situation} */
  situation: nowhere(),
};

/** Situation before the learner has opened a part. @returns {T.Situation} */
export function nowhere() {
  return { part: null, section: null, selection: null, toy: null, question: null, step: null };
}

/** Names of the parts as they appear in the interface, in the order of learning. */
export const PARTS = /** @type {const} */ ({
  explainer: "Explainer",
  toy: "Toy example",
  case: "Real-world example",
  quiz: "Quiz",
  practice: "R practice",
});

/** Order in which the parts are meant to be worked through. */
export const ORDER = /** @type {T.Part[]} */ (Object.keys(PARTS));

/** Name of a part within a sentence. @param {T.Part} part */
export function partInSentence(part) {
  return part === "practice" ? "R practice" : PARTS[part].toLowerCase();
}

const events = new EventTarget();

/**
 * Tells other views that something has changed: `package`, `parts`, `theme`, `ask` or `selection`.
 *
 * @param {string} name
 * @param {unknown} [detail]
 */
export function announce(name, detail) {
  events.dispatchEvent(new CustomEvent(name, { detail }));
}

/**
 * @param {string} name
 * @param {(detail: any) => void} handler
 */
export function listen(name, handler) {
  events.addEventListener(name, (event) => handler(/** @type {CustomEvent} */ (event).detail));
}

/**
 * Address of a view.
 *
 * @param {...string} parts
 */
export function address(...parts) {
  return `#/${parts.map(encodeURIComponent).join("/")}`;
}

/**
 * Opens a view.
 *
 * @param {...string} parts
 */
export function go(...parts) {
  location.hash = address(...parts);
}

/** The open package. Views of a package are only drawn while there is one. */
export function openPackage() {
  if (!app.package) throw new Error("No package is open.");
  return app.package;
}

/**
 * Shows a short message at the edge of the window.
 *
 * @param {string} text
 */
export function notify(text) {
  const message = h("p.notice", {}, text);
  byId("notice").append(message);
  setTimeout(() => message.remove(), 6000);
}

/**
 * Turns an error of the program into a box with an explanation and advice.
 *
 * @param {unknown} error
 * @param {...HTMLElement} actions
 */
export function problemBox(error, ...actions) {
  const problem = asProblem(error);
  const advice = ADVICE[problem.kind];
  return h(
    "div.problem",
    { role: "alert" },
    h("p", {}, problem.message),
    advice ? advice() : null,
    actions.length > 0 ? h("div.actions", {}, ...actions) : null,
  );
}

/**
 * @param {unknown} error
 * @returns {T.Problem}
 */
export function asProblem(error) {
  if (error && typeof error === "object" && "message" in error) {
    return { kind: "kind" in error ? String(error.kind) : "other", message: String(error.message) };
  }
  return { kind: "other", message: String(error) };
}

/** @type {Record<string, () => HTMLElement>} */
const ADVICE = {
  git_missing: () =>
    h(
      "p",
      {},
      "Install Git for Windows from ",
      h("a", { href: "https://git-scm.com/downloads/win" }, "git-scm.com"),
      " and try again. You can also import a package from a ZIP file.",
    ),
  git: () =>
    h(
      "p",
      {},
      "Check your internet connection and the address in the settings. Git may open a window in which you sign in to GitHub.",
    ),
  tutor_missing: () =>
    h(
      "p",
      {},
      "Open PowerShell, run ",
      h("code", {}, "irm https://claude.ai/install.ps1 | iex"),
      " and try again. If Claude Code is installed in an unusual place, enter its path ",
      settingsLink(),
    ),
  tutor_sign_in: () =>
    h(
      "p",
      {},
      "Open PowerShell, run ",
      h("code", {}, "claude auth login"),
      " and sign in with your Claude account. Then try again.",
    ),
  tutor_outdated: () =>
    h("p", {}, "Open PowerShell, run ", h("code", {}, "claude update"), " and try again."),
  r_missing: () =>
    h(
      "p",
      {},
      "Install R for Windows from ",
      h("a", { href: "https://cran.r-project.org/bin/windows/base/" }, "cran.r-project.org"),
      " and try again. If R is installed in an unusual place, enter its folder ",
      settingsLink(),
    ),
  r_outdated: () =>
    h(
      "p",
      {},
      "Install the current version from ",
      h("a", { href: "https://cran.r-project.org/bin/windows/base/" }, "cran.r-project.org"),
      ". It can stay beside your older one. To choose between them, enter the folder ",
      settingsLink(),
    ),
};

/** Leads to the settings, or points down if they are open already. */
function settingsLink() {
  return location.hash === address("settings")
    ? "below."
    : h("span", {}, "in the ", h("a", { href: address("settings") }, "settings"), ".");
}

const DATE = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "long", year: "numeric" });

/** @param {string} date */
export function readableDate(date) {
  return DATE.format(new Date(date));
}

/**
 * Points without unnecessary decimals.
 *
 * @param {number} value
 */
export function points(value) {
  return String(Math.round(value * 100) / 100);
}

/**
 * Copies text to the clipboard.
 *
 * @param {string} text
 * @param {string} confirmation
 */
export async function copy(text, confirmation) {
  try {
    await navigator.clipboard.writeText(text);
    notify(confirmation);
  } catch {
    notify("Copying is not possible at the moment.");
  }
}
