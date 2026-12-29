// @ts-check
/** The skill tree: areas, their sections, and the primers in them with lines from each to the next. */

import { address, sentenceCase, titlesInWords } from "./app.js";
import { h, symbol } from "./dom.js";

/** @import * as T from "./types.js" */

const SVG = "http://www.w3.org/2000/svg";

/** Radius of a bend in a line, in pixels. */
const BEND = 7;

/** Cards side by side on a wide screen. A longer chain of steps makes them narrower. */
const COLUMNS = 3;

/** What the signs stand for, in the order of learning. @type {[Sign, string][]} */
const SIGNS = [
  ["completed", "Completed"],
  ["started", "Started"],
  ["open", "Ready"],
  ["locked", "Opens after others"],
  ["planned", "Planned"],
];

/** @typedef {"completed" | "started" | "open" | "locked" | "preparing" | "planned"} Sign */

/** Where the learner stands with a primer. @param {T.Primer} primer @returns {Sign} */
export function signOf(primer) {
  if (primer.completion.complete) return "completed";
  if (primer.state !== "open") return primer.state;
  return primer.started ? "started" : "open";
}

/** Sign in front of the name of a primer. The text beside it says the same in words. @param {Sign} sign */
export function drawSign(sign) {
  const holder = h("span.sign", { class: sign, "aria-hidden": "true" });
  if (sign === "locked") holder.append(symbol("lock"));
  return holder;
}

/** The meaning of all signs in one line. */
export function legend() {
  return h(
    "ul.legend",
    { "aria-label": "Signs" },
    SIGNS.map(([sign, meaning]) => h("li", {}, drawSign(sign), meaning)),
  );
}

/** All primers of some areas by their identifier. @param {T.Area[]} areas */
export function primersOf(areas) {
  const primers = areas.flatMap((area) => area.sections.flatMap((section) => section.primers));
  return new Map(primers.map((primer) => [primer.id, primer]));
}

/** Areas that the learner has seen open or has closed. @type {Map<string, boolean>} */
const unfolded = new Map();

/**
 * Area with its sections. It is as the learner has left it, and at first open if there is something to
 * learn in it.
 *
 * @param {T.Area} area
 * @param {Map<string, T.Primer>} all All primers of the tree.
 */
export function areaBlock(area, all) {
  const primers = area.sections.flatMap((section) => section.primers);
  return h(
    "details.area",
    {
      id: `area-${area.id}`,
      open: unfolded.get(area.id) ?? primers.some(isReleased),
      ontoggle: (/** @type {Event} */ event) =>
        unfolded.set(area.id, /** @type {HTMLDetailsElement} */ (event.currentTarget).open),
    },
    h("summary", {}, h("h2", {}, area.title), h("span.soft", {}, progress(primers))),
    area.description ? h("p.area-about", {}, area.description) : null,
    area.sections.map((section) => sectionBlock(section, all)),
  );
}

/** Whether the learner can work on a primer, now or after its foundations. @param {T.Primer} primer */
function isReleased(primer) {
  return primer.state === "open" || primer.state === "locked";
}

/** How far the learner is, and what is still to come. @param {T.Primer[]} primers */
function progress(primers) {
  const released = primers.filter(isReleased);
  const done = released.filter((primer) => primer.completion.complete).length;
  const waiting = primers.length - released.length;
  const parts = [
    released.length > 0 ? `${done} of ${released.length} completed` : null,
    waiting > 0 ? `${waiting} planned` : null,
  ];
  return parts.filter(Boolean).join(", ");
}

/** @param {T.Section} section @param {Map<string, T.Primer>} all */
function sectionBlock(section, all) {
  const lines = document.createElementNS(SVG, "svg");
  lines.setAttribute("class", "lines");
  lines.setAttribute("aria-hidden", "true");
  const places = placesOf(section.primers);
  const columns = Math.max(...[...places.values()].map(({ column }) => column + 1), 1);
  const branches = h(
    "div.branches",
    {},
    lines,
    h(
      "ul.primers",
      { style: `--columns: ${Math.max(columns, COLUMNS)}`, "aria-label": section.title },
      [...places].map(([primer, place]) => primerEntry(primer, place, all)),
    ),
  );
  new ResizeObserver(() => drawLines(branches)).observe(branches);
  return h(
    "section.tree-section",
    { id: `section-${section.id}`, "aria-labelledby": `title-${section.id}` },
    h(
      "div.tree-head",
      {},
      h("h3", { id: `title-${section.id}`, tabindex: -1 }, section.title),
      section.primers.some(isReleased)
        ? h(
            "a",
            { href: address("sheet", section.id), "aria-label": `Cheat sheet: ${section.title}` },
            "Cheat sheet",
          )
        : null,
    ),
    h("p.soft", {}, section.question),
    branches,
  );
}

/**
 * Column and row of a primer, how many steps lead to it, and the primer from which its line comes.
 *
 * @typedef {{ column: number, row: number, step: number, parent: T.Primer | null }} Place
 */

/**
 * Gives each primer its place: one column for each step, and the first one that builds on a primer in the
 * same row. The line comes from the first foundation in this section. Primers without a line stand side by
 * side, and an overview has a row of its own. The order is the one for reading.
 *
 * @param {T.Primer[]} primers
 */
function placesOf(primers) {
  const parentOf = (/** @type {T.Primer} */ primer) =>
    primer.builds_on
      .map((id) => primers.find((other) => other.id === id))
      .find((other) => other !== undefined) ?? null;
  const childrenOf = (/** @type {T.Primer | null} */ parent) =>
    primers.filter((primer) => parentOf(primer) === parent);
  /** @type {Map<T.Primer, Place>} */
  const places = new Map();
  let row = -1;
  // Where the next primer without a line goes, or 0 for a new row
  let free = 0;
  /** @param {T.Primer} parent @param {number} step */
  const branch = (parent, step) => {
    childrenOf(parent)
      .filter((primer) => !places.has(primer))
      .forEach((primer, index) => {
        if (index > 0) row += 1;
        places.set(primer, { column: step, row, step, parent });
        branch(primer, step + 1);
      });
  };
  for (const primer of childrenOf(null)) {
    const single = childrenOf(primer).length === 0 && !primer.overview;
    if (!single || free === 0) row += 1;
    places.set(primer, { column: single ? free : 0, row, step: 0, parent: null });
    free = single ? (free + 1) % COLUMNS : 0;
    branch(primer, 1);
  }
  return places;
}

/**
 * @param {T.Primer} primer
 * @param {Place} place
 * @param {Map<string, T.Primer>} all
 */
function primerEntry(primer, { column, row, step, parent }, all) {
  const sign = signOf(primer);
  // The line shows one foundation, and the state of a locked primer names those that are missing
  const named = sign === "locked" ? primer.waits_for.map(({ id }) => id) : [];
  const others = primer.builds_on
    .filter((id) => id !== parent?.id && !named.includes(id))
    .flatMap((id) => all.get(id)?.title ?? []);
  // A hint for those who choose a primer. Whoever has begun has chosen.
  const hint = ["completed", "started"].includes(sign) ? [] : primer.after.map(({ title }) => title);
  return h(
    "li",
    {
      style: `--column: ${column}; --row: ${row}; --step: ${step}`,
      "data-primer": primer.id,
      "data-parent": parent?.id,
    },
    h(
      "a.primer-card",
      { href: address("package", primer.id), class: sign, title: primer.why || null },
      drawSign(sign),
      h(
        "span",
        {},
        primer.overview ? h("span.kind", {}, "Overview") : null,
        h("strong", {}, primer.title),
        h("span.state-of-primer", {}, sentenceCase(stateInWords(primer))),
        others.length > 0
          ? h("span.state-of-primer", {}, `${parent ? "Also builds" : "Builds"} on: ${titlesInWords(others)}`)
          : null,
        hint.length > 0 ? h("span.state-of-primer", {}, `Best after: ${titlesInWords(hint)}`) : null,
        parent ? h("span.unseen", {}, `Builds on ${parent.title}.`) : null,
      ),
    ),
  );
}

/**
 * What the sign of a primer means, as part of a sentence.
 *
 * @param {T.Primer} primer
 * @param {string} [here] The primer on whose page this stands.
 */
function stateInWords(primer, here) {
  switch (signOf(primer)) {
    case "completed":
      return "completed";
    case "started":
      return "started";
    case "open":
      return "ready";
    case "locked":
      return `opens after ${afterWhat(primer, here)}`;
    case "preparing":
      return "in preparation";
    default:
      return "planned";
  }
}

/** What a locked primer waits for. @param {T.Primer} primer @param {string} [here] */
function afterWhat({ waits_for }, here) {
  const others = waits_for.filter(({ id }) => id !== here).map(({ title }) => title);
  const names = others.length > 0 ? [titlesInWords(others)] : [];
  return [...(others.length < waits_for.length ? ["this one"] : []), ...names].join(" and ");
}

/** Draws the lines of a section for its present size. @param {HTMLElement} box */
function drawLines(box) {
  const frame = box.getBoundingClientRect();
  const cards = new Map(
    [...box.querySelectorAll("li")].map((entry) => {
      const { left, right, top, bottom } = /** @type {Element} */ (
        entry.firstElementChild
      ).getBoundingClientRect();
      const place = {
        left: left - frame.left,
        right: right - frame.left,
        bottom: bottom - frame.top,
        middle: (top + bottom) / 2 - frame.top,
      };
      return [entry.dataset.primer, { entry, place }];
    }),
  );
  const paths = [...cards.values()].flatMap(({ entry, place }) => {
    const parent = cards.get(entry.dataset.parent);
    if (!parent) return [];
    const path = document.createElementNS(SVG, "path");
    path.setAttribute("d", line(parent.place, place));
    if (parent.entry.querySelector(".completed")) path.setAttribute("class", "done");
    return path;
  });
  box.querySelector(".lines")?.replaceChildren(...paths);
}

/** Sides of a card within its section. @typedef {{ left: number, right: number, bottom: number, middle: number }} Sides */

/** The line between two cards that stand side by side, or below each other on a narrow screen. @param {Sides} from @param {Sides} to */
function line(from, to) {
  const { middle: end, left } = to;
  if (left <= from.right) {
    const x = from.left + (left - from.left) / 2;
    return `M${x} ${from.bottom}V${end - BEND}Q${x} ${end} ${x + BEND} ${end}H${left}`;
  }
  const { middle: start, right } = from;
  if (Math.abs(end - start) < 2 * BEND) return `M${right} ${start}L${left} ${end}`;
  const x = (right + left) / 2;
  const bend = end > start ? BEND : -BEND;
  return `M${right} ${start}H${x - BEND}Q${x} ${start} ${x} ${start + bend}V${end - bend}Q${x} ${end} ${x + BEND} ${end}H${left}`;
}

/**
 * Name of a primer with its sign and what this means.
 *
 * @param {T.Primer} primer
 * @param {string} here The primer on whose page this stands.
 */
export function signedLink(primer, here) {
  return h(
    "span.signed",
    {},
    drawSign(signOf(primer)),
    h(
      "span",
      {},
      h("a", { href: address("package", primer.id) }, primer.title),
      h("span.soft", {}, `, ${stateInWords(primer, here)}`),
    ),
  );
}

/**
 * Where a primer stands: its section, what it builds on, what helps with it, and what builds on it.
 *
 * @param {T.Place} place
 */
export function placeBlock({ area, section, primer: { id: here }, builds_on, after, leads_to }) {
  const row = (/** @type {string} */ name, /** @type {T.Primer[]} */ primers) =>
    primers.length > 0
      ? h(
          "div",
          {},
          h("dt", {}, name),
          h(
            "dd",
            {},
            h(
              "ul.neighbours",
              {},
              primers.map((primer) => h("li", {}, signedLink(primer, here))),
            ),
          ),
        )
      : null;
  return h(
    "dl.surroundings",
    { "aria-label": "Place in the skill tree" },
    h(
      "div",
      {},
      h("dt", {}, area.title),
      h("dd", {}, h("a", { href: address("tree", section.id) }, section.title)),
    ),
    row("Builds on", builds_on),
    row("Best after", after),
    row("Leads to", leads_to),
  );
}
