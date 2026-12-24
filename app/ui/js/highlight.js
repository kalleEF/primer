// @ts-check
/** Colours for R code. */

import { h } from "./dom.js";

const TOKENS =
  /(?<comment>#.*)|(?<text>"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|(?<word>\b(?:function|if|else|for|while|in|return|library|TRUE|FALSE|NULL|NA|NA_real_)\b)/g;

/**
 * Creates an element with coloured R code.
 *
 * @param {string} source
 */
export function codeBlock(source) {
  const code = h("code");
  let position = 0;
  for (const found of source.matchAll(TOKENS)) {
    const kind = Object.entries(found.groups ?? {}).find(([, value]) => value !== undefined)?.[0];
    code.append(source.slice(position, found.index), h(`span.${kind}`, {}, found[0]));
    position = found.index + found[0].length;
  }
  code.append(source.slice(position));
  return h("pre", { tabindex: 0, "aria-label": "R script" }, code);
}
