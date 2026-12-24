// @ts-check
/** Overview, texts, toy example and evidence of a package. */

import { api } from "../api.js";
import { announce, app, copy, go, openPackage, PARTS, points, problemBox, readableDate } from "../app.js";
import { byId, fill, h, rendered } from "../dom.js";
import { addNotes, connectCites } from "../evidence.js";
import { codeBlock } from "../highlight.js";

/** @import * as T from "../types.js" */

/** Order in which the parts are meant to be worked through. */
const ORDER = /** @type {T.Part[]} */ (["explainer", "toy", "case", "quiz"]);

/** @param {HTMLElement} page */
export function overviewView(page) {
  const view = openPackage();
  const { manifest } = view;
  const next = ORDER.find((part) => !view.parts.includes(part));
  fill(
    page,
    h("h1", {}, manifest.title),
    h("p.lead", {}, manifest.subtitle),
    h(
      "div.block-of-page",
      {},
      h("h2", {}, "What you can do afterwards"),
      h(
        "ol.goals",
        {},
        manifest.goals.map((goal) => h("li", {}, goal.text)),
      ),
    ),
    h(
      "div.actions.block-of-page",
      {},
      next
        ? h(
            "button.button.primary",
            { type: "button", onclick: () => go("package", manifest.id, next) },
            view.parts.length === 0
              ? `Start with the ${PARTS[next].toLowerCase()}`
              : `Continue with the ${PARTS[next].toLowerCase()}`,
          )
        : h(
            "button.button.primary",
            { type: "button", onclick: () => go("package", manifest.id, "refresher") },
            "Refresh this concept",
          ),
      h(
        "span.soft",
        {},
        `About ${ORDER.reduce((sum, part) => sum + manifest.minutes[part], 0)} minutes in total`,
      ),
    ),
    manifest.prerequisites.length > 0
      ? h(
          "section.block-of-page",
          {},
          h("h2", {}, "Good to know beforehand"),
          h(
            "dl.pairs",
            {},
            manifest.prerequisites.map((entry) =>
              h("div", {}, h("dt", {}, entry.term), h("dd", {}, entry.explanation)),
            ),
          ),
        )
      : null,
    h(
      "section.block-of-page",
      {},
      h("h2", {}, "Scope"),
      h(
        "ul.bullets",
        {},
        manifest.scope.includes.map((entry) => h("li", {}, entry)),
      ),
    ),
    manifest.scope.excludes.length > 0
      ? h(
          "section.block-of-page",
          {},
          h("h2", {}, "Left out on purpose"),
          h(
            "dl.pairs",
            {},
            manifest.scope.excludes.map((entry) =>
              h("div", {}, h("dt", {}, entry.topic), h("dd", {}, entry.reason)),
            ),
          ),
        )
      : null,
    h(
      "section.block-of-page",
      {},
      h("h2", {}, "Topics that could follow"),
      h(
        "dl.pairs",
        {},
        manifest.follow_ups.map((entry) => h("div", {}, h("dt", {}, entry.title), h("dd", {}, entry.why))),
      ),
    ),
    view.sessions.length > 0
      ? h(
          "section.block-of-page",
          {},
          h("h2", {}, "Your results so far"),
          h(
            "ul.bullets",
            {},
            [...view.sessions]
              .reverse()
              .map((session) =>
                h(
                  "li",
                  {},
                  `${session.mode === "quiz" ? "Quiz" : "Refresher"} on ${readableDate(session.at)}: ${points(session.score)} of ${session.total} points`,
                ),
              ),
          ),
        )
      : null,
  );
}

/**
 * Explainer or real-world example.
 *
 * @param {HTMLElement} page
 * @param {"explainer" | "case"} part
 * @param {string | undefined} section
 */
export function documentView(page, part, section) {
  const view = openPackage();
  const document_ = view[part];
  const prose = rendered("div.prose", document_.html);
  const reading = h("div.reading", {}, prose);
  const marker = /** @type {HTMLInputElement} */ (
    h("input", {
      type: "checkbox",
      onchange: () => reading.classList.toggle("show-evidence", marker.checked),
    })
  );
  fill(
    page,
    h("h1", {}, part === "explainer" ? view.manifest.title : PARTS.case),
    part === "explainer" ? h("p.lead", {}, view.manifest.subtitle) : null,
    h(
      "div.reading-tools",
      {},
      h("label.switch", {}, marker, "Highlight everything that is backed by a source"),
    ),
    reading,
    endOfPart(part),
  );
  addNotes(prose);
  connectLinks(prose);
  followSections(prose, document_.sections);
  if (section) document.getElementById(`sec-${section}`)?.scrollIntoView({ block: "start" });
}

/**
 * Links inside a text open in the browser of the computer.
 *
 * @param {HTMLElement} root
 */
function connectLinks(root) {
  for (const link of root.querySelectorAll("a")) link.setAttribute("rel", "noreferrer");
}

/**
 * Remembers the visible section, so that the tutor knows where the learner is.
 *
 * @param {HTMLElement} prose
 * @param {{ id: string, title: string }[]} sections
 */
function followSections(prose, sections) {
  const desk = byId("desk");
  const update = () => {
    if (!prose.isConnected) {
      desk.removeEventListener("scroll", update);
      return;
    }
    const limit = desk.clientHeight * 0.4;
    const current = sections.findLast((section) => {
      const heading = document.getElementById(`sec-${section.id}`);
      return heading !== null && heading.getBoundingClientRect().top < limit;
    });
    app.situation.section = (current ?? sections[0])?.title ?? null;
  };
  desk.addEventListener("scroll", update, { passive: true });
  update();
}

/** @param {T.Part} part */
function endOfPart(part) {
  const view = openPackage();
  const id = view.manifest.id;
  const next = ORDER[ORDER.indexOf(part) + 1];
  const done = view.parts.includes(part);
  const problem = h("div");
  return h(
    "div.end-of-part",
    {},
    h(
      "div.actions",
      {},
      h(
        "button.button.primary",
        {
          type: "button",
          onclick: async () => {
            try {
              if (!done) {
                view.parts = await api.markPart(id, part, true);
                announce("parts");
              }
              go("package", id, next);
            } catch (error) {
              problem.replaceChildren(problemBox(error));
            }
          },
        },
        done ? `Go to the ${PARTS[next].toLowerCase()}` : `Done, go to the ${PARTS[next].toLowerCase()}`,
      ),
      done
        ? h(
            "button.button.plain",
            {
              type: "button",
              onclick: async () => {
                view.parts = await api.markPart(id, part, false);
                announce("parts");
                problem.closest(".end-of-part")?.replaceWith(endOfPart(part));
              },
            },
            "Mark as open again",
          )
        : null,
    ),
    problem,
  );
}

/** @param {HTMLElement} page */
export function toyView(page) {
  const { toy } = openPackage();
  const frame = /** @type {HTMLIFrameElement} */ (
    h("iframe.toy-frame", { title: "Interactive figure", sandbox: "allow-scripts", src: toy.address })
  );

  /** @param {MessageEvent} event */
  const receive = (event) => {
    if (!frame.isConnected) {
      removeEventListener("message", receive);
      return;
    }
    const message = event.data;
    if (event.source !== frame.contentWindow || message?.source !== "primer-toy") return;
    if (message.type === "state") {
      const { state, values, compared, note } = message;
      app.situation.toy = { state, values, compared, note };
    } else if (message.type === "height" && Number.isFinite(message.height)) {
      frame.style.height = `${Math.min(Math.max(message.height, 200), 6000)}px`;
    }
  };
  addEventListener("message", receive);
  frame.addEventListener("load", () => sendTheme(frame));

  fill(
    page,
    h("h1", {}, PARTS.toy),
    h(
      "p.lead",
      {},
      "Make a prediction first, then move the controls. The numbers are invented and small enough to follow by hand.",
    ),
    frame,
    h(
      "section.script",
      {},
      h(
        "div.script-head",
        {},
        h("h2", {}, "The same example in R"),
        h(
          "button.button.small",
          { type: "button", onclick: () => copy(toy.script, "The R script was copied.") },
          "Copy script",
        ),
      ),
      codeBlock(toy.script),
    ),
    endOfPart("toy"),
  );
}

/** @param {HTMLIFrameElement} frame */
export function sendTheme(frame) {
  const theme = document.documentElement.dataset.theme === "dark" ? "dark" : "light";
  // The frame has no origin of its own, so its address cannot be named here.
  frame.contentWindow?.postMessage({ source: "primer", type: "theme", theme }, "*");
}

const STEPS = /** @type {Record<string, string>} */ ({
  identity: "Sources exist and match their registry entry",
  support: "Statements are supported by their sources",
  numbers: "Numbers were calculated a second time",
  quiz: "Questions were solved without the answer key",
  structure: "All files follow the format",
});

const READ = {
  full_text: "read in full",
  part: "relevant parts read",
  abstract: "abstract read",
  not_read: "further reading, not checked",
};

const KINDS = /** @type {Record<string, string>} */ ({
  textbook: "Textbook",
  handbook: "Handbook",
  methods: "Methods paper",
  teaching: "Teaching resource",
  application: "Study",
  policy: "Policy document",
  software: "Software documentation",
});

/** @param {HTMLElement} page */
export function evidenceView(page) {
  const { verification, seal, sources, claims, issues, manifest } = openPackage();
  const list = h(
    "ul.statements",
    {},
    claims.map((claim) =>
      h(
        "li",
        {},
        h("span.soft", {}, claim.id),
        rendered("div", claim.text),
        h(
          "button.cite",
          { type: "button", "data-claims": claim.id, "aria-label": `Evidence for ${claim.id}` },
          "Source",
        ),
      ),
    ),
  );
  connectCites(list);
  fill(
    page,
    h("h1", {}, "Evidence"),
    h(
      "p.lead",
      {},
      `How version ${manifest.version} of this package was checked on ${readableDate(verification.completed)}.`,
    ),
    sealBox(seal),
    h(
      "section.block-of-page",
      {},
      h("h2", {}, "Checks"),
      h(
        "ul.checks",
        {},
        verification.steps.map((step) =>
          h(
            "li",
            {},
            h("span.tick.done"),
            h(
              "div",
              {},
              h(
                "strong",
                {},
                STEPS[step.id] ?? step.id,
                step.result === "passed_with_notes" ? " (with notes)" : "",
              ),
              h("span.soft", {}, step.details),
            ),
          ),
        ),
      ),
      h(
        "p.soft",
        { style: "margin-top: 1rem" },
        verification.checked_by === "separate_agent"
          ? "The support check was carried out by a separate agent that had not seen the writing process."
          : "The support check was carried out in a separate second pass.",
      ),
    ),
    h(
      "section.block-of-page",
      {},
      h("h2", {}, "What remains open"),
      verification.open_points.length > 0
        ? h(
            "ul.bullets",
            {},
            verification.open_points.map((point) => h("li", {}, point)),
          )
        : h("p", {}, "No open points were recorded."),
    ),
    issues.length > 0
      ? h(
          "section.block-of-page",
          {},
          h("h2", {}, "Deviations from the package format"),
          h(
            "ul.bullets",
            {},
            issues.map((issue) => h("li", {}, `${issue.file}: ${issue.message}`)),
          ),
        )
      : null,
    h(
      "section.block-of-page",
      { style: "max-width: none" },
      h("h2", {}, "Sources"),
      h(
        "ul.sources",
        {},
        sources.map((source) =>
          h(
            "li",
            {},
            h("span.id", {}, source.id),
            h(
              "div",
              {},
              h("p.reference", {}, source.reference),
              h(
                "p.soft",
                {},
                `${KINDS[source.kind] ?? source.kind}, ${READ[source.read]}. ${source.used_for} Identity confirmed by ${source.identity.registry} on ${readableDate(source.identity.checked)}.`,
                source.notice ? ` Notice: ${source.notice}` : "",
              ),
              source.address
                ? h(
                    "a",
                    { href: source.address },
                    source.open ? "Open the source" : "Open the source (access may be restricted)",
                  )
                : null,
            ),
          ),
        ),
      ),
    ),
    h("section.block-of-page", { style: "max-width: none" }, h("h2", {}, "Statements"), list),
  );
}

/** @param {T.Seal} seal */
function sealBox(seal) {
  if (seal.state === "intact") {
    return h(
      "div.state.good.block-of-page",
      {},
      h("strong", {}, "Unchanged since the final check"),
      h("span", {}, `All files match the checksums from ${readableDate(seal.sealed)}.`),
    );
  }
  if (seal.state === "missing") {
    return h(
      "div.problem.block-of-page",
      {},
      h("strong", {}, "This package has no seal, so later changes cannot be noticed."),
    );
  }
  const words = { modified: "was changed", added: "was added", removed: "was removed" };
  return h(
    "div.problem.block-of-page",
    {},
    h("strong", {}, `Files were changed after the final check on ${readableDate(seal.sealed)}`),
    h(
      "ul.bullets",
      {},
      seal.differences.map((entry) => h("li", {}, `${entry.file} ${words[entry.kind]}`)),
    ),
  );
}
