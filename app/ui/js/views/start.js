// @ts-check
/** The first page: next steps, the skill tree, what is in preparation, and wishes. */

import { api } from "../api.js";
import {
  address,
  announce,
  app,
  go,
  inBrowser,
  notify,
  ORDER,
  points,
  problemBox,
  readableDate,
  remember,
  remembered,
} from "../app.js";
import { PASS, stillNeeded } from "../completion.js";
import { h } from "../dom.js";
import { closedNote, ON_GITHUB, requestButton, upcomingNote } from "../preparing.js";
import { areaBlock, legend, primersOf } from "../tree.js";

/** @import * as T from "../types.js" */

/** Whether this start of the program has already looked for new packages. */
let looked = false;

/** Number of planned primers that the page names. The tree shows all of them. */
const IN_LINE = 3;

/** What the learner has written into the field for wishes. It outlasts a look at another page. */
let wish = "";

/**
 * @param {HTMLElement} page
 * @param {string | undefined} section Section of the tree to go to.
 */
export async function startView(page, section) {
  const library = await api.library();
  if (!library.fetched && library.packages.length === 0) {
    welcome(page);
    return;
  }
  draw(page, library);
  if (section) goToSection(section);
  // The web app has the packages of its version. It looks for a new one on its own.
  if (library.fetched && !looked && !inBrowser()) {
    looked = true;
    // The library is usable at once; the search for new packages runs beside it.
    update(page, true);
  }
}

/** Opens the area around a section of the tree and moves there. @param {string} id */
function goToSection(id) {
  const section = document.getElementById(`section-${id}`);
  section?.closest("details")?.setAttribute("open", "");
  section?.scrollIntoView({ block: "start" });
}

/**
 * @param {HTMLElement} page
 * @param {T.Library} library
 */
function draw(page, library) {
  const { packages, areas, damaged_events } = library;
  const all = primersOf(areas);
  const known = [...all.values()];
  page.replaceChildren(
    h(
      "div.page-head",
      {},
      h("h1", {}, "Skill tree"),
      inBrowser()
        ? null
        : h(
            "div.actions",
            {},
            h(
              "button.button",
              { type: "button", id: "update", onclick: () => update(page, false) },
              "Look for new packages",
            ),
            h("button.button.plain", { type: "button", onclick: () => importZip(page) }, "Import a ZIP file"),
          ),
    ),
    h("div", { id: "library-problem" }),
  );
  if (inBrowser()) {
    const isNew = packages.every((entry) => entry.last_activity === null);
    page.append(...[isNew ? introduction() : null, homeScreen()].filter((part) => part !== null));
  }
  if (damaged_events > 0) {
    page.append(
      h(
        "p.problem",
        {},
        `${damaged_events} lines of your progress record cannot be read. All other results are still available.`,
      ),
    );
  }
  if (packages.length === 0) {
    page.append(h("p.lead", {}, "The library is still empty. Ask Claude for your first package."));
  }
  page.append(
    ...[
      nextSteps(library, all),
      known.length > 0
        ? h(
            "section.tree",
            { id: "tree", "aria-label": "All areas" },
            h(
              "p.soft",
              {},
              `Lines lead from each primer to those that build on it. You complete a primer with ${PASS} per cent in its quiz and with its R practice. This opens the next ones, and its entry on the cheat sheet of the section.`,
            ),
            legend(),
            areas.map((area) => areaBlock(area, all)),
          )
        : null,
      inPreparation(packages),
      wishes(library, all),
    ].filter((part) => part !== null),
  );
}

/** What a visitor of the web app has to know before the first primer. */
function introduction() {
  return h(
    "section.introduction",
    { id: "introduction" },
    h(
      "p.lead",
      {},
      "Primer teaches one scientific concept at a time: an explainer, an interactive example, a study from research or policy, a quiz, and a practice in R with real data. Every statement names its source.",
    ),
    h(
      "p.soft",
      {},
      "Claude, an AI model, writes the primers, and three AI reviewers check each one. Your progress and answers stay in this browser. The program for Windows also has a tutor that answers your questions. ",
      h("a", { href: address("about") }, "More about Primer"),
    ),
  );
}

/** Where the browser remembers that the learner has read the note on the home screen. */
const HOME_SCREEN = "primer-home-screen";

/**
 * Safari deletes what a website has stored if it was not opened for some time. On the home screen,
 * Primer is safe from this, but it starts with a store of its own there. So the note comes early.
 */
function homeScreen() {
  const { platform, userAgent, maxTouchPoints } = navigator;
  const apple = /iPhone|iPad|iPod/.test(userAgent) || (platform === "MacIntel" && maxTouchPoints > 1);
  if (!apple || matchMedia("(display-mode: standalone)").matches || remembered(HOME_SCREEN)) return null;
  const note = h(
    "section.note-to-visitors",
    { id: "home-screen", "aria-label": "Keep your progress" },
    h("p", {}, h("strong", {}, "Put Primer on your home screen before you begin")),
    h(
      "p",
      {},
      "Tap the share button of your browser and choose “Add to Home Screen”. Otherwise, your progress can get lost when you have not opened Primer for a while. ",
      h("a", { href: address("about", "data") }, "Why this is so"),
    ),
    h(
      "div.actions",
      {},
      h(
        "button.button.small",
        {
          type: "button",
          onclick: () => {
            remember(HOME_SCREEN, "read");
            note.remove();
          },
        },
        "Got it",
      ),
    ),
  );
  return note;
}

/** The primers with which the learner could go on. @param {T.Library} library @param {Map<string, T.Primer>} all */
function nextSteps({ steps, packages }, all) {
  if (steps.length === 0) return null;
  const isNew = packages.every((entry) => entry.last_activity === null);
  return h(
    "section.next-steps",
    { id: "next-steps" },
    h("h2", {}, isNew ? "Where to start" : "Next steps for you"),
    h(
      "ul.packages",
      {},
      steps.flatMap(({ id, kind }) =>
        packages.filter((entry) => entry.id === id).map((entry) => card(entry, kind, all)),
      ),
    ),
  );
}

/** @param {T.PackageCard} entry @param {T.NextStep["kind"]} kind @param {Map<string, T.Primer>} all */
function card(entry, kind, all) {
  const open = () =>
    kind === "refresh" ? go("package", entry.id, "refresher", "new") : go("package", entry.id);
  return h(
    "li.package",
    { "data-package": entry.id },
    h(
      "div",
      {},
      h("h3.title", {}, h("a", { href: address("package", entry.id) }, entry.title)),
      h("p.soft", {}, factsOf(entry, kind, all)),
    ),
    h(
      "div.actions",
      {},
      h(
        "button.button.primary",
        { type: "button", onclick: open, "aria-label": `${WORDS[kind]}: ${entry.title}` },
        WORDS[kind],
      ),
    ),
  );
}

const WORDS = { start: "Start", continue: "Continue", refresh: "Refresh" };

/** What the learner has to know for the decision. @param {T.PackageCard} entry @param {T.NextStep["kind"]} kind @param {Map<string, T.Primer>} all */
function factsOf(entry, kind, all) {
  const { minutes, practice_minutes, parts, last_session: last } = entry;
  const primer = all.get(entry.id);
  if (kind === "start") return `About ${minutes} minutes, and ${practice_minutes} for the R practice.`;
  const result = last
    ? ` ${last.mode === "quiz" ? "Quiz" : "Refresher"} on ${readableDate(last.at)}: ${points(last.score)} of ${last.total} points.`
    : "";
  if (kind === "refresh") {
    return `${primer?.completion.complete ? "Completed" : "You finished your plan"} some time ago.${result}`;
  }
  const tried = primer && (primer.completion.best_quiz !== null || primer.completion.practice);
  const rest = tried ? ` ${stillNeeded(primer)}` : "";
  return `${parts.length} of ${ORDER.length} parts done.${result}${rest}`;
}

/** Packages that are closed, and new versions of open ones. @param {T.PackageCard[]} packages */
function inPreparation(packages) {
  const closed = packages.filter((entry) => entry.release?.state !== "open");
  const renewed = packages.filter((entry) => entry.release?.state === "open" && entry.upcoming);
  if (closed.length + renewed.length === 0) return null;
  /** @param {T.PackageCard} entry @param {HTMLElement | null} note */
  const row = (entry, note) =>
    h(
      "li.package",
      { "data-package": entry.id },
      h(
        "div",
        {},
        h("h3", {}, entry.title),
        entry.subtitle ? h("p.subtitle", {}, entry.subtitle) : null,
        note,
      ),
    );
  return h(
    "section.block-of-page",
    { id: "in-preparation" },
    h("h2", {}, "In preparation"),
    h(
      "p.soft",
      {},
      "A package opens once all important sources were read and three independent AI reviewers have approved it.",
    ),
    h(
      "ul.packages.in-preparation",
      {},
      closed.map((entry) => row(entry, closedNote(entry))),
      renewed.map((entry) => row(entry, upcomingNote(entry))),
    ),
  );
}

/** The field with which the tree grows, and the primers that come next. @param {T.Library} library @param {Map<string, T.Primer>} all */
function wishes({ next }, all) {
  const field = /** @type {HTMLTextAreaElement} */ (
    h("textarea", {
      id: "wish",
      rows: 2,
      value: wish,
      placeholder: "For example: when is a difference between two hospitals more than chance?",
      oninput: () => {
        wish = field.value;
        missing.replaceChildren();
      },
    })
  );
  const missing = h("div", { role: "alert" });
  const request = () => {
    const text = field.value.trim();
    if (text === "") {
      missing.replaceChildren(h("p.problem", {}, "Write down first what you want to learn."));
      field.focus();
      return null;
    }
    return `I have a wish for the skill tree of Primer: ${text}\n\nPlease find its place in the tree, name the foundations that are still missing, and propose the primers to me before you write anything.`;
  };
  const planned = next.flatMap((id) => all.get(id) ?? []).filter((primer) => primer.state === "planned");
  return h(
    "section.block-of-page",
    { id: "wishes" },
    h("h2", {}, "What do you want to learn?"),
    h(
      "p",
      {},
      "Name a question, a method or an article that you want to understand. ",
      inBrowser()
        ? "The project looks for its place in the tree and for the primers that have to come before it."
        : "Claude looks for its place in the tree, says which primers have to come before it, and asks you before anything is written.",
    ),
    h(
      "div.wish",
      {},
      h("label.unseen", { for: "wish" }, "Your wish"),
      field,
      missing,
      h("div.actions", {}, requestButton("A wish for the skill tree", request, { primary: true })),
      inBrowser() ? h("p.soft", {}, ON_GITHUB) : null,
    ),
    planned.length > 0
      ? h(
          "div.in-line",
          {},
          h("h3", {}, "Planned next"),
          h(
            "ol.topics",
            {},
            planned
              .slice(0, IN_LINE)
              .map((primer) =>
                h(
                  "li.topic",
                  {},
                  h(
                    "div",
                    {},
                    h("a", { href: address("package", primer.id) }, primer.title),
                    h("p.soft", {}, primer.why),
                  ),
                ),
              ),
          ),
        )
      : null,
  );
}

/** @param {HTMLElement} page */
function welcome(page) {
  const field = /** @type {HTMLInputElement} */ (
    h("input", { type: "url", id: "repository", value: app.start.settings.repository, spellcheck: "false" })
  );
  const problem = h("div");
  const button = h("button.button.primary", { type: "submit" }, "Fetch the packages");
  page.replaceChildren(
    h("h1", {}, "Learn a concept, check yourself, come back later"),
    h(
      "p.lead",
      {},
      "Primer shows learning packages that Claude has prepared and that three independent AI reviewers have approved. They come from your library on GitHub.",
    ),
    h(
      "form.first-steps",
      {
        onsubmit: async (/** @type {Event} */ event) => {
          event.preventDefault();
          button.setAttribute("disabled", "");
          button.textContent = "Fetching…";
          problem.replaceChildren();
          try {
            app.start.settings = await api.saveSettings({ ...app.start.settings, repository: field.value });
            const { library } = await api.updateLibrary();
            looked = true;
            draw(page, library);
          } catch (error) {
            problem.replaceChildren(problemBox(error));
          } finally {
            button.removeAttribute("disabled");
            button.textContent = "Fetch the packages";
          }
        },
      },
      h(
        "div.field",
        {},
        h("label", { for: "repository" }, "Address of your library"),
        field,
        h("p.help", {}, "If the library is private, Git opens a window in which you sign in to GitHub."),
      ),
      h(
        "div.actions",
        {},
        button,
        h("button.button.plain", { type: "button", onclick: () => importZip(page) }, "Import a ZIP file"),
      ),
      problem,
      h("div", { id: "library-problem" }),
    ),
  );
}

/**
 * @param {HTMLElement} page
 * @param {boolean} quiet Whether the program started the search on its own.
 */
async function update(page, quiet) {
  const button = page.querySelector("#update");
  button?.setAttribute("disabled", "");
  if (button) button.textContent = "Looking for new packages…";
  try {
    const { changed, library } = await api.updateLibrary();
    // The learner may have opened another page in the meantime
    if (page.querySelector("#update") && (changed || !quiet)) draw(page, library);
    else resetButton(button);
    if (changed) announce("updated");
    if (changed) notify("The library is up to date and has new content.");
    else if (!quiet) notify("The library is up to date.");
  } catch (error) {
    // Without a connection, the library stays usable. A quiet search therefore stays quiet.
    if (!quiet) page.querySelector("#library-problem")?.replaceChildren(problemBox(error));
    resetButton(button);
  }
}

/** @param {Element | null} button */
function resetButton(button) {
  if (button) button.textContent = "Look for new packages";
  button?.removeAttribute("disabled");
}

/** @param {HTMLElement} page */
async function importZip(page) {
  const problem = page.querySelector("#library-problem");
  problem?.replaceChildren();
  try {
    const library = await api.importPackage();
    if (!library) return;
    draw(page, library);
    notify("The package was imported.");
  } catch (error) {
    problem?.replaceChildren(problemBox(error));
  }
}
