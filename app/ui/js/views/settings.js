// @ts-check
/** Settings. Every change is saved at once. */

import { api } from "../api.js";
import { announce, app, notify, problemBox } from "../app.js";
import { h } from "../dom.js";

/** @import * as T from "../types.js" */

/** @param {HTMLElement} page */
export function settingsView(page) {
  const { settings } = app.start;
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

  /**
   * @param {string} label
   * @param {"repository" | "claude_path" | "model"} name
   * @param {string} help
   */
  const textField = (label, name, help) => {
    const input = /** @type {HTMLInputElement} */ (
      h("input", {
        type: "text",
        id: name,
        value: settings[name],
        spellcheck: "false",
        autocomplete: "off",
        onchange: async () => {
          if (await save({ [name]: input.value })) {
            input.value = app.start.settings[name];
            notify("Saved.");
          }
        },
      })
    );
    return h("div.field", {}, h("label", { for: name }, label), input, h("p.help", {}, help));
  };

  const connection = h("div", { id: "connection" }, h("p.soft", {}, "Checking the connection…"));
  const check = async () => {
    connection.replaceChildren(h("p.soft", {}, "Checking the connection…"));
    try {
      const status = await api.tutorStatus();
      connection.replaceChildren(
        h(
          "div.state.good",
          {},
          h("strong", {}, "The tutor is ready"),
          h(
            "span",
            {},
            `Claude Code ${status.version.replace(/ \(.*\)$/, "")}, signed in as ${status.account}`,
          ),
          h("span.soft.path", {}, status.path),
        ),
      );
    } catch (error) {
      connection.replaceChildren(problemBox(error));
    }
  };

  const size = /** @type {HTMLInputElement} */ (
    h("input", {
      type: "range",
      id: "text-size",
      min: 80,
      max: 160,
      step: 5,
      value: String(settings.text_size),
      oninput: () => {
        document.documentElement.style.setProperty("--text-size", String(Number(size.value) / 100));
      },
      onchange: () => save({ text_size: Number(size.value) }),
    })
  );

  page.replaceChildren(
    h("h1", {}, "Settings"),
    problem,
    h(
      "div.settings",
      {},
      h(
        "section",
        {},
        h("h2", {}, "Tutor"),
        connection,
        h("div.actions", {}, h("button.button.small", { type: "button", onclick: check }, "Check again")),
        h(
          "label.switch",
          {},
          h("input", {
            type: "checkbox",
            checked: settings.web_search,
            onchange: (/** @type {Event} */ event) =>
              save({ web_search: /** @type {HTMLInputElement} */ (event.target).checked }),
          }),
          "The tutor may search the web. Such replies are marked.",
        ),
        textField(
          "Model",
          "model",
          "Leave empty for the default model of Claude Code. Examples: sonnet, opus.",
        ),
        textField("Path of Claude Code", "claude_path", "Leave empty to let Primer search for it."),
      ),
      h(
        "section",
        {},
        h("h2", {}, "Library"),
        textField(
          "Address on GitHub",
          "repository",
          "Primer fetches new packages from here each time it starts.",
        ),
      ),
      h(
        "section",
        {},
        h("h2", {}, "Appearance"),
        h(
          "div.choices",
          { role: "radiogroup", "aria-label": "Colours" },
          /** @type {const} */ ([
            ["system", "Same as Windows"],
            ["light", "Paper"],
            ["dark", "Chalkboard"],
          ]).map(([value, name]) =>
            h(
              "label",
              {},
              h("input", {
                type: "radio",
                name: "theme",
                value,
                checked: settings.theme === value,
                onchange: () => save({ theme: value }),
              }),
              name,
            ),
          ),
        ),
        h("div.field", {}, h("label", { for: "text-size" }, "Text size"), size),
      ),
      h(
        "section",
        {},
        h("h2", {}, "Your data"),
        h("p", {}, "Progress, conversations and settings are stored only on this computer:"),
        h("p.soft.path", {}, app.start.data_folder),
        h(
          "div.actions",
          {},
          h(
            "button.button.small",
            { type: "button", onclick: () => api.openDataFolder() },
            "Open the folder",
          ),
        ),
        h("p.soft", {}, `Primer ${app.start.version}`),
      ),
    ),
  );
  check();
}
