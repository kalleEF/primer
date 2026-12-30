// @ts-check
/** Small helpers for building the interface. */

/** @typedef {Node | string | number | null | undefined | false} Child */

/**
 * Creates an element. The name may contain classes, for example `button.primary`. Properties that
 * start with `on` are event handlers; all others become attributes.
 *
 * @param {string} name
 * @param {Record<string, any>} [properties]
 * @param {...(Child | Child[])} children
 * @returns {HTMLElement}
 */
export function h(name, properties = {}, ...children) {
  const [tag, ...classes] = name.split(".");
  const element = document.createElement(tag);
  if (classes.length > 0) element.className = classes.join(" ");
  for (const [key, value] of Object.entries(properties)) {
    if (value === null || value === undefined || value === false) continue;
    if (key.startsWith("on")) element.addEventListener(key.slice(2), value);
    else if (key === "class") element.className = `${element.className} ${value}`.trim();
    else if (key === "value") /** @type {HTMLInputElement} */ (element).value = value;
    else element.setAttribute(key, value === true ? "" : String(value));
  }
  element.append(...present(children));
  return element;
}

/**
 * Replaces the content of an element. Missing children are skipped, as in `h`.
 *
 * @param {HTMLElement} element
 * @param {...(Child | Child[])} children
 */
export function fill(element, ...children) {
  element.replaceChildren(...present(children));
}

/** @param {(Child | Child[])[]} children */
function present(children) {
  return children
    .flat()
    .filter((child) => child !== null && child !== undefined && child !== false)
    .map((child) => (child instanceof Node ? child : String(child)));
}

/**
 * Creates an element with HTML from the renderer of the core and typesets its formulas. Never call
 * this function with text from any other origin.
 *
 * @param {string} name
 * @param {string} safeHtml
 * @param {Record<string, any>} [properties]
 */
export function rendered(name, safeHtml, properties = {}) {
  const element = h(name, properties);
  element.innerHTML = safeHtml;
  typeset(element);
  return element;
}

/**
 * Turns the LaTeX source of all formulas into typeset formulas.
 *
 * @param {HTMLElement} root
 */
export function typeset(root) {
  for (const element of root.querySelectorAll(".math:not([data-typeset])")) {
    const formula = /** @type {HTMLElement} */ (element);
    const source = formula.textContent ?? "";
    formula.dataset.typeset = "true";
    // @ts-ignore KaTeX is a global object.
    window.katex.render(source, formula, {
      displayMode: formula.classList.contains("display"),
      throwOnError: false,
      strict: "ignore",
      trust: false,
    });
  }
  for (const formula of root.querySelectorAll(INLINE)) {
    const block = formula.parentElement?.closest(BLOCKS);
    if (block) widths.observe(block);
  }
}

/** Formulas in the text, and the blocks of text around them. */
const INLINE = ".math:not(.display)";
const BLOCKS = "p, li, dd, label, div";

/**
 * A formula in the text breaks between its terms, but never inside a root or a bracket. If such a term
 * is wider than the text, the formula gets a line of its own, on which a finger can move it.
 */
const widths = new ResizeObserver((entries) => {
  for (const { target, contentRect } of entries) {
    for (const formula of target.querySelectorAll(INLINE)) {
      if (formula.parentElement?.closest(BLOCKS) !== target) continue;
      const terms = /** @type {HTMLElement[]} */ ([...formula.querySelectorAll(".katex-html > *")]);
      const longest = Math.max(0, ...terms.map((term) => term.offsetWidth));
      formula.classList.toggle("wide", longest > contentRect.width);
    }
  }
});

const SHAPES = {
  right: '<circle cx="12" cy="12" r="10"/><path d="m7.5 12.5 3 3 6-7"/>',
  wrong: '<circle cx="12" cy="12" r="10"/><path d="m8.5 8.5 7 7m0-7-7 7"/>',
  close: '<path d="m6 6 12 12M18 6 6 18"/>',
  trash: '<path d="M4 7h16M9 7V4h6v3m-8 0 1 13h8l1-13"/>',
  lock: '<path d="M6 11h12v9H6zM8.5 11V8a3.5 3.5 0 0 1 7 0v3"/>',
};

/**
 * Creates a decorative symbol.
 *
 * @param {keyof typeof SHAPES} name
 */
export function symbol(name) {
  const holder = document.createElement("span");
  holder.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${SHAPES[name]}</svg>`;
  return /** @type {SVGElement} */ (holder.firstChild);
}

/**
 * Returns the element with an identifier that is part of `index.html`.
 *
 * @param {string} id
 */
export function byId(id) {
  const element = document.getElementById(id);
  if (!element) throw new Error(`index.html lacks #${id}`);
  return element;
}
