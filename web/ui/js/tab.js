// @ts-check
/**
 * One tab at a time. Each tab keeps the learner's files in its memory, so two of them would overwrite
 * each other's progress.
 */

import { byId, h } from "./dom.js";

/** Name of the lock that the working tab holds. */
const LOCK = "primer";

/** Remembers through a new start of the page that the learner wants to work in this tab. */
const WANTED = "primer-use-this-tab";

/** Whether another tab has taken over. Nothing may be stored from here any more. */
export let handedOver = false;

/** @param {string} title @param {string} text @param {string} action @param {() => void} onclick */
function message(title, text, action, onclick) {
  return h(
    "div.view",
    {},
    h("h1", {}, title),
    h("p.lead", {}, text),
    h(
      "div.actions.block-of-page",
      {},
      h("button.button.primary", { type: "button", id: "use-this-tab", onclick }, action),
    ),
  );
}

/** Another tab has taken over, so this page is replaced by a message. */
function handOver() {
  handedOver = true;
  const note = message(
    "Primer has moved to another tab",
    "Your progress is safe. Go on in the other tab, or bring Primer back to this one.",
    "Go on here",
    () => {
      sessionStorage.setItem(WANTED, "yes");
      location.reload();
    },
  );
  document.body.replaceChildren(h("main", { id: "desk" }, h("div.sheet", {}, note)));
}

/**
 * Waits until this tab may work with the learner's files. Without locks, the browser cannot tell the
 * tabs apart, and each one goes ahead.
 *
 * @returns {Promise<void>}
 */
export function claimTab() {
  if (!navigator.locks) return Promise.resolve();
  return new Promise((resolve) => {
    /** @param {LockOptions} options */
    const ask = (options) => {
      let held = false;
      navigator.locks
        .request(LOCK, options, (lock) => {
          if (!lock) {
            const note = message(
              "Primer is open in another tab",
              "It works in one tab at a time, so that no progress gets lost.",
              "Use this tab",
              () => ask({ steal: true }),
            );
            byId("page").replaceChildren(note);
            return null;
          }
          held = true;
          resolve();
          // The lock belongs to this tab until it is closed or another one takes it
          return new Promise(() => {});
        })
        .catch((error) => {
          if (held) handOver();
          else throw error;
        });
    };
    const wanted = sessionStorage.getItem(WANTED) !== null;
    sessionStorage.removeItem(WANTED);
    ask(wanted ? { steal: true } : { ifAvailable: true });
  });
}
