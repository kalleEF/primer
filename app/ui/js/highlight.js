// @ts-check
/** Colours for R code. */

import { h } from "./dom.js";

const TOKENS =
  /(?<comment>#.*)|(?<text>"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|(?<blank>____)|(?<word>\b(?:function|if|else|for|while|in|return|library|TRUE|FALSE|NULL|NA|NA_real_)\b)/g;

/**
 * Splits R code into plain text and coloured elements.
 *
 * @param {string} source
 * @returns {(string | HTMLElement)[]}
 */
export function colour(source) {
  /** @type {(string | HTMLElement)[]} */
  const parts = [];
  let position = 0;
  for (const found of source.matchAll(TOKENS)) {
    const kind = Object.entries(found.groups ?? {}).find(([, value]) => value !== undefined)?.[0];
    const open = kind === "text" && found[0].includes("____") ? "blank" : "";
    parts.push(source.slice(position, found.index), h(`span.${kind}`, { class: open }, found[0]));
    position = found.index + found[0].length;
  }
  parts.push(source.slice(position));
  return parts;
}

/**
 * Creates an element with coloured R code.
 *
 * @param {string} source
 * @param {string} [name] Description for screen readers.
 */
export function codeBlock(source, name = "R script") {
  return h("pre", { tabindex: 0, "aria-label": name }, h("code", {}, colour(source)));
}
