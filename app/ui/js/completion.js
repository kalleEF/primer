// @ts-check
/** What completes a primer, and what this opens: its entry on the cheat sheet, and the primers behind it. */

import { address, inWords, titlesInWords } from "./app.js";
import { h } from "./dom.js";

/** @import * as T from "./types.js" */

/** Share of the points that passes the quiz, in per cent. The program decides; this is for the texts. */
export const PASS = 75;

/** A share in per cent, rounded down, so that 74.9 never looks like a pass. @param {number} share */
export function percent(share) {
  return Math.floor(share * 100 + 1e-6);
}

/**
 * What completes a primer, with the state of each condition. A locked primer names its foundations first,
 * and its own pages have no links yet.
 *
 * @param {T.Primer} primer
 */
export function conditions({ id, state, completion, waits_for }) {
  const { best_quiz, quiz, practice } = completion;
  const best = best_quiz === null ? "not taken yet" : `best result ${percent(best_quiz)} per cent`;
  const row = (/** @type {boolean} */ done, /** @type {(string | HTMLElement)[]} */ ...text) =>
    h(
      "li",
      {},
      h("span.tick", { class: done ? "done" : "", role: "img", "aria-label": done ? "met" : "open" }),
      h("span", {}, text),
    );
  const own = (/** @type {boolean} */ done, /** @type {string} */ text, /** @type {T.Part} */ part) =>
    row(done, done || state === "locked" ? text : h("a", { href: address("package", id, part) }, text));
  return h(
    "ul.conditions",
    {},
    waits_for.map((other) =>
      row(false, "First: ", h("a", { href: address("package", other.id) }, other.title)),
    ),
    own(quiz, `Quiz with at least ${PASS} per cent of the points, ${best}`, "quiz"),
    own(practice, `R practice, ${practice ? "done" : "not done yet"}`, "practice"),
  );
}

/** The part that is still missing before a primer is completed. @param {T.Completion} completion @returns {"quiz" | "practice" | null} */
export function missingPart({ quiz, practice }) {
  if (!quiz) return "quiz";
  return practice ? null : "practice";
}

/** What a primer still needs, and who waits for it. @param {T.Primer} primer */
export function stillNeeded(primer) {
  const { quiz, practice } = primer.completion;
  const needed = [quiz ? null : `${PASS} per cent in the quiz`, practice ? null : "the R practice"].filter(
    (part) => part !== null,
  );
  return `To complete this primer, you still need ${inWords(needed)}.${waitingNote(primer)}`;
}

/** Who waits for a primer, as a further sentence. @param {T.Primer} primer */
export function waitingNote({ waiting }) {
  const names = waiting.map((other) => other.title);
  if (names.length === 0) return "";
  if (names.length > 2) return ` ${names.length} primers wait for it.`;
  return ` ${titlesInWords(names)} ${names.length === 1 ? "waits" : "wait"} for it.`;
}

/** What a completed primer has opened. @param {T.CompletionView} view */
export function openedNote({ section, primer, opened }) {
  return h(
    "div.opened",
    {},
    h(
      "p",
      {},
      "This primer is completed, and its entry on the cheat sheet is open: ",
      h("a", { href: address("sheet", section.id, primer.id) }, section.title),
      ".",
    ),
    opened.length > 0
      ? h(
          "p",
          {},
          "In the skill tree, it leads to ",
          opened.flatMap((other, index) => [
            index === 0 ? "" : index === opened.length - 1 ? " and " : ", ",
            h("a", { href: address("package", other.id) }, other.title),
          ]),
          ".",
        )
      : null,
  );
}

/** The same in one sentence, for a message at the edge of the window. @param {T.CompletionView} view */
export function openedMessage({ section, opened }) {
  const next =
    opened.length > 0 ? ` You can go on with ${titlesInWords(opened.map((primer) => primer.title))}.` : "";
  return `This primer is completed. Its entry on the cheat sheet “${section.title}” is open.${next}`;
}
