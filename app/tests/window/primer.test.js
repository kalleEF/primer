/**
 * The path of a learner through a package, from the first start to the refresher. Each test goes on
 * where the last one has ended. `program.js` explains the environment.
 */

import assert from "node:assert/strict";
import { existsSync, readFileSync, rmSync } from "node:fs";
import { join, resolve } from "node:path";
import { after, before, test } from "node:test";
import {
  ask,
  browser,
  calls,
  cell,
  changeJson,
  closeTutor,
  data,
  events,
  picture,
  publish,
  rename,
  setUp,
  start,
  stop,
  tearDown,
  update,
} from "./program.js";

before(() => setUp());
after(tearDown);

test("the first start fetches the library", async () => {
  await browser.sees("Learn a concept, check yourself, come back later");
  await picture("01-welcome");
  await browser.click("button", "Fetch the packages");
  await browser.sees("Arithmetic mean", "#next-steps .package");
  await browser.sees("About 60 minutes, and 25 for the R practice.");
  assert.ok(existsSync(join(data, "library/packages/arithmetic-mean/quiz.json")));
  await browser.sees("Averages", ".tree-section h3");
  await browser.sees("Weighted mean", ".in-line .topic");
  await picture("02-tree");
});

test("the skill tree shows what is ready, and what is planned", async () => {
  await browser.sees("0 of 1 completed, 1 planned", "#area-describing-data summary");
  const areas = await browser.run(() =>
    [...document.querySelectorAll(".area")].map((area) => [area.id, area.open]),
  );
  assert.deepEqual(areas, [
    ["area-describing-data", true],
    ["area-differences", false],
  ]);
  const cards = await browser.run(() =>
    [...document.querySelectorAll("#section-averages .primer-card")].map((card) => card.innerText.trim()),
  );
  assert.deepEqual(cards, ["Arithmetic mean\nReady", "Weighted mean\nPlanned\nBuilds on Arithmetic mean."]);
  await browser.until(
    "the line between them",
    () => document.querySelectorAll("#section-averages .lines path").length === 1,
  );
  const next = await browser.run(() =>
    [...document.querySelectorAll(".in-line a")].map((title) => title.innerText),
  );
  assert.deepEqual(next, ["Weighted mean", "Variance"]);

  // Both the wish and a planned primer lead to Claude
  const copied = await browser.runAsync(async () => {
    const texts = [];
    navigator.clipboard.writeText = async (text) => void texts.push(text);
    document.querySelector("#wish").value = "How do I compare two means?";
    document.querySelector("#wishes button").click();
    await new Promise((resolve) => setTimeout(resolve, 200));
    return texts[0];
  });
  assert.match(
    copied,
    /skill tree of Primer: How do I compare two means\?\n\nPlease find its place in the tree/,
  );
  await browser.click("#section-averages .primer-card", "Weighted mean");
  await browser.sees("This primer has not been written yet.", "#planned");
  await browser.sees("Arithmetic mean", ".surroundings");
  await picture("03-planned");
  await browser.click(".tab", "Skill tree");
});

test("the overview shows goals and scope, and the learner chooses how to start", async () => {
  await browser.click(".package button", "Start");
  await browser.sees("What you can do afterwards");
  await browser.sees("Explain why single extreme values shift the mean.", ".goals");
  await browser.sees("Needs its own package.");
  await browser.sees("Quiz with at least 75 per cent of the points, not taken yet", "#cheat-sheet");
  await browser.sees("R practice, not done yet", "#cheat-sheet");
  await browser.sees("How do you want to start?", "#chooser");
  await browser.sees("60 + 25 min", "#chooser .plan");
  await picture("04-overview");
  const button = () => browser.run(() => document.querySelector("#start-plan").innerText);
  assert.equal(await button(), "Start with the explainer");

  await browser.click(".plan", "My own choice");
  await browser.click(".part-box", "Explainer");
  assert.equal(await button(), "Start with the toy example");
  await browser.click(".plan", "Quiz first");
  assert.equal(await browser.run(() => document.querySelector(".own-parts").checkVisibility()), false);
  await browser.click("#start-plan", "Start with the quiz");
  await browser.sees("Question 1 of 8");
  assert.deepEqual(events().at(-2).parts ?? events().at(-1).parts, ["quiz", "practice"]);

  await browser.click(".tab", "Overview");
  await browser.sees(
    "Your plan: quiz first. Quiz: about 18 minutes. R practice: about 25 minutes.",
    "#way-on",
  );
  const optional = await browser.run(() =>
    [...document.querySelectorAll(".tab.optional > span:nth-child(2)")].map((name) => name.innerText),
  );
  assert.deepEqual(optional, ["Explainer", "Toy example", "Real-world example"]);
  await browser.click("#change-plan");
  await browser.click(".plan", "The full primer");
  await browser.click("#start-plan", "Start with the explainer");
});

test("a section can be skipped", async () => {
  await browser.sees("Skip this section if you can say what one very large value does", ".skip-note");
  await browser.click(".skip-button", "Go to “When to use it”");
  await browser.until("the next section", () => document.activeElement?.id === "sec-use");
});

test("a passage can be marked as wrong or unclear", async () => {
  await browser.run(() => {
    const paragraph = [...document.querySelectorAll(".prose .supported")].find((passage) =>
      passage.textContent.startsWith("One extreme value"),
    );
    paragraph.scrollIntoView({ block: "center" });
    getSelection().selectAllChildren(paragraph);
  });
  await browser.until(
    "the buttons beside the passage",
    () => !document.querySelector("#selection-tools").hidden,
  );
  // They follow the passage when the page is scrolled, and leave with it.
  await browser.run(() => document.querySelector("#desk").scrollBy(0, 80));
  await browser.until("the buttons at the new place of the passage", () => {
    const tools = document.querySelector("#selection-tools");
    const passage = getSelection().getRangeAt(0).getBoundingClientRect();
    return !tools.hidden && Math.abs(tools.getBoundingClientRect().top - passage.bottom) < 20;
  });
  await picture("04b-selection");
  await browser.run(() => document.querySelector("#desk").scrollTo(0, 0));
  await browser.until(
    "no buttons without the passage",
    () => document.querySelector("#selection-tools").hidden,
  );
  await browser.run(() => {
    getSelection().anchorNode.parentElement.scrollIntoView({ block: "center" });
  });
  await browser.until(
    "the buttons with the passage",
    () => !document.querySelector("#selection-tools").hidden,
  );
  await browser.click("#mark-selection");
  await browser.sees("Explainer, section “Extreme values”", "#remark");
  await browser.sees("One extreme value can move the mean far away", "#remark .passage");
  await browser.click("#remark [role='radio']", "Wrong");
  await browser.type("#remark-comment", "What does far away mean?");
  await picture("04c-remark");
  await browser.click("#remark button", "Save the remark");
  await browser.sees("The remark is saved.", ".notice");

  await browser.click("#mark-page");
  await browser.click("#remark button", "Save the remark");
  await browser.sees("Select a passage or write what is wrong or unclear.", "#remark .problem");
  await browser.type("#remark-comment", "An example from public health is missing.");
  await browser.click("#remark button", "Save the remark");
  await browser.until("the closed form", () => !document.querySelector("#remark").open);

  await browser.click(".tab", "Remarks");
  await browser.sees("Copy all 2 for Claude", "#waiting-remarks");
  await browser.sees("What does far away mean?", ".remark");
  await picture("04d-remarks");
  const copied = await browser.runAsync(async () => {
    const texts = [];
    navigator.clipboard.writeText = async (text) => void texts.push(text);
    document.querySelector("#copy-remarks").click();
    await new Promise((resolve) => setTimeout(resolve, 600));
    return texts[0];
  });
  assert.match(copied, /^Here are my remarks on Primer packages/);
  assert.match(copied, /## Arithmetic mean \(arithmetic-mean, version 1\.0\.0\)/);
  assert.match(copied, /1\. Wrong\. Explainer, section “Extreme values” \(explainer#extreme\)/);
  assert.match(copied, /Passage: "One extreme value can move the mean/);
  await browser.sees("Copied", "#copied-remarks h2");
  await browser.click(".remark button", "Delete");
  await browser.until("one remark less", () => document.querySelectorAll(".remark").length === 1);
  await browser.click(".remark a", "Arithmetic mean");
});

test("the explainer links every supported passage to its evidence", async () => {
  await browser.sees("Extreme values", ".prose h2");
  const counts = await browser.run(() => ({
    passages: document.querySelectorAll(".prose .supported").length,
    notes: document.querySelectorAll(".prose .note").length,
    formulas: document.querySelectorAll(".prose .katex").length,
    errors: document.querySelectorAll(".katex-error").length,
    images: [...document.querySelectorAll(".prose img")].map((image) => image.naturalWidth > 0),
  }));
  assert.equal(counts.passages, 7);
  assert.equal(counts.notes, 7);
  assert.ok(counts.formulas >= 3);
  assert.equal(counts.errors, 0);
  await browser.until("the figure", () => document.querySelector(".prose img").naturalWidth > 0);

  const overlaps = await browser.run(() => {
    const boxes = [...document.querySelectorAll(".note")]
      .filter((note) => note.checkVisibility() && getComputedStyle(note).position === "absolute")
      .map((note) => note.getBoundingClientRect());
    return boxes.filter((box, index) => index > 0 && box.top < boxes[index - 1].bottom).length;
  });
  assert.equal(overlaps, 0, "notes in the margin overlap");

  await browser.click(".note");
  await browser.sees("The arithmetic mean is the sum of all values", "#evidence");
  await browser.sees("doi:10.1000/test.1", "#evidence");
  await browser.sees("The passage was checked in the full text. Checked on 24 December 2026.", "#evidence");
  await picture("05-evidence-card");
  await browser.press("Escape");
  await browser.click(".reading-tools input");
  await picture("06-explainer-evidence");
  await browser.click(".reading-tools input");
});

test("the tutor receives what is on screen and has no other tools than the web", async () => {
  await browser.click("#tutor-switch");
  await browser.sees("Ask about anything on this page.", "#tutor");
  await browser.type("#question-for-tutor", "What is a mean?");
  await browser.press("Enter");
  await browser.sees("What happens to the mean if the largest value doubles?", ".message.tutor");
  const reply = await browser.run(() => {
    const element = document.querySelector(".message.tutor .reply");
    return {
      cites: element.querySelectorAll(".cite").length,
      scripts: element.querySelectorAll("script").length,
    };
  });
  assert.deepEqual(reply, { cites: 1, scripts: 0 });
  await picture("07-tutor");

  const [call] = calls();
  assert.equal(call.apiKey, null, "the API key must not reach the process");
  assert.equal(call.args[call.args.indexOf("--tools") + 1], "WebSearch,WebFetch");
  assert.equal(call.args[call.args.indexOf("--disallowedTools") + 1], "mcp__*");
  assert.match(call.message, /Part on screen: explainer\nSection: Why one number for many/);
  assert.match(call.instructions, /You are the tutor for one Primer package/);
  assert.match(call.instructions, /belongs to the section "Averages": Which number can stand for many\?/);
  assert.doesNotMatch(call.instructions, /Each value enters the sum with its full size/, "answer key");
  assert.equal(resolve(call.folder), resolve(join(data, "tutor")));
});

test("the conversation continues and web use is marked", async () => {
  await ask("Who invented it? [web]");
  await browser.sees("This reply used the web", ".message.tutor");
  await browser.sees("example.org/mean", ".web");
  const [first, second] = calls();
  const id = first.args[first.args.indexOf("--session-id") + 1];
  assert.equal(second.args[second.args.indexOf("--resume") + 1], id);
});

test("a lost session continues with the stored messages", async () => {
  await ask("Go on [lost]");
  await browser.until("three replies", () => document.querySelectorAll(".message.tutor .reply").length === 3);
  const last = calls().at(-1);
  assert.ok(last.args.includes("--session-id"));
  assert.match(last.message, /<earlier_conversation>\nLearner: What is a mean\?/);
});

test("problems are explained and the question is kept", async () => {
  await ask("More [tools]");
  await browser.sees("tools that the tutor must not have (Read, Write)", "#tutor .problem");
  assert.equal(await browser.value("#question-for-tutor"), "More [tools]");
  await ask("More [limit]");
  await browser.sees("You've hit your session limit", "#tutor .problem");
  assert.equal(await browser.run(() => document.querySelectorAll(".message.tutor .reply").length), 3);
});

test("a reply can be stopped", async () => {
  await ask("Slowly please [slow]");
  await browser.sees("The mean", ".message.tutor:last-of-type");
  await browser.until(
    "some words",
    () => [...document.querySelectorAll(".message.tutor")].at(-1).innerText.length > 20,
  );
  await browser.click("#send", "Stop");
  await browser.until("the end of the reply", () => document.querySelector("#send").innerText === "Ask");
  const text = await browser.run(() => [...document.querySelectorAll(".message.tutor")].at(-1).innerText);
  assert.ok(text.startsWith("The mean") && !text.includes("doubles"), text);
  await closeTutor();
});

test("the toy example runs in its own closed area and reports its state", async () => {
  await browser.click("button", "Done, go to the toy example");
  await browser.until("the height of the figure", () => {
    const frame = document.querySelector("iframe.toy-frame");
    return frame !== null && frame.style.height !== "";
  });
  const closed = await browser.run(() => {
    const frame = document.querySelector("iframe.toy-frame");
    try {
      return frame.contentDocument === null;
    } catch {
      return true;
    }
  });
  assert.ok(closed, "the window must not share its origin with the toy example");
  await browser.sees("The same example in R");
  await picture("08-toy");
  await browser.click("#tutor-switch");
  await ask("What do I see?");
  await browser.until("a reply", () => document.querySelector("#send").innerText === "Ask");
  assert.match(
    calls().at(-1).message,
    /State of the toy example: \{"state":\{"largest":3\},"values":\{"mean":2,"median":2\}\}/,
  );
  await closeTutor();
  await browser.click("button", "Done, go to the real-world example");
  await browser.sees("Reading the result", ".prose h2");
  await browser.click("button", "Done, go to the quiz");
});

test("choice and number questions are marked, also with the keyboard", async () => {
  await browser.sees("Question 1 of 8");
  await picture("09-quiz");
  // The options are in random order, so the test looks for the letter of the right one.
  const letter = await browser.run(() =>
    [...document.querySelectorAll(".option")]
      .find((option) => option.dataset.option === "b")
      .querySelector(".key")
      .innerText.toLowerCase(),
  );
  await browser.press(letter, "4", "Enter");
  await browser.sees("Correct", ".verdict");
  await browser.sees("You were certain.", ".result");
  await picture("10-quiz-right");
  await browser.press("Enter");

  await browser.sees("Question 2 of 8");
  await browser.click("#hint");
  await browser.sees("Look at the definition again.", ".hint");
  await browser.type("#number", "33");
  await browser.click("[data-confidence='certain']");
  await browser.click("#check");
  await browser.sees("Not correct", ".verdict");
  await browser.sees("This is the sum.", ".result");
  await browser.sees("You entered 33. The result is 11.0.", ".result");
  await picture("11-quiz-wrong");
  await browser.click("#next");
});

test("the tutor marks a text answer with the rubric", async () => {
  await browser.sees("Question 3 of 8");
  await browser.type("#text", "Each value counts with its full size.");
  await browser.click("[data-confidence='fairly_sure']");
  await browser.click("#check");
  await browser.sees("You name the full size of each value.", ".rubric");
  await browser.sees("Say that the number of values stays the same.", ".result");
  await browser.sees("0.83 of 1 point", ".result");
  await picture("12-quiz-text");
  const call = calls().at(-1);
  assert.equal(call.args[call.args.indexOf("--tools") + 1], "");
  assert.ok(call.args.includes("--no-session-persistence"));
  await browser.click("#next");

  await browser.click(".option[data-option='a']");
  await browser.click("[data-confidence='unsure']");
  await browser.click("#check");
  await browser.click("#next");
  await browser.type("#number", "9,0 points");
  await browser.click("[data-confidence='certain']");
  await browser.click("#check");
  await browser.sees("Correct", ".verdict");
  await browser.click("#next");
});

test("without the tutor, the learner marks the text", async () => {
  await browser.sees("Question 6 of 8");
  await browser.type("#text", "With skewed data [limit]");
  await browser.click("[data-confidence='unsure']");
  await browser.click("#check");
  await browser.sees("Your answer is saved.", ".problem");
  await browser.click("#mark-myself");
  await browser.sees("Example of a complete answer");
  await browser.click(".rubric li:nth-child(1) input[value='met']");
  await browser.click(".rubric li:nth-child(2) input[value='missing']");
  await picture("13-own-marking");
  await browser.click("#save-marking");
  await browser.sees("Marked by yourself.", ".result");
  await browser.sees("Partly correct", ".verdict");
});

test("an interrupted quiz continues after a restart", async () => {
  await stop();
  await start();
  await browser.sees("3 of 5 parts done.", ".package");
  await browser.sees("Started", ".primer-card");
  await browser.click(".package button", "Continue");
  await browser.click(".tab", "Quiz");
  await browser.sees("Question 7 of 8");
  await browser.click(".option[data-option='b']");
  await browser.click("[data-confidence='guessing']");
  await browser.click("#check");
  await browser.click("#next");
  await browser.click(".option[data-option='b']");
  await browser.click("[data-confidence='certain']");
  await browser.click("#check");
  await browser.click("#next", "Show the summary");
});

test("the summary shows goals, confidence and points to revisit", async () => {
  // 1 + 0 + 0.8333 + 1 + 1 + 0.5 + 0 + 1
  await browser.sees("You reached 5.33 of 8 points.");
  await browser.sees("The quiz is passed with 75 per cent of the points.", ".completion");
  const table = await browser.run(() =>
    [...document.querySelectorAll(".confidence-table td strong")].map((cell) => cell.innerText),
  );
  assert.deepEqual(table, ["4", "1", "1", "2"]);
  const first = await browser.run(() => document.querySelector(".revisit li").innerText);
  assert.match(first, /Calculate the mean of 1, 2 and 30\.\s+Wrong, although you were sure\./);
  await picture("14-summary");
  const finished = events().filter((event) => event.event === "session_finished");
  assert.equal(finished.length, 1);
  assert.equal(events().filter((event) => event.event === "answered").length, 8);
  await browser.click("#second-session button", "Go to the R practice");
});

test("a step runs in the R of this computer, after the steps before it", async () => {
  await browser.sees("is ready, with data.table", "#r-state");
  await browser.sees("The text goes on when the step has run.", ".held-back");
  const question = () => document.querySelector(".workbench .check")?.checkVisibility();
  assert.equal(await browser.run(question), false, "the question about the plot comes after the plot");
  await browser.click(cell("plot-visits", "[data-action='run']"), "Run");
  await browser.sees("person", cell("load-data", ".output"));
  await browser.sees("[1] 5", cell("mean-by-hand", ".output"));
  await browser.until("the plot", () => {
    const image = document.querySelector('[data-step="plot-visits"] .output img');
    return image?.naturalWidth > 0 && image.alt.startsWith("Bars for ten people");
  });
  await browser.until("the question about the plot", question);
  assert.equal(await browser.run(() => document.querySelector(".held-back")), null);
  await picture("15-practice");
});

test("an error is shown at its step, and changes can be undone", async () => {
  await browser.type(cell("mean-by-hand", "textarea"), 'warning("odd"); stop("broken")');
  await browser.click(cell("plot-visits", "[data-action='run']"), "Run");
  await browser.sees("An earlier step has an error", cell("plot-visits", ".problem"));
  await browser.sees("Warning: odd", cell("mean-by-hand", ".output .warning"));
  await browser.sees("Error: broken", cell("mean-by-hand", ".output .error"));
  await picture("16-practice-error");
  await browser.click(cell("mean-by-hand", "[data-action='reset']"));
  await browser.click(cell("mean-by-hand", "[data-action='run']"), "Run");
  await browser.sees("[1] 5", cell("mean-by-hand", ".output"));
});

test("a task gives hints, explains typical errors and shows its solution after an attempt", async () => {
  await browser.click(cell("group-means", "[data-action='run']"), "Run and check");
  await browser.sees("Replace the blanks (____)", cell("group-means", ".problem"));
  await browser.click(cell("group-means", "[data-action='hint']"), "Show a hint");
  await browser.sees("calculates the mean of a column", cell("group-means", ".hint"));
  await browser.sees("The solution opens after your first check.", cell("group-means", ".actions"));

  await browser.type(
    cell("group-means", "textarea"),
    'by_group <- data.table(group = c("A", "B"), mean = mean(people$visits))',
  );
  await browser.click(cell("group-means", "[data-action='run']"), "Run and check");
  await browser.sees("Not yet", cell("group-means", ".verdict"));
  await browser.sees("This is the mean of all people.", cell("group-means", ".checked"));
  await picture("17-practice-task");

  await browser.click(cell("group-means", "[data-action='solution']"));
  await browser.click(cell("group-means", ".solution button"), "Put it into the cell");
  await browser.click(cell("group-means", "[data-action='run']"), "Run and check");
  await browser.sees("Mean of group B is 8.000.", cell("group-means", ".checked"));
  await browser.sees("because of one person with 30 visits", cell("group-means", ".explanation"));
  await browser.sees("Solved", cell("group-means", ".cell-title"));

  await browser.type(
    cell("without-extreme", "textarea"),
    "mean_without <- people[visits <= 20, mean(visits)]",
  );
  await browser.press("Escape");
  await browser.click(cell("without-extreme", "[data-action='run']"), "Run and check");
  await browser.sees("Solved", cell("without-extreme", ".verdict"));
  await picture("18-practice-solved");
  const solved = events().filter((event) => event.event === "task_solved");
  assert.deepEqual(
    solved.map(({ task, checks, hints, solution }) => ({
      task,
      checks,
      hints,
      solution,
    })),
    [
      { task: "group-means", checks: 2, hints: 1, solution: true },
      { task: "without-extreme", checks: 1, hints: 0, solution: false },
    ],
  );
});

test("the tutor receives code and output of a step on request, but never the learner's data", async () => {
  await browser.click(cell("group-means", "[data-action='ask']"));
  await browser.sees("R task 1: Compare the groups (code and output are attached)", ".chosen");
  await ask("What does this mean?");
  await browser.until("a reply", () => document.querySelector("#send").innerText === "Ask");
  await browser.sees("R task 1: Compare the groups", ".message .about");
  const { message } = calls().at(-1);
  assert.match(message, /Part on screen: R practice/);
  assert.match(message, /keyby = group/);
  // Newer versions of data.table add a row with the types of the columns
  assert.match(message, / +group +mean\n(?: +<char> +<num>\n)?1: +A +2/, "the output keeps its columns");
  await closeTutor();

  await browser.type(cell("own-data", "textarea"), "own <- data.table(secret = 4711); own");
  await browser.click(cell("own-data", "[data-action='run']"), "Run");
  await browser.sees("4711", cell("own-data", ".output"));
  assert.equal(
    await browser.run(() => document.querySelector('[data-step="own-data"] [data-action="ask"]')),
    null,
  );
  const refused = await browser.runAsync(async (id) => {
    const situation = {
      part: "practice",
      step: { label: "own-data", code: "own", output: "4711" },
    };
    const { invoke, Channel } = window.__TAURI__.core;
    try {
      await invoke("ask_tutor", {
        id,
        situation,
        text: "Hello",
        updates: new Channel(),
      });
      return "accepted";
    } catch (problem) {
      return problem.message;
    }
  }, "arithmetic-mean");
  assert.match(refused, /stays on this computer/);
  assert.ok(!calls().some((call) => call.message.includes("4711")));
});

test("a long calculation can be stopped, and the code is kept", async () => {
  await browser.type(cell("own-data", "textarea"), "Sys.sleep(120)");
  await browser.click(cell("own-data", "[data-action='run']"), "Run");
  await browser.click(cell("own-data", "[data-action='run']"), "Stop");
  await browser.sees("Stopped. R starts again with the next run", '[data-step="own-data"]');
  await browser.click(cell("mean-by-hand", "[data-action='run']"), "Run");
  await browser.sees("[1] 5", cell("mean-by-hand", ".output"));

  await browser.click("button", "Done, go to the overview");
  await browser.sees("Refresh this concept");
  await browser.click(".tab", "R practice");
  await browser.until(
    "the saved code",
    () => document.querySelector('[data-step="own-data"] textarea')?.value === "Sys.sleep(120)",
  );
  await browser.sees("Solved", cell("group-means", ".cell-title"));
});

test("the refresher starts with recall and repeats weak points", async () => {
  await browser.click(".tab", "Refresher");
  await browser.type("#recall", "The sum divided by the number.");
  await picture("19-recall");
  await browser.click("button", "Compare");
  await browser.sees("Compare with the learning goals");
  await browser.click("button", "Go to the questions");
  await browser.sees("Question 1 of 5");
  assert.ok(
    events().some((event) => event.event === "recalled" && event.text === "The sum divided by the number."),
  );
  const session = JSON.parse(readFileSync(join(data, "sessions/arithmetic-mean.refresher.json"), "utf8"));
  const questions = session.items.map((item) => item.question);
  assert.ok(questions.includes("Q2"), `the confident error is repeated: ${questions}`);
});

test("the evidence page names sources, open points and statements", async () => {
  await browser.click(".tab", "Evidence");
  await browser.sees("Version 1.0.0, released on 24 December 2026.");
  await browser.sees("This package contains test data.");
  await browser.sees("further reading, not checked", ".sources");
  await browser.sees("Terms of use: CC0 1.0", ".sources");
  assert.equal(await browser.run(() => document.querySelectorAll(".statements li").length), 7);
  await picture("20-evidence");
});

test("the practice alone opens no entry, and nothing of it reaches the window", async () => {
  await browser.click(".tab", "Cheat sheets");
  await browser.sees("Still closed: Arithmetic mean", ".package");
  await browser.click(".package a", "Averages");
  await browser.sees("Nothing is open yet");
  await browser.sees("Quiz with at least 75 per cent of the points, best result 66 per cent", ".conditions");
  await browser.sees("R practice, done", ".conditions");
  const sheet = await browser.runAsync(
    (section) => window.__TAURI__.core.invoke("cheat_sheet", { section }),
    "averages",
  );
  assert.deepEqual(sheet.entries, []);
  await picture("22-sheet-closed");
});

test("a passed quiz completes the primer and opens its entry", async () => {
  await browser.click(".conditions a", "Quiz with at least 75 per cent");
  await browser.click("button", "Take the quiz again");
  const answers = [
    () => browser.click(".option[data-option='b']"),
    () => browser.type("#number", "11"),
    () => browser.type("#text", "Each value counts with its full size."),
    () => browser.click(".option[data-option='a']"),
    () => browser.type("#number", "9"),
    () => browser.type("#text", "With skewed data."),
    () => browser.click(".option[data-option='a']"),
    () => browser.click(".option[data-option='b']"),
  ];
  for (const [index, answer] of answers.entries()) {
    await browser.sees(`Question ${index + 1} of 8`);
    await answer();
    await browser.click("[data-confidence='certain']");
    await browser.click("#check");
    await browser.click("#next");
  }
  await browser.sees("This primer is completed", ".completion");
  await browser.click(".completion a", "Averages");
  await browser.sees("How large would each value be", ".sheet-entry .leading");
  const page = await browser.run(() => ({
    fields: [...document.querySelectorAll(".fields dt")].map((name) => name.innerText),
    formulas: document.querySelectorAll(".fields .katex").length > 0,
    errors: document.querySelectorAll(".katex-error").length,
    code: document.querySelector(".fields pre").innerText,
    references: document.querySelectorAll(".cited li").length,
  }));
  assert.equal(page.fields.length, 10);
  assert.deepEqual([page.formulas, page.errors, page.references], [true, 0, 2]);
  assert.match(page.code, /^# dt: one row per person.*\nmean_value <- dt/);
  // The table that compares the methods needs a second one
  assert.equal(await browser.run(() => document.querySelectorAll(".comparison").length), 0);
  await picture("23-sheet");
  await browser.click(".entry-head button", "Evidence");
  await browser.sees("The arithmetic mean is the sum of all values", "#evidence");
  await browser.press("Escape");
});

test("the entry belongs to the record of progress, and the tutor never sees it", async () => {
  await browser.click(".entry-head a", "Open the primer");
  await browser.sees("This primer is completed", "#cheat-sheet");
  await browser.click(".tab", "R practice");
  // On a slow computer, the learner can be on the next page before the program has stored the part
  await browser.sees("Mark as open again", ".end-of-part button");
  await browser.run(() => {
    const { fetch } = window;
    window.fetch = async (address, options) => {
      if (!String(address).endsWith("mark_part")) return fetch(address, options);
      window.fetch = fetch;
      await new Promise((resolve) => setTimeout(resolve, 400));
      return fetch(address, options);
    };
    [...document.querySelectorAll(".end-of-part button")]
      .find((button) => button.textContent === "Mark as open again")
      .click();
    location.hash = "#/sheets";
  });
  await browser.sees("Still closed: Arithmetic mean", ".package");
  assert.equal(await browser.run(() => document.querySelectorAll(".notice").length), 0);
  await browser.run(() => history.back());
  await browser.click("button", "Done, go to the overview");
  await browser.sees("Its entry on the cheat sheet “Averages” is open.", ".notice");
  await browser.click("#tutor-switch");
  await ask("What is on the cheat sheet?");
  await browser.until("a reply", () => document.querySelector("#send").innerText === "Ask");
  assert.doesNotMatch(calls().at(-1).instructions, /median_value <- dt/);
  await closeTutor();
  await browser.click(".tab", "Skill tree");
  await browser.sees("1 of 1 completed, 1 planned", "#area-describing-data summary");
  await browser.until(
    "the line of a completed primer",
    () => document.querySelector(".lines .done") !== null,
  );
});

test("a package without an important source stays closed and names the text", async () => {
  publish((folder) => {
    rename(folder, "geometric-mean", "Geometric mean");
    changeJson(folder, "sources.json", ({ sources }) => {
      sources[3].key = true;
    });
  }, "geometric-mean");
  await update();
  await browser.sees("In preparation");
  await browser.sees("One important text is missing.", ".in-preparation");
  await browser.sees("An application for tests.", ".in-preparation .missing");
  await browser.sees("Copy request", ".in-preparation button");
  // It has no place in the tree yet
  await browser.sees("Further primers", ".area h2");
  await picture("24-in-preparation");
  await browser.run(() => {
    location.hash = "#/package/geometric-mean/quiz";
  });
  await browser.sees("One important text is missing.", "#in-preparation");
});

test("a package opens only after its review, and only in the released version", async () => {
  publish((folder) => {
    rename(folder, "geometric-mean", "Geometric mean");
    rmSync(join(folder, "reviews.json"));
    rmSync(join(folder, "seal.json"));
  }, "geometric-mean");
  await update();
  await browser.sees("The review is not finished yet.", ".in-preparation");

  publish((folder) => rename(folder, "geometric-mean", "Geometric mean"), "geometric-mean");
  await update();
  await browser.sees("Its files differ from the released version.", ".in-preparation");
});

test("settings are applied and kept", async () => {
  await browser.click(".tab", "Settings");
  await browser.sees("The tutor is ready", "#connection");
  await browser.sees("Claude Code 2.1.358, signed in as learner@example.org", "#connection");
  await browser.sees("was found", "#r-installation");
  await picture("25-settings");
  await browser.click(".licences summary");
  await browser.sees("SIL Open Font License", ".licences pre");
  await browser.sees("tauri 2.", ".licences pre");
  await browser.click(".licences summary");
  await browser.type("#r_path", "/nowhere");
  await browser.press("Tab");
  await browser.sees("There is no R installation at /nowhere.", "#r-installation");
  await browser.sees("Install R for Windows", "#r-installation");
  await browser.type("#r_path", " ");
  await browser.press("Tab");
  await browser.sees("was found", "#r-installation");
  await browser.click(".choices label", "Chalkboard");
  await browser.until("the dark theme", () => document.documentElement.dataset.theme === "dark");
  await browser.until("the stored setting", () => true);
  await browser.click(".tab", "Skill tree");
  await browser.click(".primer-card.completed", "Arithmetic mean");
  await browser.click(".tab", "Explainer");
  await browser.click(".reading-tools input");
  await picture("26-chalkboard");
  await browser.click(".tab", "R practice");
  await browser.click(cell("group-means", "[data-action='run']"), "Run and check");
  await browser.sees("Solved", cell("group-means", ".verdict"));
  await picture("27-practice-chalkboard");
  assert.equal(JSON.parse(readFileSync(join(data, "settings.json"), "utf8")).theme, "dark");
});
