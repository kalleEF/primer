// @ts-check
/** Shows a figure larger. On a phone, its letters would otherwise be too small to read. */

import { h, symbol } from "./dom.js";

/** Figures that are at least this wide on the page need no help, in pixels. */
const WIDE_ENOUGH = 620;

const box = h("div.large-picture", { tabindex: 0, role: "group", "aria-label": "Enlarged figure" });
const dialog = /** @type {HTMLDialogElement} */ (
  h(
    "dialog",
    { id: "picture", "aria-label": "Figure" },
    h(
      "button.icon-button",
      { type: "button", "aria-label": "Close the figure", onclick: () => dialog.close() },
      symbol("close"),
    ),
    box,
  )
);
document.body.append(dialog);

/** @param {HTMLImageElement} picture */
function enlarge(picture) {
  box.replaceChildren(h("img", { src: picture.src, alt: picture.alt }));
  dialog.showModal();
}

/** Adds a button to each figure that does the same as a tap on it. It appears on narrow screens. @param {Element} root */
export function addEnlargers(root) {
  for (const picture of root.querySelectorAll("img")) {
    const onclick = () => enlarge(picture);
    picture.after(h("button.enlarger", { type: "button", onclick }, "Enlarge the figure"));
  }
}

// A tap beside the figure closes it as well, and so does another page
dialog.addEventListener("click", ({ target }) => {
  if (!(target instanceof HTMLImageElement)) dialog.close();
});
addEventListener("hashchange", () => dialog.close());

document.addEventListener("click", ({ target }) => {
  if (!(target instanceof HTMLImageElement) || target.clientWidth >= WIDE_ENOUGH) return;
  if (target.closest(".prose, .output")) enlarge(target);
});
