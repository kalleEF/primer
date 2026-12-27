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

/** Longest wait for the pictures of a page, in milliseconds. Without them, everything would still move. */
const PATIENCE = 1500;

/** @typedef {{ block: number, distance: number, lasting: boolean }} Place */

/** Places by address, the latest one at the end. @type {Map<string, Place>} */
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
 * @param {string} address
 * @param {boolean} lasting Whether it is worth keeping for the next visit.
 */
export function notePlace(address, lasting) {
  places.delete(address);
  if (scroller().scrollTop <= 0) return;
  const all = blocks();
  // The view encloses its text, so the last fitting block is the closest one
  const block = all.findLastIndex((entry) => {
    const { top, bottom } = entry.getBoundingClientRect();
    return top <= 0 && bottom > 0;
  });
  const next = block >= 0 ? block : all.findIndex((entry) => entry.getBoundingClientRect().top > 0);
  if (next < 0) return;
  places.set(address, { block: next, distance: all[next].getBoundingClientRect().top, lasting });
}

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

/** Goes to the place where the learner has left a page, or to its top. @param {string} address */
export async function returnTo(address) {
  scroller().scrollTo({ top: 0 });
  const place = places.get(address);
  if (!place) return;
  move(place);
  const pictures = [...document.querySelectorAll("#page img")].map((picture) =>
    /** @type {HTMLImageElement} */ (picture).decode().catch(() => {}),
  );
  const before = scroller().scrollTop;
  await Promise.race([Promise.all(pictures), new Promise((done) => setTimeout(done, PATIENCE))]);
  // The learner may have scrolled or opened another page in the meantime
  if (location.hash === address && scroller().scrollTop === before) move(place);
}

/** @param {Place} place */
function move({ block, distance }) {
  const target = blocks()[block];
  if (target) scroller().scrollBy({ top: target.getBoundingClientRect().top - distance });
}
