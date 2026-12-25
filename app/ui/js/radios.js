// @ts-check
/** Groups of buttons of which one is chosen. They follow the keys that people know from forms. */

import { h } from "./dom.js";

/**
 * Creates the group. Tab leads to the chosen button, the arrow keys choose among all of them.
 *
 * @param {string} name Element with its classes, as in `h`.
 * @param {string} label
 * @param {HTMLElement[]} buttons
 * @param {{ chosen: number, onChoose: (index: number) => void }} options
 */
export function radioGroup(name, label, buttons, { chosen, onChoose }) {
  /** @param {number} index */
  const mark = (index) => {
    buttons.forEach((button, position) => {
      button.setAttribute("aria-checked", String(position === index));
      button.tabIndex = position === index || (index < 0 && position === 0) ? 0 : -1;
    });
  };
  /** @param {number} index */
  const choose = (index) => {
    mark(index);
    onChoose(index);
  };

  buttons.forEach((button, index) => {
    button.setAttribute("role", "radio");
    button.addEventListener("click", () => choose(index));
    button.addEventListener("keydown", (event) => {
      const steps = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 };
      const step = steps[/** @type {keyof typeof steps} */ (event.key)];
      if (step === undefined) return;
      event.preventDefault();
      const next = (index + step + buttons.length) % buttons.length;
      choose(next);
      buttons[next].focus();
    });
  });
  mark(chosen);
  return { element: h(name, { role: "radiogroup", "aria-label": label }, buttons), choose };
}
