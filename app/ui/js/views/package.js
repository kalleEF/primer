// @ts-check
/** Overview, texts, toy example and evidence of a package. */

import { api } from "../api.js";
import {
  address,
  announce,
  app,
  copy,
  go,
  inBrowser,
  inWords,
  isLocked,
  notify,
  openPackage,
  ORDER,
  partInSentence,
  PARTS,
  points,
  problemBox,
  readableDate,
  scroller,
  titlesInWords,
} from "../app.js";
import { conditions, missingPart, openedMessage, openedNote, PASS, stillNeeded } from "../completion.js";
import { fill, h, rendered } from "../dom.js";
import { addNotes, connectCites } from "../evidence.js";
import { codeBlock } from "../highlight.js";
import { addEnlargers } from "../picture.js";
import { COMPLETING, duration, nextPart, planOf, PLANS, planWith, shortDuration } from "../plan.js";
import { requestButton } from "../preparing.js";
import { radioGroup } from "../radios.js";
import { drawSign, placeBlock, signedLink } from "../tree.js";

/** @import * as T from "../types.js" */

/**
 * @param {HTMLElement} page
 * @param {string | undefined} wanted Page to which a link has led although the primer is locked.
 */
export function overviewView(page, wanted) {
  const view = openPackage();
  const { manifest } = view;
  const locked = isLocked(view);
  fill(
    page,
    h("h1", {}, manifest.title),
    h("p.lead", {}, manifest.subtitle),
    view.imported ? h("p.facts", {}, "Imported from a ZIP file.") : null,
    locked ? foundations(view.place, wanted) : null,
    placeBlock(view.place),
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
    locked ? null : view.plan === null && view.parts.length === 0 ? chooser() : wayOn(),
    view.revisit.length > 0
      ? h(
          "section.block-of-page",
          { id: "revisit" },
          h("h2", {}, "Worth reading after your last quiz"),
          h("p", {}, "These sections stand behind your wrong and unsure answers."),
          h(
            "ul.bullets",
            {},
            view.revisit.map(({ part, section, title }) =>
              h(
                "li",
                {},
                h("a", { href: address("package", manifest.id, part, section) }, title),
                ` (${partInSentence(part)})`,
              ),
            ),
          ),
        )
      : null,
    cheatSheet(view.completion),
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

/**
 * What the learner has to complete before this primer opens.
 *
 * @param {T.Place} place
 * @param {string | undefined} wanted
 */
function foundations({ primer, builds_on }, wanted) {
  const missing = builds_on.filter((entry) => primer.waits_for.some(({ id }) => id === entry.id));
  const what = wanted ? `The ${wanted} opens` : "Opens";
  return h(
    "section.lock",
    { id: "locked", "aria-labelledby": "lock-title" },
    h(
      "h2",
      { id: "lock-title", tabindex: -1 },
      drawSign("locked"),
      h("span", {}, `${what} after ${titlesInWords(missing.map((entry) => entry.title))}`),
    ),
    h(
      "p",
      {},
      `This primer uses what ${missing.length === 1 ? "that one explains" : "those explain"}. It opens when you have reached ${PASS} per cent in the quiz and have finished the R practice there.`,
    ),
    missing.map((entry) =>
      h(
        "div.foundation",
        {},
        h("h3", {}, h("a", { href: address("package", entry.id) }, entry.title)),
        conditions(entry),
      ),
    ),
    h(
      "p.soft.after-list",
      {},
      "You know this already? Then the quiz and the practice are enough. You can also ",
      h("a", { href: address("settings") }, "open all primers in the settings"),
      ".",
    ),
  );
}

/** What comes next in the plan, and the way to another plan. */
function wayOn() {
  const view = openPackage();
  const { id, minutes } = view.manifest;
  const { primer } = view.place;
  const plan = planOf(view);
  const next = nextPart(view);
  const place = h("div.actions.block-of-page", { id: "way-on" });
  const change = h(
    "button.button.plain",
    { type: "button", id: "change-plan", onclick: () => place.replaceWith(chooser()) },
    "Change the plan",
  );
  if (next) {
    place.append(
      h(
        "button.button.primary",
        { type: "button", onclick: () => go("package", id, next) },
        `${view.parts.length === 0 ? "Start" : "Continue"} with the ${partInSentence(next)}`,
      ),
      h("span.soft", {}, `Your plan: ${planWith(plan).title.toLowerCase()}. ${duration(plan, minutes)}`),
      change,
    );
    return place;
  }
  // The end of a plan is not always the end of the primer
  const missing = missingPart(primer.completion);
  const rest = ORDER.filter((part) => !plan.includes(part) && !view.parts.includes(part));
  // Without this, the button would lead to the result of the last quiz
  const again = missing === "quiz" && view.parts.includes("quiz") ? ["new"] : [];
  const refresh = { type: "button", onclick: () => go("package", id, "refresher", "new") };
  if (missing) {
    place.append(
      h(
        "button.button.primary",
        { type: "button", onclick: () => go("package", id, missing, ...again) },
        missing === "practice"
          ? "Go to the R practice"
          : again.length > 0
            ? "Take the quiz again"
            : "Take the quiz",
      ),
    );
  }
  place.append(h("button.button", { ...refresh, class: missing ? "" : "primary" }, "Refresh this concept"));
  if (missing || rest.length > 0) {
    const open = missing ? stillNeeded(primer) : `Still open: ${inWords(rest.map(partInSentence))}.`;
    place.append(h("span.soft", {}, `You have finished your plan. ${open}`), change);
  }
  return place;
}

/** The choice of what to work through. */
function chooser() {
  const view = openPackage();
  const { id, minutes } = view.manifest;
  const { completion, waiting } = view.place.primer;
  const chosen = view.plan ? PLANS.indexOf(planWith(view.plan)) : 0;
  let plan = PLANS[chosen];

  const boxes = ORDER.map((part) => {
    const checked = planOf(view).includes(part);
    const box = /** @type {HTMLInputElement} */ (h("input", { type: "checkbox", value: part, checked }));
    box.addEventListener("change", () => draw());
    return h(
      "label.part-box",
      {},
      box,
      h("span", {}, PARTS[part]),
      h("span.soft", {}, `${minutes[part]} min`),
    );
  });
  const own = h("div.own-parts", { role: "group", "aria-label": "Parts" }, boxes);
  const parts = () =>
    plan.parts ??
    ORDER.filter((_, index) => /** @type {HTMLInputElement} */ (boxes[index].querySelector("input")).checked);

  const cards = PLANS.map(({ title, about, parts: fixed }) =>
    h(
      "button.option.plan",
      { type: "button" },
      h("span.key", { "aria-hidden": "true" }),
      h("span", {}, h("strong", {}, title), h("span.about", {}, about)),
      fixed ? h("span.time", {}, shortDuration(fixed, minutes)) : null,
    ),
  );
  const start = h("button.button.primary", { type: "button", id: "start-plan", onclick: () => begin() });
  const note = h("span.soft", { id: "about-plan", "aria-live": "polite" });
  const problem = h("div");
  const draw = () => {
    own.hidden = plan.parts !== null;
    const [first] = parts().filter((part) => !view.parts.includes(part));
    start.textContent = first ? `Start with the ${partInSentence(first)}` : "Keep this plan";
    start.toggleAttribute("disabled", parts().length === 0);
    const left = COMPLETING.filter((part) => !parts().includes(part) && !completion[part]);
    const without = inWords(left.map((part) => `the ${partInSentence(part)}`));
    note.textContent = without
      ? `Without ${without}, this does not complete the primer${waiting.length > 0 ? " or open those that wait for it" : ""}. You can change your plan at any time.`
      : "You can change this at any time. Every part stays open.";
  };
  const begin = async () => {
    try {
      view.plan = await api.choosePlan(id, parts());
      announce("parts");
      const next = nextPart(view);
      if (next) go("package", id, next);
      else section.replaceWith(wayOn());
    } catch (error) {
      problem.replaceChildren(problemBox(error));
    }
  };
  const group = radioGroup("div.options", "How to start", cards, {
    chosen,
    onChoose: (index) => {
      plan = PLANS[index];
      draw();
    },
  });
  const section = h(
    "section.block-of-page.chooser",
    { id: "chooser" },
    h("h2", {}, view.plan ? "Change your plan" : "How do you want to start?"),
    group.element,
    own,
    h("div.actions", {}, start, note),
    problem,
  );
  draw();
  return section;
}

/** Way to the entry on the cheat sheet. @param {T.CompletionView} view */
function cheatSheet(view) {
  return h(
    "section.block-of-page",
    { id: "cheat-sheet" },
    h("h2", {}, "Cheat sheet"),
    view.primer.completion.complete
      ? openedNote(view)
      : [
          h("p", {}, `This opens the entry of this primer on the sheet “${view.section.title}”:`),
          conditions(view.primer),
        ],
  );
}

/** @param {T.PackageView["follow_ups"][number]} topic @param {string} from */
function followUp({ title, why, primer }, from) {
  const request = `Please create a Primer package on "${title}". ${why} It follows the package "${from}". Look for its place in the skill tree first.`;
  const here = openPackage().manifest.id;
  return h(
    "li.topic",
    {},
    h("div", {}, primer ? signedLink(primer, here) : h("strong", {}, title), h("p.soft", {}, why)),
    primer || inBrowser() ? null : requestButton(title, () => request),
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
  addEnlargers(prose);
  connectLinks(prose);
  connectSkips(prose, document_.sections);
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
 * Adds the way to the next section to each note on skipping one.
 *
 * @param {HTMLElement} root
 * @param {{ id: string, title: string }[]} sections Sections of the whole page.
 */
export function connectSkips(root, sections) {
  for (const note of root.querySelectorAll(".skip-note")) {
    const heading = note.previousElementSibling;
    const index = sections.findIndex((section) => heading?.id === `sec-${section.id}`);
    const next = sections[index + 1];
    if (index < 0 || !next) continue;
    const jump = () => {
      const target = document.getElementById(`sec-${next.id}`);
      target?.scrollIntoView({ block: "start" });
      target?.setAttribute("tabindex", "-1");
      target?.focus({ preventScroll: true });
    };
    note.append(h("button.skip-button", { type: "button", onclick: jump }, `Go to “${next.title}”`));
  }
}

/**
 * Remembers the visible section, so that the tutor knows where the learner is.
 *
 * @param {{ id: string, title: string }[]} sections
 */
export function followSections(sections) {
  app.scroll = () => {
    const limit = scroller().clientHeight * 0.4;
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
  const next = nextPart(view, part);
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
  const view = await api.completion(id);
  if (view.primer.completion.complete) notify(openedMessage(view));
}

/** Time in which the figure of the toy example has to appear, in milliseconds. */
const PATIENCE = 8000;

/** @param {HTMLElement} page */
export function toyView(page) {
  const { toy } = openPackage();
  const frame = /** @type {HTMLIFrameElement} */ (
    h("iframe.toy-frame", {
      title: "Interactive figure",
      sandbox: "allow-scripts",
      src: inBrowser() ? null : toy.address,
    })
  );
  const trouble = h("div");
  let started = false;
  if (inBrowser()) {
    handOver(frame, toy.address).catch(() => {});
    // After a new version of the site, an old page may no longer show it
    setTimeout(() => {
      if (started || !frame.isConnected) return;
      const again = { type: "button", onclick: () => location.reload() };
      fill(
        trouble,
        h(
          "div.problem",
          { role: "alert" },
          h("p", {}, "The figure has not appeared. Load the page again. Your progress is stored."),
          h("div.actions", {}, h("button.button.small", again, "Load the page again")),
        ),
      );
    }, PATIENCE);
  }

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
      started = true;
      trouble.replaceChildren();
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
    h(
      "p.soft.on-narrow-screens",
      {},
      "If a figure is wider than your screen, move it sideways or turn your phone.",
    ),
    trouble,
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

/** What the toy example may do, as in the program: run its own scripts, and nothing beyond its frame. */
const TOY_RULES =
  "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; font-src data:; form-action 'none'; base-uri 'none'";

/**
 * Fetches the toy example in the web app and hands it to its frame. The frame is closed, so on its own
 * it could not use the store of the browser, and the example would need a connection each time.
 *
 * @param {HTMLIFrameElement} frame
 * @param {string} source
 */
async function handOver(frame, source) {
  const html = await (await fetch(source)).text();
  frame.srcdoc = html.replace(
    "<head>",
    `<head><meta http-equiv="Content-Security-Policy" content="${TOY_RULES}">`,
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
    h(
      "p.soft",
      {},
      `Version ${manifest.version}, released on ${readableDate(released)}. Claude, an AI model, has written it, and three independent AI reviewers have approved it.`,
    ),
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
