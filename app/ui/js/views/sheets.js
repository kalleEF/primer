// @ts-check
/** Cheat sheets: one page for each area, with a section for each completed primer. */

import { api } from "../api.js";
import { address, copy, readableDate } from "../app.js";
import { conditions, PASS } from "../completion.js";
import { fill, h, rendered } from "../dom.js";
import { openCard } from "../evidence.js";
import { colour } from "../highlight.js";

/** @import * as T from "../types.js" */

/** The list of all sheets. @param {HTMLElement} page */
export async function sheetsView(page) {
  const { areas } = await api.library();
  const known = areas.filter((area) => area.topics.some((topic) => topic.state === "open"));
  fill(
    page,
    h("h1", {}, "Cheat sheets"),
    h(
      "p.lead",
      {},
      `Each area has one sheet for looking things up. A primer opens its section when you reach ${PASS} per cent in the quiz and finish the R practice.`,
    ),
    known.length > 0
      ? h("ul.packages.block-of-page", {}, known.map(sheetEntry))
      : h("p.block-of-page", {}, "There are no packages yet. Look for new packages in the library."),
  );
}

/** @param {T.Area} area */
function sheetEntry(area) {
  const ready = area.topics.filter((topic) => topic.state === "open");
  const open = ready.filter((topic) => topic.completion.complete);
  const closed = ready.filter((topic) => !topic.completion.complete);
  return h(
    "li.package",
    { "data-area": area.id },
    h(
      "div",
      {},
      h("h2", {}, h("a", { href: address("sheet", area.id) }, area.title)),
      h("p.subtitle", {}, area.description),
      open.length > 0
        ? h(
            "p.facts",
            {},
            "Open: ",
            open.flatMap((topic, index) => [
              index > 0 ? ", " : "",
              h("a", { href: address("sheet", area.id, topic.id) }, topic.title),
            ]),
          )
        : null,
      closed.length > 0
        ? h("p.facts", {}, `Still closed: ${closed.map((topic) => topic.title).join(", ")}`)
        : null,
    ),
  );
}

/**
 * The sheet of an area.
 *
 * @param {HTMLElement} page
 * @param {string} id
 * @param {string | undefined} topic Section to go to.
 */
export async function sheetView(page, id, topic) {
  const sheet = await api.cheatSheet(id);
  const { sections } = sheet;
  page.classList.add("cheat-sheet");
  fill(
    page,
    h(
      "div.page-head",
      {},
      h("h1", {}, sheet.title),
      sections.length > 0
        ? h("button.button", { type: "button", onclick: () => print() }, "Print or save as PDF")
        : null,
    ),
    h("p.lead", {}, sheet.description),
    h("p.printed", {}, printedNote(sheet)),
    sheet.comparison ? comparison(sections) : null,
    sections.map(section),
    stillClosed(sheet),
  );
  if (topic) document.getElementById(`sheet-${topic}`)?.scrollIntoView({ block: "start" });
}

/** Origin of a printed sheet. @param {T.Sheet} sheet */
function printedNote(sheet) {
  const versions = sheet.sections.map((entry) => `${entry.title} ${entry.version}`).join(", ");
  return `Cheat sheet from Primer, printed on ${readableDate(new Date().toISOString())}. Primers: ${versions}.`;
}

/** All methods of the area side by side. @param {T.SheetSection[]} sections */
function comparison(sections) {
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
          sections.map((entry) =>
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

/** Section of a completed primer. @param {T.SheetSection} entry */
function section(entry) {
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
    "article.sheet-section",
    { id: `sheet-${entry.id}` },
    h(
      "div.section-head",
      {},
      h("h2", {}, entry.title),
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
  const ready = closed.filter((topic) => topic.state === "open");
  const core = closed.filter((topic) => topic.core);
  if (closed.length === 0) return null;
  return h(
    "section.closed-sections",
    {},
    h("h2", {}, sheet.sections.length > 0 ? "Still closed" : "Nothing is open yet"),
    ready.length > 0
      ? h(
          "ul.packages",
          {},
          ready.map((topic) =>
            h("li.closed", {}, h("h3", {}, topic.title), conditions(topic.id, topic.completion)),
          ),
        )
      : null,
    !sheet.comparison && core.length > 0
      ? h(
          "p",
          {},
          "The table “Which method for which question” opens when all core topics of this area are completed. ",
          `Missing: ${core.map((topic) => topic.title).join(", ")}.`,
        )
      : null,
    ready.length < closed.length
      ? h(
          "p",
          {},
          "The ",
          h("a", { href: address("roadmap") }, "roadmap"),
          " shows what else belongs to this area.",
        )
      : null,
  );
}
