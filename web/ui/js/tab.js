// @ts-check
/**
 * One tab at a time. Each tab keeps the learner's files in its memory, so two of them would overwrite
 * each other's progress.
 */

import { IMPRESSUM } from "./app.js";
import { byId, h } from "./dom.js";

/** Name of the lock that the working tab holds. */
const LOCK = "primer";

/** Remembers through a new start of the page that the learner wants to work in this tab. */
const WANTED = "primer-use-this-tab";

/** Whether this tab was wanted before the page started again. The browser may refuse to say so. */
function wasWanted() {
  try {
    const wanted = sessionStorage.getItem(WANTED) !== null;
    sessionStorage.removeItem(WANTED);
    return wanted;
  } catch {
    return false;
  }
}

/** Whether another tab has taken over. Nothing may be stored from here any more. */
export let handedOver = false;

/** @param {string} title @param {string} text @param {HTMLElement[]} buttons */
const message = (title, text, buttons) =>
  h(
    "div.view",
    {},
    h("h1", {}, title),
    h("p.lead", {}, text),
    h("div.actions.block-of-page", {}, buttons),
    h("footer.foot", {}, h("a", { href: IMPRESSUM }, "Impressum")),
  );

/** The button that brings Primer to this tab. @param {string} style @param {string} label @param {() => void} onclick */
const useThisTab = (style, label, onclick) =>
  h(style, { type: "button", id: "use-this-tab", onclick }, label);

/**
 * Another tab has taken over, so this page is replaced by a message.
 *
 * @param {(() => void) | null} rescue Saves the progress as a file, if this browser could not store it.
 */
function showHandOver(rescue) {
  const goOn = () => {
    try {
      sessionStorage.setItem(WANTED, "yes");
    } catch (error) {
      console.info(error);
    }
    location.reload();
  };
  const title = "Primer has moved to another tab";
  const note = rescue
    ? message(
        title,
        "This browser could not store the last part of your progress, so the other tab does not have it. Save your progress as a file here. Then load this file in the settings of the other tab.",
        [
          h("button.button.primary", { type: "button", onclick: rescue }, "Save my progress as a file"),
          useThisTab("button.button", "Go on here without the last part", goOn),
        ],
      )
    : message(title, "Your progress is safe. Go on in the other tab, or bring Primer back to this one.", [
        useThisTab("button.button.primary", "Go on here", goOn),
      ]);
  document.body.replaceChildren(h("main", { id: "desk" }, h("div.sheet", {}, note)));
}

/**
 * Waits until this tab may work with the learner's files. If the browser has or allows no locks, it
 * cannot tell the tabs apart, and each one goes ahead.
 *
 * @param {() => (() => void) | null} onHandOver Runs when another tab takes over. If the last changes
 *   are not stored, it returns the function that saves them as a file.
 * @returns {Promise<void>}
 */
export function claimTab(onHandOver) {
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
              [useThisTab("button.button.primary", "Use this tab", () => ask({ steal: true }))],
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
          if (held) {
            handedOver = true;
            showHandOver(onHandOver());
          } else {
            console.info(error);
            resolve();
          }
        });
    };
    ask(wasWanted() ? { steal: true } : { ifAvailable: true });
  });
}
