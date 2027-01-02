// @ts-check
/** Notes in the margin and the card with the complete evidence. */

import { announce, app, inBrowser, openPackage, readableDate } from "./app.js";
import { byId, h, rendered, symbol } from "./dom.js";

/** @import * as T from "./types.js" */

const BASIS = {
  full_text: "The passage was checked in the full text.",
  part: "The passage was checked in the parts of the source that were read.",
  abstract: "Only the abstract was available for the check.",
  computed: "Calculated for this package from the named source.",
};

/**
 * Adds a note to every supported passage and keeps the notes from overlapping.
 *
 * @param {HTMLElement} prose
 */
export function addNotes(prose) {
  for (const element of prose.querySelectorAll(".supported")) {
    const passage = /** @type {HTMLElement} */ (element);
    const ids = (passage.dataset.claims ?? "").split(" ").filter(Boolean);
    const note = createNote(ids);
    if (!note) continue;
    passage.after(note);
    const light = (/** @type {boolean} */ on) => () => {
      passage.classList.toggle("lit", on);
      note.classList.toggle("lit", on);
    };
    for (const target of [passage, note]) {
      target.addEventListener("pointerenter", light(true));
      target.addEventListener("pointerleave", light(false));
    }
    note.addEventListener("focus", light(true));
    note.addEventListener("blur", light(false));
  }

  const arrange = () => arrangeNotes(prose);
  new ResizeObserver(arrange).observe(prose);
  prose.addEventListener("toggle", arrange, true);
  document.fonts.ready.then(arrange);
}

/**
 * Names the evidence for some statements in a few words. The result is null without a source.
 *
 * @param {string[]} ids
 */
function nameEvidence(ids) {
  const view = openPackage();
  const claims = ids.flatMap((id) => view.claims.find((claim) => claim.id === id) ?? []);
  const places = claims.flatMap((claim) => claim.support);
  if (places.length === 0) return null;
  const [first] = places;
  const source = view.sources.find((entry) => entry.id === first.source);
  const others = new Set(places.map((place) => place.source)).size - 1;
  const names = `${source?.short ?? first.source}${others > 0 ? ` and ${others} more` : ""}`;
  // A number of our own must not look as if the source had published it
  const computed = claims.some((claim) => claim.basis === "computed");
  return {
    claims,
    label: computed ? "Own calculation" : names,
    place: computed ? `from ${names}` : first.locator,
  };
}

/** Buttons with the evidence for some statements. The same source gets one button. @param {string[]} ids */
export function citeButtons(ids) {
  /** @type {Map<string, string[]>} */
  const groups = new Map();
  for (const id of ids) {
    const label = nameEvidence([id])?.label ?? id;
    groups.set(label, [...(groups.get(label) ?? []), id]);
  }
  return [...groups].map(([label, claims]) =>
    h("button.cite", { type: "button", "data-claims": claims.join(" ") }, label),
  );
}

/** @param {string[]} ids */
function createNote(ids) {
  const evidence = nameEvidence(ids);
  if (!evidence) return null;
  const { claims, label, place } = evidence;
  return h(
    "button.note",
    {
      type: "button",
      "aria-label": `Evidence: ${label}, ${place}`,
      onclick: (/** @type {Event} */ event) =>
        openCard(ids, /** @type {HTMLElement} */ (event.currentTarget)),
    },
    label,
    h("span.place", {}, place),
    claims.some((claim) => claim.basis === "abstract") ? h("span.basis", {}, "Abstract only") : null,
  );
}

/**
 * Notes start beside their passage. If two passages are close, the later note moves down.
 *
 * @param {HTMLElement} prose
 */
function arrangeNotes(prose) {
  const notes = [...prose.querySelectorAll(".note")]
    .map((note) => /** @type {HTMLElement} */ (note))
    .filter((note) => note.checkVisibility());
  for (const note of notes) note.style.translate = "";
  if (notes.length === 0 || getComputedStyle(notes[0]).position !== "absolute") return;
  let end = Number.NEGATIVE_INFINITY;
  const boxes = notes.map((note) => note.getBoundingClientRect());
  notes.forEach((note, index) => {
    const { top, height } = boxes[index];
    const shift = Math.max(0, end + 4 - top);
    if (shift > 0) note.style.translate = `0 ${shift}px`;
    end = top + shift + height;
  });
}

const card = byId("evidence");

/** Element that has opened the card. The keyboard focus returns to it. @type {HTMLElement | null} */
let opener = null;

card.addEventListener("toggle", (event) => {
  const { activeElement } = document;
  const inside = activeElement === null || activeElement === document.body || card.contains(activeElement);
  if (/** @type {ToggleEvent} */ (event).newState === "closed" && inside) {
    opener?.focus({ preventScroll: true });
  }
});

/** With a mouse or a keyboard, a click beside the card or Esc is enough, and the button stays hidden. */
function closeButton() {
  return h(
    "button.icon-button.close-card",
    { type: "button", "aria-label": "Close the evidence", onclick: () => card.hidePopover() },
    symbol("close"),
  );
}

/**
 * Opens the card with the complete evidence for one or more statements.
 *
 * @param {string[]} ids
 * @param {HTMLElement} anchor
 * @param {T.Material} [view] Statements and sources, if they do not belong to the open package.
 */
export function openCard(ids, anchor, view = openPackage()) {
  const claims = ids.flatMap((id) => view.claims.find((claim) => claim.id === id) ?? []);
  if (claims.length === 0) return;
  opener = anchor;
  card.replaceChildren(closeButton(), ...claims.map((claim) => describe(claim, view.sources)));
  card.showPopover();
  card.focus({ preventScroll: true });

  const place = anchor.getBoundingClientRect();
  const { width, height } = card.getBoundingClientRect();
  const left = Math.min(Math.max(16, place.left - 24), innerWidth - width - 16);
  const below = place.bottom + 8;
  const top = below + height + 16 <= innerHeight ? below : Math.max(16, place.top - height - 8);
  card.style.left = `${left}px`;
  card.style.top = `${top}px`;
}

/**
 * Says what the check has read. If none of the sources was read in full, the text says so.
 *
 * @param {T.Claim} claim
 * @param {T.Source[]} sources
 */
function nameBasis(claim, sources) {
  if (claim.basis !== "full_text") return BASIS[claim.basis];
  const inFull = claim.support.some(
    (place) => sources.find((entry) => entry.id === place.source)?.read === "full_text",
  );
  return inFull ? BASIS.full_text : BASIS.part;
}

/**
 * @param {T.Claim} claim
 * @param {T.Source[]} sources
 */
function describe(claim, sources) {
  const statement = rendered("div.statement", claim.text);
  return h(
    "article",
    {},
    statement,
    claim.support.map((place) => {
      const source = sources.find((entry) => entry.id === place.source);
      if (!source) return null;
      return h(
        "div.support",
        {},
        h("strong", {}, `${source.short}, ${place.locator}`),
        h("span.reference", {}, source.reference),
        source.address
          ? h(
              "a",
              { href: source.address },
              source.open ? "Open the source" : "Open the source (access may be restricted)",
            )
          : null,
      );
    }),
    claim.note ? rendered("div.remark", claim.note) : null,
    h("p.soft", {}, `${nameBasis(claim, sources)} Checked on ${readableDate(claim.checked)}.`),
    app.package && !inBrowser()
      ? h(
          "div.actions",
          {},
          h(
            "button.button.small",
            {
              type: "button",
              onclick: () => {
                card.hidePopover();
                announce("ask", { about: statement.innerText.trim() });
              },
            },
            "Ask the tutor",
          ),
        )
      : null, // the tutor belongs to a package
  );
}

/**
 * Opens the card when an identifier such as C3 is pressed in a reply, a result or a list.
 *
 * @param {HTMLElement} root
 */
export function connectCites(root) {
  root.addEventListener("click", (event) => {
    const cite = /** @type {HTMLElement} */ (event.target).closest(".cite");
    if (cite instanceof HTMLElement) openCard((cite.dataset.claims ?? "").split(" "), cite);
  });
}
