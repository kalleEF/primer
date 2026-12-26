// @ts-check
/** Overview, texts, toy example and evidence of a package. */

import { api } from "../api.js";
import {
  address,
  announce,
  app,
  copy,
  go,
  notify,
  openPackage,
  ORDER,
  partInSentence,
  PARTS,
  points,
  problemBox,
  readableDate,
} from "../app.js";
import { conditions, openedNote } from "../completion.js";
import { byId, fill, h, rendered } from "../dom.js";
import { addNotes, connectCites } from "../evidence.js";
import { codeBlock } from "../highlight.js";

/** @import * as T from "../types.js" */

/** @param {HTMLElement} page */
export function overviewView(page) {
  const view = openPackage();
  const { manifest } = view;
  const next = ORDER.find((part) => !view.parts.includes(part));
  const { practice, ...first } = manifest.minutes;
  const minutes = Object.values(first).reduce((sum, value) => sum + value, 0);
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
              ? `Start with the ${partInSentence(next)}`
              : `Continue with the ${partInSentence(next)}`,
          )
        : h(
            "button.button.primary",
            { type: "button", onclick: () => go("package", manifest.id, "refresher", "new") },
            "Refresh this concept",
          ),
      h(
        "span.soft",
        {},
        `First session: about ${minutes} minutes. Second session, R practice: about ${practice} minutes.`,
      ),
    ),
    cheatSheet(manifest.id, view.completion),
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
        "ul.topics",
        {},
        view.follow_ups.map((entry) => followUp(entry, manifest.title)),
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

/** Way to the section on the cheat sheet. @param {string} id @param {T.CompletionView} view */
function cheatSheet(id, view) {
  if (!view.area) return null;
  return h(
    "section.block-of-page",
    { id: "cheat-sheet" },
    h("h2", {}, "Cheat sheet"),
    view.completion.complete
      ? openedNote(view, id)
      : [
          h("p", {}, `The section of this primer on the sheet “${view.title}” opens with both of these:`),
          conditions(id, view.completion),
        ],
  );
}

/** @param {T.PackageView["follow_ups"][number]} topic @param {string} from */
function followUp(topic, from) {
  const request = `Please create a Primer package on "${topic.title}". ${topic.why} It follows my package "${from}".`;
  return h(
    "li.topic",
    {},
    h("div", {}, h("strong", {}, topic.title), h("p.soft", {}, topic.why)),
    topic.package
      ? h("a", { href: address("package", topic.package) }, "Open the primer")
      : h(
          "button.button.small",
          {
            type: "button",
            "aria-label": `Copy the request for ${topic.title}`,
            onclick: () => copy(request, "Copied. Paste the request into a conversation with Claude."),
          },
          "Copy request",
        ),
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
  followSections(document_.sections);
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
 * @param {{ id: string, title: string }[]} sections
 */
export function followSections(sections) {
  app.scroll = () => {
    const limit = byId("desk").clientHeight * 0.4;
    const current = sections.findLast((section) => {
      const heading = document.getElementById(`sec-${section.id}`);
      return heading !== null && heading.getBoundingClientRect().top < limit;
    });
    app.situation.section = (current ?? sections[0])?.title ?? null;
  };
  app.scroll();
}

/** Button that marks a part as done and leads to the next one. @param {T.Part} part */
export function endOfPart(part) {
  const view = openPackage();
  const id = view.manifest.id;
  const next = ORDER.at(ORDER.indexOf(part) + 1);
  const target = next ? partInSentence(next) : "overview";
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
                if (part === "practice") await tellCompletion(id);
                // The learner may have left meanwhile
                if (!problem.isConnected) return;
              }
              if (next) go("package", id, next);
              else go("package", id);
            } catch (error) {
              problem.replaceChildren(problemBox(error));
            }
          },
        },
        done ? `Go to the ${target}` : `Done, go to the ${target}`,
      ),
      done
        ? h(
            "button.button.plain",
            {
              type: "button",
              onclick: async () => {
                view.parts = await api.markPart(id, part, false);
                announce("parts");
                // A page that the learner has left is drawn afresh when it comes back
                if (problem.isConnected) problem.closest(".end-of-part")?.replaceWith(endOfPart(part));
              },
            },
            "Mark as open again",
          )
        : null,
    ),
    problem,
  );
}

/** Tells the learner that the practice was the last condition for the cheat sheet. @param {string} id */
async function tellCompletion(id) {
  const { title, completion } = await api.completion(id);
  if (completion.complete) {
    notify(`This primer is completed. Its section on the cheat sheet “${title}” is open.`);
  }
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
      h(
        "p",
        {},
        "Optional, about 5 minutes more. The script calculates what the figure shows, so you can run it in your own R and change the numbers. It also contains solutions to the tasks above, so open it afterwards.",
      ),
      h("details.answer", {}, h("summary", {}, "Show the script"), codeBlock(toy.script)),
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
  data: "Data set",
});

/** Where the content comes from and what remains uncertain. @param {HTMLElement} page */
export function evidenceView(page) {
  const { sources, claims, data, open_points, released, manifest } = openPackage();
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
  const dataOf = (/** @type {string} */ id) => data.filter((entry) => entry.source === id);
  fill(
    page,
    h("h1", {}, "Evidence"),
    h(
      "p.lead",
      {},
      "Every definition, published number and position in this package rests on a source that was read. Here you find all of them.",
    ),
    h("p.soft", {}, `Version ${manifest.version}, released on ${readableDate(released)}.`),
    h(
      "section.block-of-page",
      {},
      h("h2", {}, "What remains uncertain"),
      open_points.length > 0
        ? h(
            "ul.bullets",
            {},
            open_points.map((point) => h("li", {}, point)),
          )
        : h("p", {}, "No open points are known."),
    ),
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
                `${KINDS[source.kind] ?? source.kind}, ${READ[source.read]}. ${source.used_for}`,
                source.notice ? ` Notice: ${source.notice}` : "",
                dataOf(source.id).map((entry) => ` Terms of use: ${entry.licence}`),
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
