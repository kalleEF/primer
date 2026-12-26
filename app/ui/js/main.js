// @ts-check
/** Start, addresses and the contents on the left. */

import { api } from "./api.js";
import {
  address,
  announce,
  app,
  asProblem,
  listen,
  notify,
  nowhere,
  openPackage,
  PARTS,
  problemBox,
  readAddress,
} from "./app.js";
import { byId, h } from "./dom.js";
import { planOf } from "./plan.js";
import { waitingRemarks } from "./remarks.js";
import { markPage } from "./selection.js";
import { connectTutor, drawContext, toggleTutor, tutorIsOpen } from "./tutor.js";
import { libraryView } from "./views/library.js";
import { documentView, evidenceView, overviewView, sendTheme, toyView } from "./views/package.js";
import { practiceView } from "./views/practice.js";
import { quizView } from "./views/quiz.js";
import { remarksView } from "./views/remarks.js";
import { roadmapView } from "./views/roadmap.js";
import { settingsView } from "./views/settings.js";
import { sheetsView, sheetView } from "./views/sheets.js";

/** @import * as T from "./types.js" */

const page = byId("page");
const desk = byId("desk");

/** Counts the views, so that a slow view cannot draw over a newer one. */
let current = 0;

/** Address on screen. */
let onScreen = "";

/** Where the learner has left the pages, by address. @type {Map<string, number>} */
const positions = new Map();

/**
 * A page that stays in memory. Results, running work and unsent answers are still there when the
 * learner returns from another page.
 *
 * @typedef {{ resume: (fresh: boolean) => void | Promise<void> }} KeptView
 * @typedef {{ sheet: HTMLElement, view: Promise<KeptView> }} KeptPage
 */

/** Quiz, refresher and practice, by package, version and part. @type {Map<string, KeptPage>} */
const kept = new Map();

const KEPT = {
  quiz: (/** @type {HTMLElement} */ sheet) => quizView(sheet, "quiz"),
  refresher: (/** @type {HTMLElement} */ sheet) => quizView(sheet, "refresh"),
  practice: practiceView,
};

/** Each view gets a new element. Leftover handlers of the previous view lose their target. */
const newSheet = () => h("div.view");

async function show() {
  positions.set(onScreen, desk.scrollTop);
  const { view, id, part, section } = readAddress();
  const own = ++current;
  await api.partsStored();
  if (own !== current) return;
  app.situation = nowhere();
  app.pressKey = null;
  app.scroll = null;
  try {
    if (view === "package" && id) {
      if (app.package?.manifest.id !== id || part === undefined || part === "evidence") {
        const opened = await api.openPackage(id);
        if (own !== current) return;
        app.package = opened;
      }
      app.situation.part =
        part && part in PARTS ? /** @type {T.Part} */ (part) : part === "refresher" ? "quiz" : null;
      if (part && part in KEPT) await showKept(/** @type {keyof typeof KEPT} */ (part), section, own);
      else showPart(part, section);
    } else {
      app.package = null;
      const sheet = newSheet();
      page.replaceChildren(sheet);
      if (view === "settings") settingsView(sheet);
      else if (view === "roadmap") await roadmapView(sheet);
      else if (view === "remarks") await remarksView(sheet);
      else if (view === "sheets") await sheetsView(sheet);
      else if (view === "sheet" && id) await sheetView(sheet, id, part);
      else await libraryView(sheet);
    }
  } catch (error) {
    if (own !== current) return;
    const sheet = newSheet();
    sheet.append(h("h1", {}, "This page cannot be shown"), problemBox(error));
    page.replaceChildren(sheet);
  }
  if (own !== current) return;
  onScreen = location.hash;
  drawContents();
  const target = app.package ? section : view === "sheet" ? part : undefined;
  if (!target) desk.scrollTo({ top: app.package ? (positions.get(onScreen) ?? 0) : 0 });
  page.focus({ preventScroll: true });
  if (!app.package) toggleTutor(false);
  await connectTutor();
  for (const message of await api.takeNotices()) notify(message, { lasting: true });
}

/**
 * Shows a page that stays in memory, and creates it the first time.
 *
 * @param {keyof typeof KEPT} part
 * @param {string | undefined} section
 * @param {number} own
 */
async function showKept(part, section, own) {
  const { id, version } = openPackage().manifest;
  const key = `${id} ${version} ${part}`;
  const entry = kept.get(key) ?? createKept(part);
  kept.set(key, entry);
  page.replaceChildren(entry.sheet);
  // Without this change, "Back" would start another refresher
  if (section === "new") history.replaceState(null, "", address("package", id, part));
  try {
    const view = await entry.view;
    if (own === current) await view.resume(section === "new");
  } catch (error) {
    // The next visit starts again
    kept.delete(key);
    throw error;
  }
}

/** @param {keyof typeof KEPT} part @returns {KeptPage} */
function createKept(part) {
  const sheet = newSheet();
  return { sheet, view: KEPT[part](sheet) };
}

/**
 * @param {string | undefined} part
 * @param {string | undefined} section
 */
function showPart(part, section) {
  const sheet = newSheet();
  page.replaceChildren(sheet);
  switch (part) {
    case "explainer":
    case "case":
      return documentView(sheet, part, section);
    case "toy":
      return toyView(sheet);
    case "evidence":
      return evidenceView(sheet);
    default:
      return overviewView(sheet);
  }
}

function drawContents() {
  const { view, part } = readAddress();
  const open = app.package;

  /**
   * @param {string} name
   * @param {string} target
   * @param {boolean} active
   * @param {{ done?: boolean, minutes?: number, optional?: boolean, count?: number }} [extra]
   */
  const tab = (name, target, active, extra = {}) =>
    h(
      "a.tab",
      {
        href: target,
        class: extra.optional ? "optional" : "",
        title: extra.optional ? "Not part of your plan" : null,
        "aria-current": active ? "page" : null,
      },
      extra.done === undefined
        ? h("span")
        : h("span.tick", {
            class: extra.done ? "done" : "",
            role: "img",
            "aria-label": extra.done ? "done" : "open",
          }),
      h("span", {}, name),
      extra.minutes ? h("span.time", {}, `${extra.minutes} min`) : null,
      extra.count ? h("span.time", {}, extra.count) : null,
    );

  const brand = h("a.brand", { href: address(), "aria-label": "Primer, library" });
  brand.innerHTML =
    '<svg viewBox="0 0 1024 1024" aria-hidden="true"><path d="M0 640 1024 560V760L0 840Z" fill="#ffe45e"/><path fill="currentColor" d="M620 208H484a184 184 0 0 0 0 368h52v256h84ZM560 208h244v80h-40v544h-84V288H560Z"/></svg><span>Primer</span>';

  const tabs = [];
  if (open) {
    const { id, title, minutes } = open.manifest;
    const done = (/** @type {T.Part} */ name) => open.parts.includes(name);
    const plan = planOf(open);
    tabs.push(
      h("h2", {}, title),
      h(
        "div.tabs",
        {},
        tab("Overview", address("package", id), part === undefined),
        Object.entries(PARTS).map(([name, label]) => {
          const key = /** @type {T.Part} */ (name);
          return tab(label, address("package", id, name), part === name, {
            done: done(key),
            minutes: minutes[key],
            optional: !plan.includes(key),
          });
        }),
        tab("Refresher", address("package", id, "refresher"), part === "refresher"),
        tab("Evidence", address("package", id, "evidence"), part === "evidence"),
      ),
      h(
        "div.actions.of-package",
        {},
        h(
          "button.button",
          {
            type: "button",
            id: "tutor-switch",
            "aria-expanded": String(tutorIsOpen()),
            "aria-controls": "tutor",
            onclick: () => toggleTutor(!tutorIsOpen()),
          },
          "Ask the tutor",
        ),
        h(
          "button.button",
          { type: "button", id: "mark-page", onclick: markPage },
          "Mark as wrong or unclear",
        ),
      ),
    );
  }
  byId("contents").replaceChildren(
    brand,
    ...tabs,
    h(
      "div.contents-end.tabs",
      {},
      tab("Library", address(), !open && view === "library"),
      tab("Roadmap", address("roadmap"), view === "roadmap"),
      tab("Cheat sheets", address("sheets"), view === "sheets" || view === "sheet"),
      tab("Remarks", address("remarks"), view === "remarks", { count: waitingRemarks() }),
      tab("Settings", address("settings"), view === "settings"),
    ),
  );
}

function applyAppearance() {
  const { theme, text_size } = app.start.settings;
  const dark = theme === "dark" || (theme === "system" && matchMedia("(prefers-color-scheme: dark)").matches);
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  document.documentElement.style.setProperty("--text-size", String(text_size / 100));
  const frame = document.querySelector("iframe.toy-frame");
  if (frame instanceof HTMLIFrameElement) sendTheme(frame);
}

// Links to the internet open in the browser of the computer, never inside this window.
document.addEventListener("click", (event) => {
  const link = event.target instanceof Element ? event.target.closest("a") : null;
  const target = link?.getAttribute("href") ?? "";
  if (!link || target.startsWith("#")) return;
  event.preventDefault();
  api.openLink(target);
});

// Commands whose failure has no place of its own on the page
addEventListener("unhandledrejection", (event) => {
  event.preventDefault();
  notify(asProblem(event.reason).message, { lasting: true });
});

// A new version can arrive while the learner is already reading
listen("updated", async () => {
  const open = app.package?.manifest;
  if (!open) return;
  const { manifest } = await api.openPackage(open.id);
  if (manifest.version === open.version) return;
  app.package = null;
  await show();
  notify(`"${manifest.title}" was updated to version ${manifest.version}.`);
});

listen("parts", drawContents);
listen("remarks", drawContents);
listen("situation", drawContext);
listen("theme", applyAppearance);
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => announce("theme"));
addEventListener("hashchange", show);
addEventListener("keydown", (event) => app.pressKey?.(event));
desk.addEventListener(
  "scroll",
  () => {
    app.scroll?.();
    drawContext();
  },
  { passive: true },
);

app.start = await api.start();
app.remarks = await api.remarks();
applyAppearance();
try {
  await show();
} finally {
  await api.showWindow();
}
