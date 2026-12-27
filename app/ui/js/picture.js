// @ts-check
/** Shows a figure larger. On a phone, its letters would otherwise be too small to read. */

import { h, symbol } from "./dom.js";

/** Figures that are at least this wide on the page need no help, in pixels. */
const WIDE_ENOUGH = 620;

const box = h("div.large-picture", { tabindex: 0 });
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

// A tap beside the figure closes it as well
dialog.addEventListener("click", (event) => {
  if (event.target === dialog) dialog.close();
});

document.addEventListener("click", ({ target }) => {
  if (!(target instanceof HTMLImageElement) || target.clientWidth >= WIDE_ENOUGH) return;
  if (!target.closest(".prose, .output")) return;
  box.replaceChildren(h("img", { src: target.src, alt: target.alt }));
  dialog.showModal();
});
