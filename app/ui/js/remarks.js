// @ts-check
/** Remarks on passages that are wrong or unclear: the place on screen and the form. */

import { api } from "./api.js";
import { announce, app, inBrowser, notify, PARTS, problemBox, readAddress } from "./app.js";
import { byId, fill, h } from "./dom.js";
import { radioGroup } from "./radios.js";

/** @import * as T from "./types.js" */

/** Names of the kinds, in the order of the form. @type {[T.RemarkKind, string][]} */
export const KINDS = [
  ["wrong", "Wrong"],
  ["unclear", "Unclear"],
  ["other", "Something else"],
];

/**
 * Place of a remark: package, part and section as in the address, and the same in words.
 *
 * @typedef {Pick<T.RemarkEntry, "package" | "part" | "section" | "place">} Place
 */

const form = /** @type {HTMLDialogElement} */ (byId("remark"));

/** Pages of a package beside its parts. @type {Record<string, string>} */
const PAGES = { refresher: "Refresher", evidence: "Evidence" };

/**
 * The place of an element, or of the page on screen without one. The result is null where no package
 * is concerned.
 *
 * @param {Element | null} element
 * @returns {Place | null}
 */
export function placeOf(element) {
  const sheet = element?.closest(".sheet-section");
  if (sheet) {
    const field = element?.closest("[data-field]")?.querySelector("dt")?.textContent;
    const place = `Cheat sheet${field ? `, field “${field}”` : ""}`;
    return { package: sheet.id.replace(/^sheet-/, ""), part: "sheet", section: null, place };
  }
  const id = app.package?.manifest.id;
  if (!id) return null;
  const { part = "overview" } = readAddress();
  if (element?.closest(".reply")) {
    return { package: id, part, section: null, place: "Reply of the tutor" };
  }
  const name = part in PARTS ? PARTS[/** @type {T.Part} */ (part)] : (PAGES[part] ?? "Overview");
  const question = element?.closest("[data-question]") ?? document.querySelector("#page [data-question]");
  if (question) {
    const number = question.getAttribute("data-question");
    return { package: id, part, section: null, place: `${name}, question ${number}` };
  }
  const heading = headingAbove(element);
  const step = element?.closest(".cell")?.getAttribute("aria-label");
  const note = part === "toy" ? noteOfFigure() : null;
  const details = [heading && `section “${heading.textContent}”`, step && `step “${step}”`, note];
  return {
    package: id,
    part,
    section: heading ? heading.id.replace(/^sec-/, "") : null,
    place: [name, ...details.filter(Boolean)].join(", "),
  };
}

/** The heading of the section with this element, or of the section on screen. @param {Element | null} element */
function headingAbove(element) {
  const headings = [...document.querySelectorAll("#page h2[id^='sec-']")];
  if (!element) return headings.find((heading) => heading.textContent === app.situation.section) ?? null;
  const before = Node.DOCUMENT_POSITION_PRECEDING;
  return headings.findLast(
    (heading) => heading.contains(element) || element.compareDocumentPosition(heading) & before,
  );
}

/** What the toy example shows, as it reports it. */
function noteOfFigure() {
  const { toy } = app.situation;
  const note = toy && typeof toy === "object" && "note" in toy ? toy.note : null;
  return typeof note === "string" && note !== "" ? note : null;
}

/**
 * Opens the form for a remark.
 *
 * @param {Place} place
 * @param {string | null} passage
 */
export function openRemark(place, passage) {
  /** @type {T.RemarkKind} */
  let kind = "unclear";
  const comment = /** @type {HTMLTextAreaElement} */ (
    h("textarea", {
      id: "remark-comment",
      rows: 4,
      placeholder: passage ? "Optional, because the passage is part of the remark." : "",
    })
  );
  const problem = h("div");
  const save = h("button.button.primary", { type: "submit" }, "Save the remark");
  const kinds = radioGroup(
    "div.kinds",
    "Kind of remark",
    KINDS.map(([, name]) => h("button.button", { type: "button" }, name)),
    { chosen: 1, onChoose: (index) => ([kind] = KINDS[index]) },
  );
  fill(
    form,
    h(
      "form",
      {
        onsubmit: async (/** @type {SubmitEvent} */ event) => {
          event.preventDefault();
          save.setAttribute("disabled", "");
          try {
            app.remarks = await api.addRemark({ ...place, passage, kind, comment: comment.value });
            form.close();
            announce("remarks");
            notify("The remark is saved. You find it under “Remarks”.");
          } catch (error) {
            save.removeAttribute("disabled");
            problem.replaceChildren(problemBox(error));
          }
        },
      },
      h("h2", { id: "remark-title" }, "Mark as wrong or unclear"),
      h("p.soft", {}, place.place),
      passage ? h("blockquote.passage", {}, passage) : null,
      kinds.element,
      h("label", { for: "remark-comment" }, "What is wrong or unclear?"),
      comment,
      h(
        "p.soft",
        {},
        inBrowser()
          ? "Your remarks wait under “Remarks”. From there, you can report them to the project."
          : "Your remarks wait under “Remarks” until you copy them for Claude, which checks them and corrects the primer.",
      ),
      problem,
      h(
        "div.actions",
        {},
        save,
        h("button.button.plain", { type: "button", onclick: () => form.close() }, "Cancel"),
      ),
    ),
  );
  form.showModal();
  comment.focus();
}

/** Number of remarks that were not passed on yet. */
export function waitingRemarks() {
  return app.remarks.filter((remark) => remark.copied === null).length;
}
