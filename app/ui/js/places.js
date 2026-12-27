// @ts-check
/**
 * Where the learner has left each page. A place is the block at the top of the window and its distance
 * from there, so it stays right when the window or the size of the text changes.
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

// Otherwise the browser moves the page before its place is noted
history.scrollRestoration = "manual";

/** Number of times that the learner has scrolled, pressed a key or touched the page. */
let inputs = 0;
for (const name of ["wheel", "touchmove", "keydown", "pointerdown"]) {
  addEventListener(name, () => (inputs += 1), { capture: true, passive: true });
}

/** @typedef {{ block: number, distance: number, lasting: boolean }} Place */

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

const blocks = () => [...document.querySelectorAll("#page .view > *, #page .prose > *")];

/**
 * Notes the place on screen.
 *
 * @param {string} page
 * @param {boolean} lasting Whether it is worth keeping for the next visit.
 */
export function notePlace(page, lasting) {
  places.delete(page);
  if (scroller().scrollTop <= 0) return;
  const all = blocks();
  // The view encloses its text, so the last fitting block is the closest one
  const block = all.findLastIndex((entry) => {
    const { top, bottom } = entry.getBoundingClientRect();
    return top <= 0 && bottom > 0;
  });
  const next = block >= 0 ? block : all.findIndex((entry) => entry.getBoundingClientRect().top > 0);
  if (next < 0) return;
  places.set(page, { block: next, distance: all[next].getBoundingClientRect().top, lasting });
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

/** Goes to the place where the learner has left a page, or to its top. @param {string} page */
export function returnTo(page) {
  scroller().scrollTo({ top: 0 });
  const place = places.get(page);
  const view = document.querySelector("#page .view");
  if (!place || !view) return;
  const before = inputs;
  // The text moves until the page is complete, and the learner may go on in the meantime
  const observer = new ResizeObserver(() => {
    if (view.isConnected && inputs === before) move(place);
    else observer.disconnect();
  });
  observer.observe(view);
  setTimeout(() => observer.disconnect(), PATIENCE);
  move(place);
}

/** @param {Place} place */
function move({ block, distance }) {
  const target = blocks()[block];
  if (target) scroller().scrollBy({ top: target.getBoundingClientRect().top - distance });
}
