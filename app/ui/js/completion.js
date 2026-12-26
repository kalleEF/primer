// @ts-check
/** What completes a primer, and where its section of the cheat sheet stands. */

import { address } from "./app.js";
import { h } from "./dom.js";

/** @import * as T from "./types.js" */

/** Share of the points that passes the quiz, in per cent. The program decides; this is for the texts. */
export const PASS = 75;

/** A share in per cent, rounded down, so that 74.9 never looks like a pass. @param {number} share */
export function percent(share) {
  return Math.floor(share * 100 + 1e-6);
}

/** Address of a section on the cheat sheet of its area. @param {T.CompletionView} view @param {string} id */
export function sheetAddress(view, id) {
  return address("sheet", view.area, id);
}

/**
 * The two conditions with their state.
 *
 * @param {string} id
 * @param {T.Completion} completion
 */
export function conditions(id, completion) {
  const { best_quiz, quiz, practice } = completion;
  const best = best_quiz === null ? "not taken yet" : `best result ${percent(best_quiz)} per cent`;
  /** @type {[boolean, string, string][]} */
  const rows = [
    [quiz, `Quiz with at least ${PASS} per cent of the points, ${best}`, "quiz"],
    [practice, `R practice, ${practice ? "done" : "not done yet"}`, "practice"],
  ];
  return h(
    "ul.conditions",
    {},
    rows.map(([done, text, part]) =>
      h(
        "li",
        {},
        h("span.tick", { class: done ? "done" : "", role: "img", "aria-label": done ? "met" : "open" }),
        done ? h("span", {}, text) : h("a", { href: address("package", id, part) }, text),
      ),
    ),
  );
}

/** Link to the section of a completed primer. @param {T.CompletionView} view @param {string} id */
export function openedNote(view, id) {
  return h(
    "p",
    {},
    "This primer is completed, and its section on the cheat sheet is open: ",
    h("a", { href: sheetAddress(view, id) }, view.title),
    ".",
  );
}
