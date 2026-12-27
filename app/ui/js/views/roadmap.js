// @ts-check
/** All topics by area: what is completed, what is ready, and what could come next. */

import { api } from "../api.js";
import { address, copy, inBrowser, PROJECT } from "../app.js";
import { PASS } from "../completion.js";
import { fill, h } from "../dom.js";

/** @import * as T from "../types.js" */

const NUMBERS = ["No", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"];

/** @param {HTMLElement} page */
export async function roadmapView(page) {
  const { areas, next } = await api.library();
  const topics = areas.flatMap((area) => area.topics);
  const planned = plannedTopics(areas, next, true);
  fill(
    page,
    h("h1", {}, "Roadmap"),
    topics.length > 0
      ? h(
          "p.lead",
          {},
          `${areas.length} areas with ${topics.length} topics. A primer is completed with ${PASS} per cent in its quiz and with its R practice. It then opens its section on the cheat sheet of the area.`,
        )
      : h("p.lead", {}, "The roadmap comes with the library. Look for new packages in the library first."),
    planned.length > 0
      ? h(
          "section.block-of-page",
          {},
          h("h2", {}, `${NUMBERS[planned.length] ?? planned.length} topics in line`),
          h(
            "p.soft.before-list",
            {},
            "This order is a proposal. ",
            inBrowser()
              ? [
                  "New primers are prepared with Claude and the skill of ",
                  h("a", { href: PROJECT }, "this project"),
                  ". “Copy request” is for people who work with them.",
                ]
              : "Claude can prepare any topic when you send the request.",
          ),
          h("ol.topics.in-line", {}, planned),
        )
      : null,
    topics.length > 0
      ? h("section.block-of-page.areas", {}, h("h2", {}, "All areas"), areas.map(areaBlock))
      : null,
  );
}

/**
 * Planned topics as list entries, in the given order.
 *
 * @param {T.Area[]} areas
 * @param {string[]} ids
 * @param {boolean} withRequests Whether each topic has a button that copies the request for Claude.
 */
export function plannedTopics(areas, ids, withRequests) {
  return ids.flatMap((id) => {
    const area = areas.find((entry) => entry.topics.some((topic) => topic.id === id));
    const topic = area?.topics.find((entry) => entry.id === id);
    if (!area || topic?.state !== "planned") return [];
    return h(
      "li.topic",
      {},
      h(
        "div",
        {},
        h("strong", {}, topic.title),
        h("p", {}, topic.why),
        h("p.soft", {}, `Area: ${area.title}`),
      ),
      withRequests ? requestButton(topic, area) : null,
    );
  });
}

/** Area with its topics. It opens at once if the learner can work on it. @param {T.Area} area */
function areaBlock(area) {
  const core = area.topics.filter((topic) => topic.core);
  const further = area.topics.filter((topic) => !topic.core);
  const ready = area.topics.some((topic) => topic.state === "open");
  return h(
    "details.area",
    { open: ready, id: `area-${area.id}` },
    h("summary", {}, h("h3", {}, area.title), h("span.soft", {}, progress(area))),
    h(
      "p.area-about",
      {},
      `${area.description} `,
      ready ? h("a", { href: address("sheet", area.id) }, "Open the cheat sheet") : null,
    ),
    core.length > 0 ? h("ul.area-topics", {}, core.map(row(area))) : null,
    core.length > 0 && further.length > 0 ? h("h4", {}, "Beyond the core") : null,
    further.length > 0 ? h("ul.area-topics", {}, further.map(row(area))) : null,
  );
}

/** How many of the central topics are completed. @param {T.Area} area */
export function progress(area) {
  const core = area.topics.filter((topic) => topic.core);
  const counted = core.length > 0 ? core : area.topics;
  const done = counted.filter((topic) => topic.completion.complete).length;
  return `${done} of ${counted.length} ${core.length > 0 ? "core topics" : "topics"} completed`;
}

/** @param {T.Area} area */
function row(area) {
  return (/** @type {T.Topic} */ topic) => {
    const { complete } = topic.completion;
    const open = topic.state === "open";
    return h(
      "li",
      {},
      h("span.tick", { class: complete ? "done" : "", "aria-hidden": "true" }),
      h(
        "div",
        {},
        open ? h("a", { href: address("package", topic.id) }, topic.title) : h("span.name", {}, topic.title),
        h("p.soft", {}, topic.why),
      ),
      topic.state === "planned" && !inBrowser()
        ? requestButton(topic, area)
        : h("span.state-of-topic", {}, stateOf(topic)),
    );
  };
}

/** @param {T.Topic} topic */
function stateOf(topic) {
  if (topic.completion.complete) return "Completed";
  if (topic.state === "planned") return "Planned";
  if (topic.state === "preparing") return "In preparation";
  return topic.started ? "Started" : "Ready";
}

/** @param {T.Topic} topic @param {T.Area} area */
function requestButton(topic, area) {
  const request = `Please create a Primer package on "${topic.title}" (id ${topic.id}, area "${area.title}" of the roadmap). ${topic.why}`;
  return h(
    "button.button.small",
    {
      type: "button",
      "aria-label": `Copy the request for ${topic.title}`,
      onclick: () => copy(request, "Copied. Paste the request into a conversation with Claude."),
    },
    "Copy request",
  );
}
