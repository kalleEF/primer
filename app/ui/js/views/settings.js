// @ts-check
/** Settings. Every change is saved at once. */

import { api } from "../api.js";
import { address, announce, app, inBrowser, notify, problemBox, WEB_APP } from "../app.js";
import { fill, h } from "../dom.js";

/** @import * as T from "../types.js" */

/** @param {HTMLElement} page */
export function settingsView(page) {
  const problem = h("div");

  /** @param {Partial<T.Settings>} change */
  const save = async (change) => {
    try {
      app.start.settings = await api.saveSettings({ ...app.start.settings, ...change });
      problem.replaceChildren();
      announce("theme");
      return true;
    } catch (error) {
      problem.replaceChildren(problemBox(error));
      return false;
    }
  };

  const sections = inBrowser()
    ? [skillTree(save), appearance(save), yourData(), about()]
    : [tutor(save), ownR(save), library(save), skillTree(save), appearance(save), yourData(), about()];
  fill(page, h("h1", {}, "Settings"), problem, h("div.settings", {}, sections));
}

/** Saves a change and says whether it has worked. @typedef {(change: Partial<T.Settings>) => Promise<boolean>} Save */

/**
 * @param {Save} save
 * @param {string} label
 * @param {"repository" | "claude_path" | "r_path" | "model"} name
 * @param {string} help
 * @param {() => void} [after] Runs once the new value is saved.
 */
function textField(save, label, name, help, after) {
  const input = /** @type {HTMLInputElement} */ (
    h("input", {
      type: "text",
      id: name,
      value: app.start.settings[name],
      spellcheck: "false",
      autocomplete: "off",
      onchange: async () => {
        if (await save({ [name]: input.value })) {
          input.value = app.start.settings[name];
          notify("Saved.");
          after?.();
        }
      },
    })
  );
  return h("div.field", {}, h("label", { for: name }, label), input, h("p.help", {}, help));
}

/**
 * State of another program, with a button that looks again.
 *
 * @param {string} id
 * @param {string} waiting
 * @param {() => Promise<HTMLElement>} look
 */
function connection(id, waiting, look) {
  const state = h("div", { id });
  const check = async () => {
    fill(state, h("p.soft", {}, waiting));
    try {
      fill(state, await look());
    } catch (error) {
      fill(state, problemBox(error));
    }
  };
  check();
  const button = h("button.button.small", { type: "button", onclick: check }, "Check again");
  return { check, elements: [state, h("div.actions", {}, button)] };
}

/** @param {Save} save */
function tutor(save) {
  const { check, elements } = connection("connection", "Checking the connection…", async () => {
    const { version, account, path } = await api.tutorStatus();
    return h(
      "div.state.good",
      {},
      h("strong", {}, "The tutor is ready"),
      h("span", {}, `Claude Code ${version.replace(/ \(.*\)$/, "")}, signed in as ${account}`),
      h("span.soft.path", {}, path),
    );
  });
  return h(
    "section",
    {},
    h("h2", {}, "Tutor"),
    elements,
    h(
      "label.switch",
      {},
      h("input", {
        type: "checkbox",
        checked: app.start.settings.web_search,
        onchange: (/** @type {Event} */ event) =>
          save({ web_search: /** @type {HTMLInputElement} */ (event.target).checked }),
      }),
      "The tutor may search the web. Such replies are marked.",
    ),
    textField(
      save,
      "Model",
      "model",
      "Leave empty for the default model of Claude Code. Examples: sonnet, opus.",
    ),
    textField(save, "Path of Claude Code", "claude_path", "Leave empty to let Primer search for it.", check),
  );
}

/** @param {Save} save */
function ownR(save) {
  const { check, elements } = connection("r-installation", "Looking for R…", async () => {
    const { version, path } = await api.rStatus();
    return h("div.state.good", {}, h("strong", {}, `R ${version} was found`), h("span.soft.path", {}, path));
  });
  return h(
    "section",
    {},
    h("h2", {}, "R"),
    elements,
    textField(
      save,
      "Folder of R",
      "r_path",
      "Leave empty to use the version that Primer finds. Example: C:\\Program Files\\R\\R-4.5.2",
      check,
    ),
  );
}

/** @param {Save} save */
function library(save) {
  return h(
    "section",
    {},
    h("h2", {}, "Library"),
    textField(
      save,
      "Address on GitHub",
      "repository",
      "Primer fetches new packages from here each time it starts.",
    ),
  );
}

/** @param {Save} save */
function skillTree(save) {
  return h(
    "section",
    {},
    h("h2", {}, "Skill tree"),
    h(
      "label.switch",
      {},
      h("input", {
        type: "checkbox",
        id: "open-all",
        checked: app.start.settings.open_all,
        onchange: (/** @type {Event} */ event) =>
          save({ open_all: /** @type {HTMLInputElement} */ (event.target).checked }),
      }),
      "Open all primers, also those whose foundations I have not completed.",
    ),
    h("p.soft", {}, "This is for people who know the foundations already, or who check primers."),
  );
}

/** @param {Save} save */
function appearance(save) {
  const { theme, text_size } = app.start.settings;
  const size = /** @type {HTMLInputElement} */ (
    h("input", {
      type: "range",
      id: "text-size",
      min: 80,
      max: 160,
      step: 5,
      value: String(text_size),
      oninput: () => {
        document.documentElement.style.setProperty("--text-size", String(Number(size.value) / 100));
      },
      onchange: () => save({ text_size: Number(size.value) }),
    })
  );
  const colours = /** @type {const} */ ([
    ["system", inBrowser() ? "Same as this device" : "Same as Windows"],
    ["light", "Paper"],
    ["dark", "Chalkboard"],
  ]);
  return h(
    "section",
    {},
    h("h2", {}, "Appearance"),
    h(
      "div.choices",
      { role: "radiogroup", "aria-label": "Colours" },
      colours.map(([value, name]) =>
        h(
          "label",
          {},
          h("input", {
            type: "radio",
            name: "theme",
            value,
            checked: theme === value,
            onchange: () => save({ theme: value }),
          }),
          name,
        ),
      ),
    ),
    h("div.field", {}, h("label", { for: "text-size" }, "Text size"), size),
  );
}

/** Where the learner's data lie, and the file that takes them to another device. */
function yourData() {
  const problem = h("div");
  /** @param {() => Promise<string | null>} work Returns a message once it is done. */
  const attempt = (work) => async () => {
    problem.replaceChildren();
    try {
      const message = await work();
      if (message) notify(message);
    } catch (error) {
      problem.replaceChildren(problemBox(error));
    }
  };
  const button = (
    /** @type {string} */ id,
    /** @type {string} */ text,
    /** @type {() => Promise<string | null>} */ work,
  ) => h("button.button.small", { type: "button", id, onclick: attempt(work) }, text);
  return h(
    "section",
    {},
    h("h2", {}, "Your data"),
    inBrowser()
      ? h(
          "p",
          {},
          "Your progress, code, remarks and settings are stored only in this browser. They are gone when you delete the data of this website. ",
          h("a", { href: address("about", "data") }, "What else can delete them"),
        )
      : [
          h("p", {}, "Progress, code, conversations and settings are stored only on this computer:"),
          h("p.soft.path", {}, app.start.data_folder),
          h(
            "div.actions",
            {},
            button("open-folder", "Open the folder", () => api.openDataFolder()),
          ),
        ],
    h(
      "p",
      {},
      "A file takes your progress, code and remarks to another device, or keeps them safe. When you load it there, it adds to what is already there. ",
      inBrowser()
        ? null
        : [
            "On a phone, Primer works in the browser, without the tutor: ",
            h("a", { href: WEB_APP }, WEB_APP.replace("https://", "")),
            ". Conversations with the tutor stay here.",
          ],
    ),
    h(
      "div.actions",
      {},
      button("save-progress", "Save my progress as a file", async () => {
        const place = await api.saveProgress();
        if (!place) return null;
        return inBrowser() ? `Saved as ${place} in your downloads` : `Saved in ${place}`;
      }),
      button("load-progress", "Load progress from a file", async () => {
        const added = await api.loadProgress();
        if (added === null) return null;
        app.remarks = await api.remarks();
        announce("progress");
        return added === 0
          ? "Everything in this file was already here."
          : `Your progress was added: ${added} new ${added === 1 ? "entry" : "entries"}.`;
      }),
      inBrowser()
        ? button("delete-everything", "Delete everything here", async () => {
            const sure = confirm(
              "This deletes your progress, code, remarks and settings in this browser, and the stored files of R. It cannot be undone.",
            );
            if (sure) await api.deleteEverything();
            return null;
          })
        : null,
    ),
    problem,
  );
}

function about() {
  return h(
    "section",
    {},
    h("h2", {}, "About Primer"),
    h(
      "p",
      {},
      `Version ${app.start.version}. Primer contains free software by others. `,
      inBrowser() ? h("a", { href: address("about") }, "More about Primer") : null,
    ),
    inBrowser()
      ? h("p", {}, h("a", { href: "r/index.html" }, "R and its packages, with their source code"))
      : null,
    licences(),
  );
}

/** Licences of all components. The long text is loaded when it is opened. */
function licences() {
  const text = h("pre", { tabindex: 0, "aria-label": "Licences of the components" });
  const box = h("details.licences", {}, h("summary", {}, "Show their licences"), text);
  box.addEventListener("toggle", async () => {
    if (text.textContent) return;
    try {
      text.textContent = await (await fetch("licences.txt")).text();
    } catch {
      text.textContent = "The text could not be loaded.";
    }
  });
  return box;
}
