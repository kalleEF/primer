// @ts-check
/** Start, addresses and the contents on the left. */

import { api } from "./api.js";
import { address, announce, app, asProblem, listen, notify, nowhere, PARTS, problemBox } from "./app.js";
import { byId, h } from "./dom.js";
import { connectTutor, drawContext, toggleTutor, tutorIsOpen } from "./tutor.js";
import { libraryView } from "./views/library.js";
import { documentView, evidenceView, overviewView, sendTheme, toyView } from "./views/package.js";
import { practiceView } from "./views/practice.js";
import { quizView } from "./views/quiz.js";
import { settingsView } from "./views/settings.js";

/** @import * as T from "./types.js" */

const page = byId("page");

/** Splits an address such as `#/package/concentration-index/explainer/binary`. */
function readAddress() {
  const [view = "library", id, part, section] = location.hash
    .replace(/^#\/?/, "")
    .split("/")
    .filter(Boolean)
    .map(decodeURIComponent);
  return { view, id, part, section };
}

/** Counts the views, so that a slow view cannot draw over a newer one. */
let current = 0;

async function show() {
  const { view, id, part, section } = readAddress();
  const own = ++current;
  // Each view gets a new element. Leftover handlers of the previous view lose their target.
  const sheet = h("div", { style: "max-width: none" });
  app.situation = nowhere();
  try {
    if (view === "package" && id) {
      if (app.package?.manifest.id !== id || part === undefined || part === "evidence") {
        app.package = await api.openPackage(id);
      }
      if (own !== current) return;
      app.situation.part =
        part && part in PARTS ? /** @type {T.Part} */ (part) : part === "refresher" ? "quiz" : null;
      page.replaceChildren(sheet);
      await showPart(sheet, part, section);
    } else {
      app.package = null;
      page.replaceChildren(sheet);
      if (view === "settings") settingsView(sheet);
      else await libraryView(sheet);
    }
  } catch (error) {
    sheet.replaceChildren(h("h1", {}, "This page cannot be shown"), problemBox(error));
    page.replaceChildren(sheet);
  }
  if (own !== current) return;
  drawContents();
  if (!section) byId("desk").scrollTo({ top: 0 });
  page.focus({ preventScroll: true });
  if (!app.package) toggleTutor(false);
  await connectTutor();
}

/**
 * @param {HTMLElement} sheet
 * @param {string | undefined} part
 * @param {string | undefined} section
 */
async function showPart(sheet, part, section) {
  switch (part) {
    case "explainer":
    case "case":
      return documentView(sheet, part, section);
    case "toy":
      return toyView(sheet);
    case "quiz":
      return quizView(sheet, "quiz");
    case "practice":
      return practiceView(sheet);
    case "refresher":
      return quizView(sheet, "refresh");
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
   * @param {{ done?: boolean, minutes?: number }} [extra]
   */
  const tab = (name, target, active, extra = {}) =>
    h(
      "a.tab",
      { href: target, "aria-current": active ? "page" : null },
      extra.done === undefined
        ? h("span")
        : h("span.tick", {
            class: extra.done ? "done" : "",
            role: "img",
            "aria-label": extra.done ? "done" : "open",
          }),
      h("span", {}, name),
      extra.minutes ? h("span.time", {}, `${extra.minutes} min`) : null,
    );

  const brand = h("a.brand", { href: address(), "aria-label": "Primer, library" });
  brand.innerHTML =
    '<svg viewBox="0 0 1024 1024" aria-hidden="true"><path d="M0 640 1024 560V760L0 840Z" fill="#ffe45e"/><path fill="currentColor" d="M620 208H484a184 184 0 0 0 0 368h52v256h84ZM560 208h244v80h-40v544h-84V288H560Z"/></svg><span>Primer</span>';

  const tabs = [];
  if (open) {
    const { id, title, minutes } = open.manifest;
    const done = (/** @type {T.Part} */ name) => open.parts.includes(name);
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
          });
        }),
        tab("Refresher", address("package", id, "refresher"), part === "refresher"),
        tab("Evidence", address("package", id, "evidence"), part === "evidence"),
      ),
      h(
        "div.actions",
        { style: "margin: 1.5rem 1.1rem 0 0.6rem" },
        h(
          "button.button",
          {
            type: "button",
            id: "tutor-switch",
            "aria-expanded": String(tutorIsOpen()),
            "aria-controls": "tutor",
            style: "width: 100%",
            onclick: () => toggleTutor(!tutorIsOpen()),
          },
          "Ask the tutor",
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
      open ? tab("Library", address(), false) : tab("Library", address(), view === "library"),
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
  api.openLink(target).catch((error) => notify(asProblem(error).message));
});

listen("parts", drawContents);
listen("theme", applyAppearance);
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => announce("theme"));
addEventListener("hashchange", show);
byId("desk").addEventListener("scroll", drawContext, { passive: true });

app.start = await api.start();
applyAppearance();
await show();
await api.showWindow();
