// @ts-check
/**
 * What the learner wants to work through. The plan decides which part comes next. Every part stays
 * open, whatever the plan says.
 */

import { ORDER, partInSentence, sentenceCase } from "./app.js";

/** @import * as T from "./types.js" */

/**
 * The choices at the start. The last one has no parts of its own, because the learner picks them.
 *
 * @type {{ id: string, title: string, about: string, parts: T.Part[] | null }[]}
 */
export const PLANS = [
  {
    id: "full",
    title: "The full primer",
    about: "Explainer, toy example, real-world example and quiz. The R practice is a second session.",
    parts: ORDER,
  },
  {
    id: "quiz-first",
    title: "Quiz first",
    about: "For a topic that you know. Then only the sections behind your mistakes, and the R practice.",
    parts: ["quiz", "practice"],
  },
  {
    id: "quiz",
    title: "Only the quiz",
    about: "The result names the sections that are worth reading.",
    parts: ["quiz"],
  },
  {
    id: "practice",
    title: "Only the R practice",
    about: "The concept with real data in R.",
    parts: ["practice"],
  },
  { id: "own", title: "My own choice", about: "Pick the parts that you need.", parts: null },
];

/** The parts that together complete a primer. */
export const COMPLETING = /** @type {const} */ (["quiz", "practice"]);

/** Parts of the plan. Before the choice, it is the full primer. @param {T.PackageView} view */
export function planOf(view) {
  return view.plan ?? ORDER;
}

/** The choice that has exactly these parts. @param {T.Part[]} parts */
export function planWith(parts) {
  const same = (/** @type {T.Part[]} */ other) => other.join() === parts.join();
  return PLANS.find((plan) => plan.parts !== null && same(plan.parts)) ?? PLANS[PLANS.length - 1];
}

/**
 * The next open part of the plan: the first one behind `after`, otherwise the first one of all.
 *
 * @param {T.PackageView} view
 * @param {T.Part} [after]
 */
export function nextPart(view, after) {
  const open = planOf(view).filter((part) => part !== after && !view.parts.includes(part));
  const place = after ? ORDER.indexOf(after) : -1;
  return open.find((part) => ORDER.indexOf(part) > place) ?? open[0];
}

/** Expected duration in words. @param {T.Part[]} parts @param {T.Manifest["minutes"]} minutes */
export function duration(parts, minutes) {
  const first = parts.filter((part) => part !== "practice");
  const sum = first.reduce((total, part) => total + minutes[part], 0);
  const practice = `R practice: about ${minutes.practice} minutes`;
  if (first.length === 0) return `${practice}.`;
  const name = first.length === 1 ? sentenceCase(partInSentence(first[0])) : "First session";
  return parts.includes("practice")
    ? `${name}: about ${sum} minutes. ${practice}.`
    : `${name}: about ${sum} minutes.`;
}

/** Expected minutes, with those of the R practice behind a plus. @param {T.Part[]} parts @param {T.Manifest["minutes"]} minutes */
export function shortDuration(parts, minutes) {
  const first = parts.filter((part) => part !== "practice").reduce((sum, part) => sum + minutes[part], 0);
  const both = [first, parts.includes("practice") ? minutes.practice : 0].filter((sum) => sum > 0);
  return `${both.join(" + ")} min`;
}
