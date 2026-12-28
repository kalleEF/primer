// @ts-check
/** Start, addresses and the contents on the left. */

import { api } from "./api.js";
import {
  address,
  announce,
  app,
  asProblem,
  IMPRESSUM,
  inBrowser,
  isLocked,
  listen,
  notify,
  nowhere,
  openPackage,
  partInSentence,
  PARTS,
  problemBox,
  readAddress,
  scroller,
} from "./app.js";
import { byId, h, symbol } from "./dom.js";
import "./picture.js";
import { hasPlace, notePlace, returnTo, storePlaces } from "./places.js";
import { planOf } from "./plan.js";
import { waitingRemarks } from "./remarks.js";
import { markPage } from "./selection.js";
import { connectTutor, drawContext, toggleTutor, tutorIsOpen } from "./tutor.js";
import { aboutView } from "./views/about.js";
import { documentView, evidenceView, overviewView, sendTheme, toyView } from "./views/package.js";
import { plannedView } from "./views/planned.js";
import { practiceView } from "./views/practice.js";
import { quizView } from "./views/quiz.js";
import { remarksView } from "./views/remarks.js";
import { settingsView } from "./views/settings.js";
import { addressOfSheet, sheetsView, sheetView } from "./views/sheets.js";
import { startView } from "./views/start.js";

/** @import * as T from "./types.js" */

const page = byId("page");
const desk = byId("desk");

/** Names of the pages of a primer by the last part of their address. @type {Record<string, string>} */
const NAMES = { ...PARTS, refresher: "Refresher", evidence: "Evidence" };

/** Counts the views, so that a slow view cannot draw over a newer one. */
let current = 0;

/** The page on screen, once there is one. @type {string | null} */
let onScreen = null;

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

/** The last line of each page of the web app. */
const foot = h(
  "footer.foot",
  {},
  h("a", { href: address("about") }, "About Primer"),
  h("a", { href: IMPRESSUM }, "Impressum"),
);

/** Title for the tabs and the history of a browser. */
function titleOfPage() {
  const { part } = readAddress();
  const place = app.package ? NAMES[part ?? ""] : page.querySelector("h1")?.textContent;
  return [place, app.package?.manifest.title, "Primer"].filter(Boolean).join(" | ");
}

/** Notes where the learner leaves the page on screen. Unfinished parts keep their place for the next visit. */
function leave() {
  if (onScreen === null) return;
  const { part } = app.situation;
  notePlace(onScreen, app.package !== null && part !== null && !app.package.parts.includes(part));
}

/** Address of a page without the section to which a link leads. */
function pageOfAddress() {
  const { view, id, part } = readAddress();
  const parts = view === "package" ? [view, id, part] : view === "sheet" ? [view, id] : [view];
  return address(...parts.filter((entry) => entry !== undefined));
}

/** Whether nobody can open a primer yet. @param {T.Place} place */
const isPlanned = ({ primer }) => primer.state === "planned" || primer.state === "preparing";

/**
 * The heading to which an address leads. The keyboard goes on from there.
 *
 * @param {string} view
 * @param {string} target
 */
function headingOf(view, target) {
  const prefixes = { package: "sec-", sheet: "entry-", tree: "title-", about: "about-" };
  const prefix = /** @type {Record<string, string>} */ (prefixes)[view];
  const heading = document.getElementById(`${prefix}${target}`);
  heading?.setAttribute("tabindex", "-1");
  return heading;
}

async function show() {
  leave();
  openMenu(false);
  const { view, id } = readAddress();
  /** @type {{ part?: string, section?: string }} */
  let { part, section } = readAddress();
  // "Back" and a new start return to the place on a page, and a link leads to its section
  const returns = history.state?.seen === true;
  const own = ++current;
  await api.partsStored();
  if (own !== current) return;
  app.situation = nowhere();
  app.pressKey = null;
  app.scroll = null;
  /** Name of the page to which a link has led although the primer is locked. @type {string | undefined} */
  let wanted;
  try {
    // The tree also knows primers without a package
    const place = view === "package" && id ? await api.place(id) : null;
    if (own !== current) return;
    if (place && isPlanned(place)) {
      app.package = null;
      const sheet = newSheet();
      page.replaceChildren(sheet);
      await plannedView(sheet, place);
    } else if (view === "package" && id) {
      if (app.package?.manifest.id !== id || part === undefined || part === "evidence") {
        const opened = await api.openPackage(id);
        if (own !== current) return;
        app.package = opened;
      }
      if (isLocked(openPackage()) && part !== undefined && part !== "evidence") {
        // The overview says what has to be completed first
        history.replaceState(null, "", address("package", id));
        wanted = part in PARTS ? partInSentence(/** @type {T.Part} */ (part)) : NAMES[part]?.toLowerCase();
        part = undefined;
        section = undefined;
      }
      app.situation.part =
        part && part in PARTS ? /** @type {T.Part} */ (part) : part === "refresher" ? "quiz" : null;
      if (part && part in KEPT) await showKept(/** @type {keyof typeof KEPT} */ (part), section, own);
      else showPart(part, section, wanted);
      if (own === current) noteStart(id, app.situation.part);
    } else {
      app.package = null;
      if (view === "sheet" && id) {
        const right = await addressOfSheet(id, part);
        if (own !== current) return;
        if (right !== address("sheet", id, ...(part ? [part] : []))) {
          history.replaceState(null, "", right);
          show();
          return;
        }
      }
      const sheet = newSheet();
      page.replaceChildren(sheet);
      if (view === "settings") settingsView(sheet);
      else if (view === "remarks") await remarksView(sheet);
      else if (view === "sheets") await sheetsView(sheet);
      else if (view === "sheet" && id) await sheetView(sheet, id, part);
      else if (view === "about") aboutView(sheet, id);
      else await startView(sheet, view === "tree" ? id : undefined);
    }
  } catch (error) {
    if (own !== current) return;
    // Nothing of another primer stays if this one cannot be opened
    if (app.package?.manifest.id !== id) app.package = null;
    const sheet = newSheet();
    sheet.append(h("h1", {}, "This page cannot be shown"), problemBox(error));
    page.replaceChildren(sheet);
  }
  if (own !== current) return;
  if (inBrowser()) page.append(foot);
  onScreen = pageOfAddress();
  history.replaceState({ seen: true }, "");
  // Otherwise "Back" moves the page before its place is noted. Safari wants to know this for each page.
  history.scrollRestoration = "manual";
  document.title = titleOfPage();
  drawContents();
  const targets = { package: section, sheet: part, about: id, tree: id };
  const target = /** @type {Record<string, string | undefined>} */ (targets)[view];
  /** Where the keyboard goes on. @type {HTMLElement | null} */
  let goal;
  if (wanted) {
    // The reason stands at the top
    scroller().scrollTo({ top: 0 });
    goal = document.getElementById("lock-title");
  } else if (target && !(returns && hasPlace(onScreen))) {
    goal = headingOf(view, target);
    // A section that does not exist, or no longer
    if (!goal) scroller().scrollTo({ top: 0 });
  } else goal = returnTo(onScreen);
  (goal ?? page).focus({ preventScroll: true });
  if (!inBrowser()) {
    if (!app.package) toggleTutor(false);
    await connectTutor();
  }
  for (const message of await api.takeNotices()) notify(message, { lasting: true });
}

/** Notes that the learner has begun with a primer. From then on, it never locks. @param {string} id @param {T.Part | null} part */
function noteStart(id, part) {
  const { primer } = openPackage().place;
  if (part === null || primer.started) return;
  primer.started = true;
  api.openPart(id, part);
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
 * @param {string | undefined} wanted
 */
function showPart(part, section, wanted) {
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
      return overviewView(sheet, wanted);
  }
}

function drawContents() {
  const { view, part } = readAddress();
  const open = app.package;
  const locked = open !== null && isLocked(open);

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

  /** A part of a locked primer. @param {string} name */
  const later = (name) =>
    h(
      "span.tab.later",
      {},
      h("span.sign.locked", { role: "img", "aria-label": "opens later" }, symbol("lock")),
      h("span", {}, name),
      h("span.time", { "aria-hidden": "true" }, "later"),
    );

  const brand = h("a.brand", { href: address(), "aria-label": "Primer, skill tree" });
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
        locked
          ? Object.values(PARTS).map(later)
          : [
              Object.entries(PARTS).map(([name, label]) => {
                const key = /** @type {T.Part} */ (name);
                return tab(label, address("package", id, name), part === name, {
                  done: done(key),
                  minutes: minutes[key],
                  optional: !plan.includes(key),
                });
              }),
              tab("Refresher", address("package", id, "refresher"), part === "refresher"),
            ].flat(),
        tab("Evidence", address("package", id, "evidence"), part === "evidence"),
      ),
      h(
        "div.actions.of-package",
        {},
        inBrowser()
          ? null
          : h(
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
          { type: "button", id: "mark-page", onclick: () => markPage() },
          "Mark as wrong or unclear",
        ),
      ),
    );
  }
  // On a narrow screen, the contents are a bar at the top that names the page and opens the rest
  const here = open ? (NAMES[part ?? ""] ?? "Overview") : "";
  const bar = h(
    "div.top-bar",
    {},
    brand,
    open ? h("p.here", {}, h("strong", {}, here), h("span", {}, open.manifest.title)) : null,
    h(
      "button.button.small",
      { type: "button", id: "menu", "aria-controls": "menu-content", "aria-expanded": "false" },
      "Menu",
    ),
  );
  bar.querySelector("#menu")?.addEventListener("click", () => openMenu(!menuIsOpen()));
  const end = h(
    "div.contents-end.tabs",
    {},
    tab("Skill tree", address(), view === "tree"),
    tab("Cheat sheets", address("sheets"), view === "sheets" || view === "sheet"),
    tab("Remarks", address("remarks"), view === "remarks", { count: waitingRemarks() }),
    tab("Settings", address("settings"), view === "settings"),
    inBrowser()
      ? h(
          "div.half-tabs",
          {},
          tab("About", address("about"), view === "about"),
          tab("Impressum", IMPRESSUM, false),
        )
      : null,
  );
  byId("contents").replaceChildren(bar, h("div", { id: "menu-content" }, tabs, end));
}

const menuIsOpen = () => document.body.classList.contains("menu-open");

/** Opens or closes the contents on a narrow screen. Elsewhere, they are always open. @param {boolean} open */
function openMenu(open) {
  document.body.classList.toggle("menu-open", open);
  document.getElementById("menu")?.setAttribute("aria-expanded", String(open));
}

function applyAppearance() {
  const { theme, text_size } = app.start.settings;
  const dark = theme === "dark" || (theme === "system" && matchMedia("(prefers-color-scheme: dark)").matches);
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  document.documentElement.style.setProperty("--text-size", String(text_size / 100));
  const frame = document.querySelector("iframe.toy-frame");
  if (frame instanceof HTMLIFrameElement) sendTheme(frame);
}

// Links to the internet open in the browser of the computer, never inside this window. In the web app,
// they open in another tab.
document.addEventListener("click", (event) => {
  const element = event.target instanceof Element ? event.target : null;
  const link = element?.closest("a");
  const target = link?.getAttribute("href") ?? "";
  if (link?.classList.contains("skip")) {
    // Its address would open another page
    event.preventDefault();
    openMenu(false);
    page.focus();
    return;
  }
  // Until Primer has started, a link works as on any other page
  if (!app.start) return;
  // A new page closes the menu. The page on screen and everything beside the menu have to do it here.
  if ((link && target === location.hash) || !element?.closest("#contents")) openMenu(false);
  if (!link || target.startsWith("#") || link.hasAttribute("download")) return;
  if (inBrowser()) {
    if (target.startsWith("mailto:")) return;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    return;
  }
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

// Quiz and practice are drawn again with the progress that was added
listen("progress", () => {
  kept.clear();
  drawContents();
});

// The page can end without a further sign once it is in the background
document.addEventListener("visibilitychange", () => {
  if (document.visibilityState !== "hidden") return;
  leave();
  storePlaces();
});

listen("parts", drawContents);
listen("remarks", drawContents);
listen("situation", drawContext);
listen("theme", applyAppearance);
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => announce("theme"));
addEventListener("hashchange", show);
addEventListener("keydown", (event) => {
  if (event.key === "Escape" && menuIsOpen()) {
    openMenu(false);
    byId("menu").focus();
    return;
  }
  app.pressKey?.(event);
});
document.addEventListener(
  "scroll",
  (event) => {
    if (event.target !== desk && event.target !== document) return;
    app.scroll?.();
    drawContext();
  },
  { capture: true, passive: true },
);

app.start = await api.start();
app.remarks = await api.remarks();
applyAppearance();
try {
  await show();
} finally {
  await api.showWindow();
}
