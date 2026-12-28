// @ts-check
/**
 * Where the learner has left each page. A place is the block at the top of the window and its distance
 * from there, so it stays right when the window, the size of the text or the page above it changes. The
 * link that led away belongs to it, so that the keyboard goes on from there.
 *
 * All places last until Primer is closed. Those in parts that are not done last longer, because phones
 * also close pages that the learner only wanted to leave for a moment.
 */

import { forget, remember, remembered, scroller } from "./app.js";

const KEY = "primer-places";

/** Number of places that outlast a visit. */
const MOST = 30;

/** Time in which pictures, letters and the frame of a toy example may still move the text, in milliseconds. */
const PATIENCE = 4000;

/** Number of times that the learner has scrolled, pressed a key or touched the page. */
let inputs = 0;
for (const name of ["wheel", "touchmove", "keydown", "pointerdown"]) {
  addEventListener(name, () => (inputs += 1), { capture: true, passive: true });
}

/**
 * The block by its identifier, or by its number on the page if it has none.
 *
 * @typedef {{ block: string | number, distance: number, lasting: boolean, link?: string | null }} Place
 */

/** Places by page, the latest one at the end. @type {Map<string, Place>} */
const places = new Map(fromLastVisit());

/** @returns {[string, Place][]} */
function fromLastVisit() {
  try {
    return JSON.parse(remembered(KEY) ?? "[]");
  } catch {
    return [];
  }
}

/** What can be at the top of the window: the parts of a page, of its text, and of the skill tree. */
const BLOCKS = "#page .view > *, #page .prose > *, #page .area, #page .area[open] > .tree-section";

const blocks = () => [...document.querySelectorAll(BLOCKS)];

/**
 * Notes the place on screen.
 *
 * @param {string} page
 * @param {boolean} lasting Whether it is worth keeping for the next visit.
 */
export function notePlace(page, lasting) {
  places.delete(page);
  const link = document.activeElement?.closest("#page a")?.getAttribute("href");
  if (scroller().scrollTop <= 0 && !link) return;
  const all = blocks();
  // A block encloses the blocks inside it, so the last fitting one is the closest one
  const top = all.findLast((entry) => {
    const { top, bottom } = entry.getBoundingClientRect();
    return top <= 0 && bottom > 0;
  });
  const block = top ?? all.find((entry) => entry.getBoundingClientRect().top > 0);
  if (!block) return;
  const { top: distance } = block.getBoundingClientRect();
  places.set(page, { block: block.id || all.indexOf(block), distance, lasting, link });
}

/** @param {string} page */
export const hasPlace = (page) => places.has(page);

/** Keeps the places for the next visit. */
export function storePlaces() {
  const lasting = [...places].filter(([, place]) => place.lasting).slice(-MOST);
  if (lasting.length > 0) remember(KEY, JSON.stringify(lasting));
  else forget(KEY);
}

/** Forgets all places. */
export function clearPlaces() {
  places.clear();
  forget(KEY);
}

/**
 * Goes to the place where the learner has left a page, or to its top.
 *
 * @param {string} page
 * @returns {HTMLElement | null} The link that led away from it.
 */
export function returnTo(page) {
  scroller().scrollTo({ top: 0 });
  const place = places.get(page);
  const view = document.querySelector("#page .view");
  if (!place || !view) return null;
  const before = inputs;
  // The text moves until the page is complete, and the learner may go on in the meantime
  const observer = new ResizeObserver(() => {
    if (view.isConnected && inputs === before) move(place);
    else observer.disconnect();
  });
  observer.observe(view);
  setTimeout(() => observer.disconnect(), PATIENCE);
  move(place);
  return place.link ? view.querySelector(`a[href="${CSS.escape(place.link)}"]`) : null;
}

/** @param {Place} place */
function move({ block, distance }) {
  const target = typeof block === "string" ? document.getElementById(block) : blocks()[block];
  if (target) scroller().scrollBy({ top: target.getBoundingClientRect().top - distance });
}
