// @ts-check
/** Primers that are not released yet: why they are closed, and what the learner can do about it. */

import { copy, inBrowser, PROJECT } from "./app.js";
import { h } from "./dom.js";

/** @import * as T from "./types.js" */

/**
 * Explains why a package is not open, and what the learner can do about it.
 *
 * @param {T.PackageCard} entry
 * @param {T.Release | null} release
 * @param {T.Issue[]} issues
 */
function whyClosed(entry, release, issues) {
  switch (release?.state) {
    case "missing_sources":
      return missingSources(release.sources);
    case "in_review":
      return h("p.facts", {}, "The review is not finished yet. There is nothing you need to do.");
    case "changed":
      return h(
        "p.facts",
        {},
        entry.origin === "git_hub"
          ? "Its files differ from the released version. Look for new packages to restore them."
          : "Its files differ from the released version. Import the ZIP file again to restore them.",
      );
    case "unsafe":
      return h(
        "p.facts",
        {},
        "It contains code that reaches beyond the practice, so Primer does not open it. Ask Claude to correct the package.",
      );
    case "open":
      return null;
    default:
      return unreadable(issues);
  }
}

/** Why the package is closed, with the request for missing texts. @param {T.PackageCard} entry */
export function closedNote(entry) {
  const { title, release, issues } = entry;
  return h("div.closed-note", {}, whyClosed(entry, release, issues), copyRequest(title, release));
}

/** The same for a newer version. Learning goes on with the released one. @param {T.PackageCard} entry */
export function upcomingNote(entry) {
  if (!entry.upcoming) return null;
  const { version, release, issues } = entry.upcoming;
  return h(
    "div.closed-note",
    {},
    h(
      "p.facts",
      {},
      `${version ? `Version ${version}` : "A new version"} is in preparation. You can go on with ${entry.version ? `version ${entry.version}` : "this one"}.`,
    ),
    whyClosed(entry, release, issues),
    copyRequest(entry.title, release),
  );
}

/** Button that copies a request for the missing texts. @param {string} title @param {T.Release | null} release */
function copyRequest(title, release) {
  if (release?.state !== "missing_sources") return null;
  const copied = "Copied. Paste the request into a conversation with Claude and attach the files.";
  return h(
    "div.actions",
    {},
    h(
      "button.button.small",
      { type: "button", onclick: () => copy(requestFor(title, release.sources), copied) },
      "Copy request",
    ),
  );
}

/** @param {T.Issue[]} issues */
function unreadable(issues) {
  return h(
    "div",
    {},
    h("p.facts", {}, "Primer cannot read this package."),
    h(
      "ul.bullets.soft",
      {},
      issues.slice(0, 3).map((issue) => h("li", {}, `${issue.file}: ${issue.message}`)),
    ),
  );
}

/** @param {T.MissingSource[]} sources */
function missingSources(sources) {
  return h(
    "div",
    {},
    h(
      "p.facts",
      {},
      sources.length === 1
        ? "One important text is missing. If you have access to it, send it to Claude for the checks. " +
            "The text itself is never published."
        : `${sources.length} important texts are missing. If you have access to them, send them to Claude for ` +
            "the checks. The texts themselves are never published.",
    ),
    h(
      "ul.missing",
      {},
      sources.map((source) =>
        h(
          "li",
          {},
          h("p", {}, source.reference),
          h("p.soft", {}, source.reasons.join(" ")),
          source.address ? h("a", { href: source.address }, "Open the page of the source") : null,
        ),
      ),
    ),
  );
}

/**
 * Request that the learner takes into a conversation with Claude.
 *
 * @param {string} title
 * @param {T.MissingSource[]} sources
 */
function requestFor(title, sources) {
  const texts = sources.map((source) => `- ${source.reference}`).join("\n");
  return (
    `Please finish my Primer package "${title}". I attach the texts that are missing:\n${texts}\n` +
    "They are for the checks only and never go into the package or the public repository."
  );
}

/** What a visitor has to know before a text goes to the project. */
export const ON_GITHUB =
  "GitHub shows the text before you send it, asks you to sign in, and publishes it under your name there.";

/**
 * The way to the people who write the primers: to Claude in the program, and to the project on GitHub in
 * the web app.
 *
 * @param {string} title Title of a report on GitHub.
 * @param {() => string | null} text Without a text, nothing happens.
 * @param {{ primary?: boolean }} [options]
 */
export function requestButton(title, text, { primary = false } = {}) {
  const style = primary ? "primary" : "small";
  if (!inBrowser()) {
    const properties = {
      type: "button",
      "aria-label": `Copy the request for Claude: ${title}`,
      onclick: () => {
        const request = text();
        if (request) copy(request, "Copied. Paste it into a conversation with Claude.");
      },
    };
    return h(`button.button.${style}`, properties, "Copy the request for Claude");
  }
  // The address is made when the link is used, because the text may still change
  const link = /** @type {HTMLAnchorElement} */ (
    h(`a.button.${style}`, { href: `${PROJECT}/issues/new` }, "Suggest it on GitHub")
  );
  link.addEventListener("click", (event) => {
    const body = text();
    if (body) link.href = `${PROJECT}/issues/new?${new URLSearchParams({ title, body })}`;
    else event.preventDefault();
  });
  return link;
}
