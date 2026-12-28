// @ts-check
/** What completes a primer, and what this opens: its entry on the cheat sheet, and the primers behind it. */

import { address } from "./app.js";
import { h } from "./dom.js";
import { inWords } from "./tree.js";

/** @import * as T from "./types.js" */

/** Share of the points that passes the quiz, in per cent. The program decides; this is for the texts. */
export const PASS = 75;

/** A share in per cent, rounded down, so that 74.9 never looks like a pass. @param {number} share */
export function percent(share) {
  return Math.floor(share * 100 + 1e-6);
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

/** What a completed primer has opened. @param {T.CompletionView} view @param {string} id */
export function openedNote({ section, opened }, id) {
  return h(
    "div.opened",
    {},
    h(
      "p",
      {},
      "This primer is completed, and its entry on the cheat sheet is open: ",
      h("a", { href: address("sheet", section.id, id) }, section.title),
      ".",
    ),
    opened.length > 0
      ? h(
          "p",
          {},
          "In the skill tree, it leads to ",
          opened.flatMap((primer, index) => [
            index === 0 ? "" : index === opened.length - 1 ? " and " : ", ",
            h("a", { href: address("package", primer.id) }, primer.title),
          ]),
          ".",
        )
      : null,
  );
}

/** The same in one sentence, for a message at the edge of the window. @param {T.CompletionView} view */
export function openedMessage({ section, opened }) {
  const next =
    opened.length > 0 ? ` You can go on with ${inWords(opened.map((primer) => primer.title))}.` : "";
  return `This primer is completed. Its entry on the cheat sheet “${section.title}” is open.${next}`;
}
