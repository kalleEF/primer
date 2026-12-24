// @ts-check
/**
 * A field for R code. The text lies invisibly over a coloured copy of itself, so the browser keeps
 * its own caret, selection and undo history.
 */

import { h } from "./dom.js";
import { colour } from "./highlight.js";

const INDENT = "  ";

/**
 * @param {string} text
 * @param {{ name: string, onChange: (text: string) => void, onRun: () => void }} options
 */
export function codeEditor(text, { name, onChange, onRun }) {
  const copy = h("code");
  const field = /** @type {HTMLTextAreaElement} */ (
    h("textarea", {
      "aria-label": name,
      "aria-describedby": "editor-help",
      spellcheck: "false",
      autocapitalize: "off",
      autocomplete: "off",
      wrap: "off",
      rows: 1,
    })
  );
  field.value = text;

  const draw = () => {
    // The last empty line would otherwise have no height.
    copy.replaceChildren(...colour(field.value), field.value.endsWith("\n") ? " " : "");
  };

  /** Replaces the selection and keeps the undo history. @param {string} content */
  const insert = (content) => {
    if (!document.execCommand("insertText", false, content)) {
      field.setRangeText(content, field.selectionStart, field.selectionEnd, "end");
      field.dispatchEvent(new Event("input"));
    }
  };

  // After Escape, Tab leaves the field. Without this way out, the keyboard would be trapped.
  let leaving = false;

  /** @param {KeyboardEvent} event */
  const pressKey = (event) => {
    if (event.isComposing) return;
    if (event.key === "Enter" && (event.ctrlKey || event.metaKey || event.shiftKey)) {
      event.preventDefault();
      onRun();
    } else if (event.key === "Enter") {
      event.preventDefault();
      const line = field.value.slice(0, field.selectionStart).split("\n").at(-1) ?? "";
      insert(`\n${/^\s*/.exec(line)?.[0] ?? ""}`);
    } else if (event.key === "Tab" && !leaving) {
      event.preventDefault();
      if (event.shiftKey) outdent();
      else insert(INDENT);
    }
    leaving = event.key === "Escape" || (leaving && event.key === "Shift");
  };

  /** Removes the indentation before the caret. */
  const outdent = () => {
    const end = field.selectionStart;
    const start = field.value.lastIndexOf("\n", end - 1) + 1;
    const spaces = Math.min(/^ */.exec(field.value.slice(start))?.[0].length ?? 0, INDENT.length);
    if (spaces === 0) return;
    field.setSelectionRange(start, start + spaces);
    insert("");
    field.setSelectionRange(Math.max(start, end - spaces), Math.max(start, end - spaces));
  };

  field.addEventListener("keydown", pressKey);
  field.addEventListener("input", () => {
    draw();
    onChange(field.value);
  });
  draw();

  return {
    element: h("div.editor", {}, h("pre", { "aria-hidden": "true" }, copy), field),
    /** Current code. */
    get text() {
      return field.value;
    },
    /** Replaces the whole code. @param {string} content */
    set text(content) {
      field.focus();
      field.select();
      insert(content);
    },
    /**
     * Enters the path of the learner's file in the line `my_file <- "..."`.
     *
     * @param {string} path
     */
    enterFile(path) {
      const place = /^my_file <- "([^"\n]*)"/m.exec(field.value);
      field.focus();
      if (place) {
        const start = place.index + 'my_file <- "'.length;
        field.setSelectionRange(start, start + place[1].length);
      }
      insert(path);
    },
  };
}
