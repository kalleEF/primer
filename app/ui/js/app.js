// @ts-check
/** State and functions that several views share. */

import { byId, h, symbol } from "./dom.js";

/** @import * as T from "./types.js" */

export const app = {
  /** @type {T.Start} */
  start: /** @type {any} */ (null),
  /** @type {T.PackageView | null} */
  package: null,
  /** What the learner has on screen. The tutor receives it with every question. */
  /** @type {T.Situation} */
  situation: nowhere(),
  /**
   * What the view on screen does with a key. Each view starts without one, so the keys of an earlier
   * view never act on a later one.
   *
   * @type {((event: KeyboardEvent) => void) | null}
   */
  pressKey: null,
  /** What the view on screen does when the learner scrolls. @type {(() => void) | null} */
  scroll: null,
  /** Remarks on passages that are wrong or unclear. @type {T.Remark[]} */
  remarks: [],
};

/** Whether this is the web app. It has no tutor and brings its own R. */
export const inBrowser = () => app.start.place === "browser";

/**
 * What scrolls: the desk beside the contents, or the whole page on a narrow screen. There, the browser
 * can hide its own bars while the learner reads.
 */
export function scroller() {
  const desk = byId("desk");
  const whole = getComputedStyle(desk).overflowY === "visible";
  return whole ? (document.scrollingElement ?? desk) : desk;
}

/** The project on GitHub, with the program for Windows, the packages and the skill. */
export const PROJECT = "https://github.com/kalleEF/primer";

/** Page with name and address of the provider. It belongs to the web app and also works without scripts. */
export const IMPRESSUM = "impressum.html";

/** Primer in the browser, without the tutor. */
export const WEB_APP = "https://kalleef.github.io/primer/";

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

/**
 * Small things that only this browser has to know, such as the place on a page. The browser may refuse
 * to store them, and then they are gone after the visit.
 *
 * @param {string} key
 * @returns {string | null}
 */
export function remembered(key) {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}

/** @param {string} key @param {string} value */
export function remember(key, value) {
  try {
    localStorage.setItem(key, value);
  } catch (error) {
    console.info(error);
  }
}

/** @param {string} key */
export function forget(key) {
  try {
    localStorage.removeItem(key);
  } catch (error) {
    console.info(error);
  }
}

/** Name of a part within a sentence. @param {T.Part} part */
export function partInSentence(part) {
  return part === "practice" ? "R practice" : PARTS[part].toLowerCase();
}

/** Text with a capital letter at its start. @param {string} text */
export function sentenceCase(text) {
  return text.charAt(0).toUpperCase() + text.slice(1);
}

/** Names as a list in a sentence. @param {string[]} names */
export function inWords(names) {
  const last = names[names.length - 1] ?? "";
  return names.length > 1 ? `${names.slice(0, -1).join(", ")} and ${last}` : last;
}

/** Titles as a list in a sentence. Some contain "and" themselves, so several stand in quotation marks. @param {string[]} titles */
export function titlesInWords(titles) {
  return inWords(titles.length > 1 ? titles.map((title) => `“${title}”`) : titles);
}

const events = new EventTarget();

/**
 * Tells other views that something has happened:
 *
 * - `ask`: a question for the tutor
 * - `loading-r`: the web app fetches R, with the bytes so far and altogether
 * - `parts`: a part was marked as done or open, or the plan has changed
 * - `progress`: progress from a file was added
 * - `remarks`: a remark was added, copied or deleted
 * - `situation`: the learner sees another question
 * - `new-session`: a quiz or refresher has started, and the tutor may have forgotten the conversation
 * - `theme`: colours or text size have changed
 * - `updated`: the library has new content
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
 * Splits the address on screen, such as `#/package/concentration-index/explainer/binary`. The section
 * `new` belongs to the refresher and starts another one. `#/tree/measuring-health-inequalities` leads to a
 * section of the skill tree, and `#/sheet/measuring-health-inequalities/concentration-index` to an entry of
 * its cheat sheet.
 */
export function readAddress() {
  const [name = "tree", id, part, section] = location.hash
    .replace(/^#\/?/, "")
    .split("/")
    .filter(Boolean)
    .map(decodeURIComponent);
  // Earlier versions had pages of their own for the library and the roadmap
  const view = name === "library" || name === "roadmap" ? "tree" : name;
  return { view, id, part, section };
}

/**
 * Opens a view.
 *
 * @param {...string} parts
 */
export function go(...parts) {
  location.hash = address(...parts);
}

/** Whether a primer waits for its foundations. Its overview can be read all the same. @param {T.PackageView} open */
export const isLocked = (open) => open.place.primer.state === "locked";

/** The open package. Views of a package are only drawn while there is one. */
export function openPackage() {
  if (!app.package) throw new Error("No package is open.");
  return app.package;
}

/**
 * Notes that a part is done, if its package is open. The program has already stored it.
 *
 * @param {string} id
 * @param {T.Part} part
 */
export function showDone(id, part) {
  const open = app.package;
  if (open?.manifest.id !== id || open.parts.includes(part)) return;
  open.parts = [...open.parts, part];
  announce("parts");
}

/**
 * Shows a message at the edge of the window. It disappears on its own, unless it is lasting.
 *
 * @param {string} text
 * @param {{ lasting?: boolean }} [options]
 * @returns The message.
 */
export function notify(text, { lasting = false } = {}) {
  const board = byId("notice");
  for (const other of board.children) if (other.textContent === text) other.remove();
  const message = h("div.notice", {}, h("p", {}, text));
  board.append(message);
  if (lasting) {
    const close = { type: "button", "aria-label": "Close the message", onclick: () => message.remove() };
    message.append(h("button.icon-button", close, symbol("close")));
  } else {
    setTimeout(() => message.remove(), 6000);
  }
  return message;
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
