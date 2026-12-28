// @ts-check
/** Cheat sheets: one page for each section of the skill tree, with an entry for each completed primer. */

import { api } from "../api.js";
import { address, copy, readableDate } from "../app.js";
import { conditions, PASS } from "../completion.js";
import { fill, h, rendered } from "../dom.js";
import { openCard } from "../evidence.js";
import { colour } from "../highlight.js";
import { markPage } from "../selection.js";

/** @import * as T from "../types.js" */

/** The list of all sheets. @param {HTMLElement} page */
export async function sheetsView(page) {
  const { areas } = await api.library();
  const known = areas.flatMap((area) =>
    area.sections
      .filter((section) => section.primers.some(isReleased))
      .map((section) => sheetEntry(section, area.title)),
  );
  fill(
    page,
    h("h1", {}, "Cheat sheets"),
    h(
      "p.lead",
      {},
      `Each section of the skill tree has one sheet for looking things up. A primer opens its entry when you reach ${PASS} per cent in the quiz and finish the R practice.`,
    ),
    known.length > 0
      ? h("ul.packages.block-of-page", {}, known)
      : h(
          "p.block-of-page",
          {},
          "There are no packages yet. Look for new ones on the page of the skill tree.",
        ),
  );
}

/** Whether a primer can have an entry, now or later. @param {T.Primer} primer */
const isReleased = (primer) => primer.state === "open" || primer.state === "locked";

/** @param {T.Section} section @param {string} area */
function sheetEntry(section, area) {
  const ready = section.primers.filter(isReleased);
  const open = ready.filter((primer) => primer.completion.complete);
  const closed = ready.filter((primer) => !primer.completion.complete);
  return h(
    "li.package",
    { "data-section": section.id },
    h(
      "div",
      {},
      h("h2", {}, h("a", { href: address("sheet", section.id) }, section.title)),
      h("p.subtitle", {}, `${area}. ${section.question}`),
      open.length > 0
        ? h(
            "p.facts",
            {},
            "Open: ",
            open.flatMap((primer, index) => [
              index > 0 ? ", " : "",
              h("a", { href: address("sheet", section.id, primer.id) }, primer.title),
            ]),
          )
        : null,
      closed.length > 0
        ? h("p.facts", {}, `Still closed: ${closed.map((primer) => primer.title).join(", ")}`)
        : null,
    ),
  );
}

/**
 * The sheet of a section.
 *
 * @param {HTMLElement} page
 * @param {string} id
 * @param {string | undefined} primer Entry to go to.
 */
export async function sheetView(page, id, primer) {
  const sheet = await api.cheatSheet(id);
  const { entries } = sheet;
  page.classList.add("cheat-sheet");
  fill(
    page,
    h(
      "div.page-head",
      {},
      h("h1", {}, sheet.title),
      entries.length > 0
        ? h("button.button", { type: "button", onclick: () => print() }, "Print or save as PDF")
        : null,
    ),
    h("p.lead", {}, sheet.question),
    h("p.printed", {}, printedNote(sheet)),
    entries.length > 1 ? comparison(entries) : null,
    entries.map(entryOf),
    stillClosed(sheet),
  );
  if (primer) document.getElementById(`sheet-${primer}`)?.scrollIntoView({ block: "start" });
}

/**
 * Address of the sheet that an address means. The sections of earlier versions had other names, so the
 * primer decides if the section is unknown, and without one, the list of all sheets.
 *
 * @param {string} id
 * @param {string | undefined} primer
 */
export async function addressOfSheet(id, primer) {
  const { areas } = await api.library();
  const sections = areas.flatMap((area) => area.sections);
  if (sections.some((section) => section.id === id)) return address("sheet", id, ...(primer ? [primer] : []));
  const known = sections.find((section) => section.primers.some((entry) => entry.id === primer));
  return known && primer ? address("sheet", known.id, primer) : address("sheets");
}

/** Origin of a printed sheet. @param {T.Sheet} sheet */
function printedNote(sheet) {
  const versions = sheet.entries.map((entry) => `${entry.title} ${entry.version}`).join(", ");
  return `Cheat sheet from Primer, printed on ${readableDate(new Date().toISOString())}. Primers: ${versions}.`;
}

/** All completed primers of the section side by side. @param {T.SheetEntry[]} entries */
function comparison(entries) {
  return h(
    "section.comparison",
    {},
    h("h2", {}, "Which method for which question"),
    h(
      "div.table",
      {},
      h(
        "table",
        {},
        h(
          "thead",
          {},
          h(
            "tr",
            {},
            ["Question", "Method", "You need", "You get"].map((name) => h("th", { scope: "col" }, name)),
          ),
        ),
        h(
          "tbody",
          {},
          entries.map((entry) =>
            h(
              "tr",
              {},
              rendered("td", entry.question),
              h("th", { scope: "row" }, entry.title),
              rendered("td", entry.needs),
              rendered("td", entry.gives),
            ),
          ),
        ),
      ),
    ),
  );
}

/** Entry of a completed primer. @param {T.SheetEntry} entry */
function entryOf(entry) {
  const paper = rendered("div", entry.paper);
  const cited = entry.references.map((source) => source.reference);
  /** @type {[string, string, (HTMLElement | null)[]][]} Name for the styles, title, content */
  const fields = [
    ["question", "Question", [rendered("div.leading", entry.question)]],
    ["needs", "You need", [rendered("div", entry.needs)]],
    ["gives", "You get", [rendered("div", entry.gives)]],
    ["alternative", "Another method", [rendered("div", entry.alternative)]],
    ["formula", "Formula", [rendered("div", entry.formula)]],
    [
      "code",
      "In R",
      [
        h("pre", { tabindex: 0, "aria-label": "R lines" }, h("code", {}, colour(entry.code))),
        copyButton("Copy the lines", () => entry.code, "The R lines were copied."),
      ],
    ],
    ["reading", "Reading the result", [rendered("div", entry.reading)]],
    ["mistakes", "Typical mistakes", [rendered("div", entry.mistakes)]],
    [
      "paper",
      "In a paper",
      [
        paper,
        copyButton(
          "Copy text and references",
          () => [paper.innerText.trim(), "", ...cited].join("\n"),
          "Text and references were copied.",
        ),
      ],
    ],
    ["references", "References", [h("ul.cited", {}, entry.references.map(citation))]],
  ];
  return h(
    "article.sheet-entry",
    { id: `sheet-${entry.id}` },
    h(
      "div.entry-head",
      {},
      h("h2", { id: `entry-${entry.id}` }, entry.title),
      h(
        "div.actions",
        {},
        entry.claims.length > 0
          ? h(
              "button.button.small",
              {
                type: "button",
                onclick: (/** @type {Event} */ event) =>
                  openCard(
                    entry.claims.map((claim) => claim.id),
                    /** @type {HTMLElement} */ (event.currentTarget),
                    entry,
                  ),
              },
              "Evidence",
            )
          : null,
        h(
          "button.button.small",
          {
            type: "button",
            onclick: (/** @type {Event} */ event) => markPage(/** @type {Element} */ (event.currentTarget)),
          },
          "Mark as wrong or unclear",
        ),
        h("a", { href: address("package", entry.id) }, "Open the primer"),
      ),
    ),
    h(
      "dl.fields",
      {},
      fields.map(([field, title, content]) =>
        h("div", { "data-field": field }, h("dt", {}, title), h("dd", {}, content)),
      ),
    ),
  );
}

/** @param {T.Source} source */
function citation(source) {
  return h("li", {}, source.address ? h("a", { href: source.address }, source.reference) : source.reference);
}

/** @param {string} label @param {() => string} text @param {string} confirmation */
function copyButton(label, text, confirmation) {
  return h("button.button.small", { type: "button", onclick: () => copy(text(), confirmation) }, label);
}

/** What is not on the sheet yet, and what opens it. @param {T.Sheet} sheet */
function stillClosed(sheet) {
  const { closed } = sheet;
  const ready = closed.filter(isReleased);
  if (closed.length === 0) return null;
  return h(
    "section.closed-entries",
    {},
    h("h2", {}, sheet.entries.length > 0 ? "Still closed" : "Nothing is open yet"),
    ready.length > 0
      ? h(
          "ul.packages",
          {},
          ready.map((primer) => h("li.closed", {}, h("h3", {}, primer.title), conditions(primer))),
        )
      : null,
    sheet.entries.length < 2 && ready.length > 1
      ? h("p", {}, "The table “Which method for which question” appears with the second completed primer.")
      : null,
    ready.length < closed.length
      ? h(
          "p",
          {},
          "The ",
          h("a", { href: address("tree", sheet.id) }, "skill tree"),
          " shows what else belongs to this section.",
        )
      : null,
  );
}
