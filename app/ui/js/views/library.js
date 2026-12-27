// @ts-check
/** The packages by area, the next topics and the first fetch. */

import { api } from "../api.js";
import {
  address,
  announce,
  app,
  copy,
  go,
  inBrowser,
  notify,
  PARTS,
  points,
  problemBox,
  readableDate,
  remember,
  remembered,
} from "../app.js";
import { h } from "../dom.js";
import { plannedTopics } from "./roadmap.js";

/** @import * as T from "../types.js" */

/** Whether this start of the program has already looked for new packages. */
let looked = false;

/** Number of planned topics on this page. The roadmap shows all of them. */
const NEXT = 3;

/** @param {HTMLElement} page */
export async function libraryView(page) {
  const library = await api.library();
  if (!library.fetched && library.packages.length === 0) {
    welcome(page);
    return;
  }
  draw(page, library);
  // The web app has the packages of its version. It looks for a new one on its own.
  if (library.fetched && !looked && !inBrowser()) {
    looked = true;
    // The library is usable at once; the search for new packages runs beside it.
    update(page, true);
  }
}

/**
 * @param {HTMLElement} page
 * @param {T.Library} library
 */
function draw(page, library) {
  page.replaceChildren(
    h(
      "div.page-head",
      {},
      h("h1", {}, "Library"),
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
    const isNew = library.packages.every((entry) => entry.last_activity === null);
    page.append(...[isNew ? introduction() : null, homeScreen()].filter((part) => part !== null));
  }
  if (library.damaged_events > 0) {
    page.append(
      h(
        "p.problem",
        {},
        `${library.damaged_events} lines of your progress record cannot be read. All other results are still available.`,
      ),
    );
  }
  const open = library.packages.filter((entry) => entry.release?.state === "open");
  const waiting = library.packages.filter((entry) => entry.release?.state !== "open");
  if (open.length > 0) page.append(...library.areas.flatMap((area) => areaOf(area, open)));
  else if (waiting.length === 0) {
    page.append(h("p.lead", {}, "The library is still empty. Ask Claude for your first package."));
  }
  if (waiting.length > 0) {
    page.append(
      h(
        "section.block-of-page",
        { style: "max-width: none" },
        h("h2", {}, "In preparation"),
        h(
          "p.soft",
          {},
          "A package opens once all important sources were read and three independent AI reviewers have approved it.",
        ),
        h("ul.packages.in-preparation", {}, waiting.map(waitingCard)),
      ),
    );
  }
  const planned = plannedTopics(library.areas, library.next, !inBrowser());
  if (planned.length > 0) {
    page.append(
      h(
        "section.block-of-page",
        { id: "next" },
        h("h2", {}, "What could come next"),
        h("ul.topics", {}, planned.slice(0, NEXT)),
        h("p.after-list", {}, h("a", { href: address("roadmap") }, "See the whole roadmap")),
      ),
    );
  }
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

/** Packages of an area, and the way to its cheat sheet. @param {T.Area} area @param {T.PackageCard[]} open */
function areaOf(area, open) {
  const topics = area.topics.filter((topic) => topic.state === "open");
  if (topics.length === 0) return [];
  const opened = topics.filter((topic) => topic.completion.complete).length;
  const sections = topics.length === 1 ? "section" : "sections";
  return h(
    "section.packages-of-area",
    {},
    h(
      "div.area-head",
      {},
      h("h2", {}, area.title),
      h(
        "a",
        { href: address("sheet", area.id) },
        `Cheat sheet: ${opened} of ${topics.length} ${sections} open`,
      ),
    ),
    h(
      "ul.packages",
      {},
      topics.flatMap((topic) => open.filter((entry) => entry.id === topic.id).map(card)),
    ),
  );
}

/** Package that is not open for learning, with the reason. @param {T.PackageCard} entry */
function waitingCard(entry) {
  return h(
    "li.package",
    { "data-package": entry.id },
    h(
      "div",
      {},
      h("h3", {}, entry.title),
      entry.subtitle ? h("p.subtitle", {}, entry.subtitle) : null,
      whyClosed(entry, entry.release, entry.issues),
    ),
    copyRequest(entry.title, entry.release),
  );
}

/**
 * Explains why a package is not open, and what the learner can do about it.
 *
 * @param {T.PackageCard} entry
 * @param {T.Release | null} release
 * @param {T.Issue[]} issues
 */
function whyClosed(entry, release, issues) {
  switch (release?.state) {
    case "missing_sources":
      return missingSources(release.sources);
    case "in_review":
      return h("p.facts", {}, "The review is not finished yet. There is nothing you need to do.");
    case "changed":
      return h(
        "p.facts",
        {},
        entry.origin === "git_hub"
          ? "Its files differ from the released version. Look for new packages to restore them."
          : "Its files differ from the released version. Import the ZIP file again to restore them.",
      );
    case "unsafe":
      return h(
        "p.facts",
        {},
        "It contains code that reaches beyond the practice, so Primer does not open it. Ask Claude to correct the package.",
      );
    case "open":
      return null;
    default:
      return unreadable(issues);
  }
}

/** Button that copies a request for the missing texts. @param {string} title @param {T.Release | null} release */
function copyRequest(title, release) {
  if (release?.state !== "missing_sources") return null;
  const copied = "Copied. Paste the request into a conversation with Claude and attach the files.";
  return h(
    "div.actions",
    {},
    h(
      "button.button.small",
      { type: "button", onclick: () => copy(requestFor(title, release.sources), copied) },
      "Copy request",
    ),
  );
}

/** A newer version that is not open yet. Learning goes on with the released one. @param {T.PackageCard} entry */
function upcoming(entry) {
  if (!entry.upcoming) return null;
  const { version, release, issues } = entry.upcoming;
  return h(
    "details.upcoming",
    {},
    h(
      "summary",
      {},
      `${version ? `Version ${version}` : "A new version"} is in preparation. You can go on with this one.`,
    ),
    whyClosed(entry, release, issues),
    copyRequest(entry.title, release),
  );
}

/** @param {T.Issue[]} issues */
function unreadable(issues) {
  return h(
    "div",
    {},
    h("p.facts", {}, "Primer cannot read this package."),
    h(
      "ul.bullets.soft",
      {},
      issues.slice(0, 3).map((issue) => h("li", {}, `${issue.file}: ${issue.message}`)),
    ),
  );
}

/** @param {T.MissingSource[]} sources */
function missingSources(sources) {
  return h(
    "div",
    {},
    h(
      "p.facts",
      {},
      sources.length === 1
        ? "One important text is missing. If you have access to it, send it to Claude for the checks. " +
            "The text itself is never published."
        : `${sources.length} important texts are missing. If you have access to them, send them to Claude for ` +
            "the checks. The texts themselves are never published.",
    ),
    h(
      "ul.missing",
      {},
      sources.map((source) =>
        h(
          "li",
          {},
          h("p", {}, source.reference),
          h("p.soft", {}, source.reasons.join(" ")),
          source.address ? h("a", { href: source.address }, "Open the page of the source") : null,
        ),
      ),
    ),
  );
}

/**
 * Request that the learner takes into a conversation with Claude.
 *
 * @param {string} title
 * @param {T.MissingSource[]} sources
 */
function requestFor(title, sources) {
  const texts = sources.map((source) => `- ${source.reference}`).join("\n");
  return (
    `Please finish my Primer package "${title}". I attach the texts that are missing:\n${texts}\n` +
    "They are for the checks only and never go into the package or the public repository."
  );
}

/** @param {T.PackageCard} entry */
function card(entry) {
  const started = entry.last_activity !== null;
  const finished = entry.parts.length === Object.keys(PARTS).length;
  const last = entry.last_session;
  return h(
    "li.package",
    { "data-package": entry.id },
    h(
      "div",
      {},
      h("h3.title", {}, h("a", { href: address("package", entry.id) }, entry.title)),
      h("p.subtitle", {}, entry.subtitle),
      h(
        "p.facts",
        {},
        `${entry.field}. About ${entry.minutes} minutes, and ${entry.practice_minutes} for the R practice.`,
        entry.origin === "imported" ? " Imported from a ZIP file." : "",
      ),
      started
        ? h(
            "ul.parts",
            { "aria-label": "Progress" },
            Object.entries(PARTS).map(([part, name]) => {
              const done = entry.parts.includes(/** @type {T.Part} */ (part));
              return h(
                "li",
                {},
                h("span.tick", { class: done ? "done" : "" }),
                h("span", {}, done ? `${name} done` : `${name} to do`),
              );
            }),
          )
        : null,
      last
        ? h(
            "p.facts",
            {},
            `${last.mode === "quiz" ? "Quiz" : "Refresher"} on ${readableDate(last.at)}: ${points(last.score)} of ${last.total} points`,
          )
        : null,
      upcoming(entry),
    ),
    h(
      "div.actions",
      {},
      h(
        "button.button.primary",
        { type: "button", onclick: () => go("package", entry.id) },
        finished ? "Open" : started ? "Continue" : "Start",
      ),
      entry.parts.includes("quiz")
        ? h(
            "button.button",
            { type: "button", onclick: () => go("package", entry.id, "refresher", "new") },
            "Refresh",
          )
        : null,
    ),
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
    // The learner may have opened another page in the meantime.
    if (page.querySelector("#update")) draw(page, library);
    if (changed) announce("updated");
    if (changed) notify("The library is up to date and has new content.");
    else if (!quiet) notify("The library is up to date.");
  } catch (error) {
    // Without a connection, the library stays usable. A quiet search therefore stays quiet.
    if (!quiet) page.querySelector("#library-problem")?.replaceChildren(problemBox(error));
    if (button) button.textContent = "Look for new packages";
    button?.removeAttribute("disabled");
  }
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
