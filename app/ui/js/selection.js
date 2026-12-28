// @ts-check
/** The two buttons beside a selected passage: ask the tutor, or mark it as wrong or unclear. */

import { announce, app, inBrowser } from "./app.js";
import { byId, h } from "./dom.js";
import { openRemark, placeOf } from "./remarks.js";

/** Texts that the learner can ask about. */
const SUITABLE = ".prose, .prompt, .explanation, .script, .output, .reply";

/** Texts that can be marked in addition: everything on a page of a package and on a cheat sheet. */
const MARKABLE = "#page .view, .sheet-entry";

const tools = byId("selection-tools");
const ask = byId("ask-selection");
const mark = byId("mark-selection");

/** The selected passage and where it stands. @type {{ range: Range, element: Element | null } | null} */
let selected = null;

/** Whether a finger or the mouse is on one of the buttons. A phone drops the selection before the click. */
let pressed = false;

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

/** @param {Selection} selection */
function hasOwnData(selection) {
  for (let index = 0; index < selection.rangeCount; index += 1) {
    if (touchesOwnData(selection.getRangeAt(index))) return true;
  }
  return false;
}

/** The formula to which a place belongs. @param {Node} node */
const formulaAround = (node) => (node instanceof Element ? node : node.parentElement)?.closest(".katex");

/**
 * Text of a passage. Each formula appears as a whole and in its source form, because its signs alone would
 * lose their order.
 *
 * @param {Range} range
 */
function textOf(range) {
  const passage = range.cloneRange();
  const [first, last] = [formulaAround(range.startContainer), formulaAround(range.endContainer)];
  if (first) passage.setStartBefore(first);
  if (last) passage.setEndAfter(last);
  // The copy stands on the page for a moment, because only then its text has the right lines
  const copy = h("div.copied-passage", {}, passage.cloneContents());
  const around = range.commonAncestorContainer;
  const parent = around instanceof Element ? around : around.parentElement;
  if (parent) copy.style.whiteSpace = getComputedStyle(parent).whiteSpace;
  for (const part of copy.querySelectorAll(".note, .cite, .enlarger")) part.remove();
  for (const formula of copy.querySelectorAll(".katex")) {
    const source = formula.querySelector("annotation")?.textContent;
    if (source) formula.replaceWith(`$${source}$`);
  }
  document.body.append(copy);
  const text = copy.innerText.trim();
  copy.remove();
  return text;
}

/** Shows the buttons beside the selected passage, or hides them if it offers nothing to ask or to mark. */
function show() {
  if (pressed) return;
  const selection = getSelection();
  const text = selection?.toString().trim() ?? "";
  const node = selection?.anchorNode;
  const element = (node instanceof Element ? node : node?.parentElement) ?? null;
  tools.hidden = true;
  if (!selection || selection.rangeCount === 0 || text.length < 3 || hasOwnData(selection)) return;
  const suitable = app.package !== null && element?.closest(SUITABLE);
  const canAsk = suitable && !inBrowser();
  const canMark = (suitable || element?.closest(MARKABLE)) && placeOf(element) !== null;
  if (!canAsk && !canMark) return;
  const box = selection.getRangeAt(0).getBoundingClientRect();
  if (box.bottom < 0 || box.top > innerHeight) return;
  selected = { range: selection.getRangeAt(0).cloneRange(), element };
  ask.hidden = !canAsk;
  mark.hidden = !canMark;
  tools.hidden = false;
  const { width, height } = tools.getBoundingClientRect();
  tools.style.left = `${Math.min(Math.max(8, box.left), innerWidth - width - 8)}px`;
  const below = box.bottom + 8;
  const top = below + height + 8 < innerHeight ? below : box.top - height - 8;
  tools.style.top = `${Math.max(8, top)}px`;
}

document.addEventListener("selectionchange", show);

/** Ends the work with the selected passage. */
function finish() {
  pressed = false;
  tools.hidden = true;
  getSelection()?.removeAllRanges();
}

// The selection has to survive the click.
tools.addEventListener("pointerdown", (event) => {
  event.preventDefault();
  pressed = true;
});
tools.addEventListener("mousedown", (event) => event.preventDefault());
// A finger can also leave the button without a click
addEventListener("pointercancel", () => (pressed = false));
addEventListener("pointerup", () => setTimeout(() => (pressed = false), 500));
ask.addEventListener("click", () => {
  if (selected) announce("ask", { about: textOf(selected.range) });
  finish();
});
mark.addEventListener("click", () => {
  if (!selected) return;
  const text = textOf(selected.range);
  const place = placeOf(selected.element);
  finish();
  if (place) openRemark(place, text);
});
// While the page moves, the buttons are hidden. They return as soon as it stands still, because a long
// passage or a selection with the keyboard scrolls the page as well.
let standsStill = 0;
document.addEventListener(
  "scroll",
  () => {
    tools.hidden = true;
    clearTimeout(standsStill);
    standsStill = window.setTimeout(show, 150);
  },
  { capture: true, passive: true },
);

/** Marks the selected passage, or without one the page on screen, or the part of it with an element. @param {Element | null} [element] */
export function markPage(element = null) {
  const passage = tools.hidden ? null : selected;
  const place = placeOf(passage?.element ?? element);
  if (place) openRemark(place, passage && textOf(passage.range));
}
