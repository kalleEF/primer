// @ts-check
/** The learner's remarks, and the way to those who correct the primers. */

import { api } from "../api.js";
import { address, announce, app, inBrowser, notify, PROJECT, readableDate } from "../app.js";
import { fill, h } from "../dom.js";
import { KINDS } from "../remarks.js";

/** @import * as T from "../types.js" */

const NAMES = Object.fromEntries(KINDS);

/** Longest address that GitHub accepts for a new issue with some reserve. */
const LONGEST = 7000;

/** @param {HTMLElement} page */
export async function remarksView(page) {
  const [remarks, { packages }] = await Promise.all([api.remarks(), api.library()]);
  /** Current versions of the packages. @type {Map<string, string>} */
  const versions = new Map(packages.flatMap((entry) => (entry.version ? [[entry.id, entry.version]] : [])));
  app.remarks = remarks;
  draw(page, versions);
}

/** @param {HTMLElement} page @param {Map<string, string>} versions */
function draw(page, versions) {
  const { remarks } = app;
  const waiting = remarks.filter((remark) => remark.copied === null);
  const copied = remarks.filter((remark) => remark.copied !== null);
  /** @param {T.Remark[]} changed */
  const update = (changed) => {
    app.remarks = changed;
    announce("remarks");
    draw(page, versions);
  };
  const list = (/** @type {T.Remark[]} */ entries) =>
    h(
      "ul.remarks",
      {},
      entries.map((remark) => entryOf(remark, versions.get(remark.package), update)),
    );
  fill(
    page,
    h("h1", {}, "Remarks"),
    h(
      "p.lead",
      {},
      inBrowser()
        ? "Passages that you have marked as wrong or unclear. Report them to the project. Each one is checked against the sources, and the primer is corrected if you are right."
        : "Passages that you have marked as wrong or unclear. Paste them into a conversation with Claude. It checks each one against the sources and corrects the primer.",
    ),
    remarks.length === 0
      ? h(
          "p.block-of-page",
          {},
          "There are no remarks yet. Select a passage in a primer and choose “Mark as wrong or unclear”. The button with this name in the contents marks a whole page.",
        )
      : null,
    waiting.length > 0
      ? h(
          "section.block-of-page",
          { id: "waiting-remarks" },
          h("h2", {}, "Not passed on yet"),
          ways(waiting, update),
          list(waiting),
        )
      : null,
    copied.length > 0
      ? h(
          "section.block-of-page",
          { id: "copied-remarks" },
          h("h2", {}, inBrowser() ? "Passed on" : "Copied"),
          h(
            "div.actions",
            {},
            h(
              "button.button.small",
              {
                type: "button",
                onclick: () => (inBrowser() ? report(copied, update) : handOver(copied, update)),
              },
              inBrowser() ? "Report them once more" : "Copy them once more",
            ),
          ),
          list(copied),
        )
      : null,
  );
}

/**
 * Buttons that pass the remarks on. Visitors of the web app report them to the project. Whoever
 * maintains the primers takes them to Claude.
 *
 * @param {T.Remark[]} remarks
 * @param {(changed: T.Remark[]) => void} update
 */
function ways(remarks, update) {
  const forClaude = remarks.length === 1 ? "Copy it for Claude" : `Copy all ${remarks.length} for Claude`;
  const copy = { type: "button", id: "copy-remarks", onclick: () => handOver(remarks, update) };
  if (!inBrowser()) return h("div.actions", {}, h("button.button.primary", copy, forClaude));
  return h(
    "div",
    {},
    h(
      "div.actions",
      {},
      h(
        "button.button.primary",
        { type: "button", id: "report-remarks", onclick: () => report(remarks, update) },
        remarks.length === 1 ? "Report it on GitHub" : `Report all ${remarks.length} on GitHub`,
      ),
      h("button.button.plain", copy, forClaude),
    ),
    h(
      "p.soft.after-list",
      {},
      "GitHub shows the text before you send it, asks you to sign in, and publishes it under your name there. The message for Claude is for people who maintain primers with it.",
    ),
  );
}

/**
 * Opens a new issue of the project with the remarks. The learner sends it.
 *
 * @param {T.Remark[]} remarks
 * @param {(changed: T.Remark[]) => void} update
 */
async function report(remarks, update) {
  const texts = remarks.map((remark) =>
    [
      `**${NAMES[remark.kind]}** in "${remark.title}", version ${remark.version}: ${remark.place}`,
      remark.passage ? `> ${remark.passage.replace(/\s+/g, " ")}` : "",
      remark.comment,
    ]
      .filter(Boolean)
      .join("\n\n"),
  );
  const titles = [...new Set(remarks.map((remark) => remark.title))];
  const title = `Remarks on ${titles.length === 1 ? titles[0] : `${titles.length} primers`}`;
  const body = texts.join("\n\n---\n\n");
  const page = `${PROJECT}/issues/new?`;
  let target = page + new URLSearchParams({ title, body });
  if (target.length > LONGEST) {
    try {
      await navigator.clipboard.writeText(body);
    } catch {
      notify("Your remarks are too long for one report. Delete those that you do not want to report.");
      return;
    }
    notify("Your remarks were copied, because they are too long for the address. Paste them on GitHub.", {
      lasting: true,
    });
    target = page + new URLSearchParams({ title });
  }
  api.openLink(target);
  update(await api.noteCopied(remarks.map((remark) => remark.id)));
}

/**
 * Copies the message for Claude. The remarks only count as copied if this has worked.
 *
 * @param {T.Remark[]} remarks
 * @param {(changed: T.Remark[]) => void} update
 */
async function handOver(remarks, update) {
  const ids = remarks.map((remark) => remark.id);
  const message = await api.remarksMessage(ids);
  try {
    await navigator.clipboard.writeText(message);
  } catch {
    notify("Copying is not possible at the moment.");
    return;
  }
  notify("Copied. Paste the remarks into a conversation with Claude.");
  update(await api.noteCopied(ids));
}

/**
 * @param {T.Remark} remark
 * @param {string | undefined} current Version of the primer in the library.
 * @param {(changed: T.Remark[]) => void} update
 */
function entryOf(remark, current, update) {
  const target =
    remark.part === "sheet"
      ? address("sheets")
      : address(
          "package",
          remark.package,
          ...(remark.part === "overview" ? [] : [remark.part]),
          ...(remark.section ? [remark.section] : []),
        );
  return h(
    "li.remark",
    { "data-kind": remark.kind },
    h(
      "div",
      {},
      h("p", {}, h("strong", {}, NAMES[remark.kind]), " in ", h("a", { href: target }, remark.title)),
      h("p.soft", {}, `${remark.place}. Version ${remark.version}, ${readableDate(remark.at)}.`),
      remark.passage ? h("blockquote.passage", {}, remark.passage) : null,
      remark.comment ? h("p.comment", {}, remark.comment) : null,
      current && current !== remark.version
        ? h("p.soft", {}, `This primer has changed since then. Version ${current} is in the library.`)
        : null,
    ),
    h(
      "button.button.small",
      {
        type: "button",
        "aria-label": `Delete the remark on ${remark.place}`,
        onclick: async () => update(await api.deleteRemark(remark.id)),
      },
      "Delete",
    ),
  );
}
