/**
 * What happens when learners do not follow the straight path: they look something up in the middle of
 * a task, stop, close the window, or work with damaged and foreign files. `program.js` explains the
 * environment.
 */

import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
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
  release,
  rename,
  setUp,
  sleep,
  start,
  stop,
  tearDown,
  update,
  withdraw,
  writeExample,
} from "./program.js";

const ID = "arithmetic-mean";

before(() =>
  setUp(() => {
    // An earlier start was interrupted: Git has created the copy and has not fetched anything
    execFileSync("git", ["init", "--quiet", join(data, "library")]);
    mkdirSync(join(data, ".library-new/half"), { recursive: true });
  }),
);
after(tearDown);

/** Opens a page of the package. */
async function open(...parts) {
  await browser.run(
    (hash) => {
      location.hash = hash;
    },
    `#/package/${[ID, ...parts].join("/")}`,
  );
}

/** Whether an element or something inside it has the keyboard. */
const hasFocus = (selector) =>
  browser.until(
    `the focus in ${selector}`,
    (selector) => document.querySelector(selector)?.contains(document.activeElement),
    selector,
  );

test("an interrupted first fetch starts again", async () => {
  await browser.sees("Arithmetic mean", ".package");
  assert.ok(existsSync(join(data, "library/packages", ID, "quiz.json")));
  assert.ok(!existsSync(join(data, ".library-new")));
});

test("the evidence card takes the keyboard and gives it back", async () => {
  await open("explainer");
  await browser.sees("The idea", ".prose h2");
  await browser.run(() => document.querySelector(".note").focus());
  await browser.press("Enter");
  await hasFocus("#evidence");
  await browser.press("Escape");
  await hasFocus(".note");
  // Whoever has opened a part has begun, and no lock can close the primer from now on
  assert.deepEqual(
    events().map((event) => [event.event, event.part]),
    [["part_opened", "explainer"]],
  );
});

test("the quiz works with the keyboard alone, and keys never act on another page", async () => {
  await open("quiz");
  await browser.sees("Question 1 of 8");
  await browser.run(() => document.querySelector(".option").focus());
  await browser.press("ArrowDown", "ArrowDown", "ArrowUp");
  const chosen = await browser.run(() => {
    const options = [...document.querySelectorAll(".option")];
    return options.map((option) => [option.ariaChecked, option === document.activeElement, option.tabIndex]);
  });
  assert.deepEqual(chosen, [
    ["false", false, -1],
    ["true", true, 0],
    ["false", false, -1],
  ]);
  await browser.press("3");

  // Everything is ready to be sent, but the learner looks something up first
  await browser.click(".tab", "Explainer");
  await browser.sees("The idea", ".prose h2");
  await browser.press("Enter");
  await sleep(300);
  assert.ok(!events().some((event) => event.event === "answered"));

  await browser.click(".tab", "Quiz");
  const kept = () => document.querySelectorAll('.question [aria-checked="true"]').length === 2;
  await browser.until("the choice", kept);
  await browser.press("Enter");
  await browser.sees("point. You were fairly sure.", ".result");
  assert.equal(events().filter((event) => event.event === "answered").length, 1);
});

test("an unsent answer survives a look at another page and a restart", async () => {
  await browser.press("Enter");
  await browser.sees("Question 2 of 8");
  await browser.type("#number", "11");
  await browser.click("[data-confidence='unsure']");
  await browser.click(".tab", "Toy example");
  await browser.sees("The same example in R");
  await browser.click(".tab", "Quiz");
  assert.equal(await browser.value("#number"), "11");
  await sleep(1000);

  await stop();
  await start();
  await open("quiz");
  await browser.sees("Question 2 of 8");
  assert.equal(await browser.value("#number"), "11");
  await browser.click("#hint");
  await browser.sees("Look at the definition again.", ".hint");
  assert.equal(await browser.value("#number"), "11", "a hint leaves the input as it is");
  await browser.type("#number", "5,000");
  await browser.click("#check");
  await browser.sees("Your input can mean 5000 or 5.0.", ".problem");
  await browser.type("#number", "11");
  await browser.click("#check");
  await browser.sees("Correct", ".verdict");
});

test("the tutor marks an answer while the learner goes on", async () => {
  await browser.click("#next");
  await browser.type("#text", "Each value counts [slow].");
  await browser.click("[data-confidence='certain']");
  // Both clicks at once: the first request to stop arrives before the program has started the tutor
  await browser.run(() => {
    for (const id of ["#check", "#stop-marking"]) document.querySelector(id).click();
  });
  await browser.until("the way back", () => document.querySelector("#check:not(:disabled)") !== null);
  assert.equal(await browser.value("#text"), "Each value counts [slow].");

  await browser.click("#check");
  await browser.sees("The tutor is reading your answer", ".question");
  await browser.click(".steps button:nth-child(4)");
  await browser.click(".option[data-option='b']");
  await browser.click(".tab", "Explainer");
  await browser.sees("The tutor has marked your answer to question 3 of the quiz.", "#notice");
  await browser.click(".tab", "Quiz");
  await browser.sees("Question 4 of 8");
  await browser.until("the choice", () => document.querySelector('[data-option="b"]').ariaChecked === "true");
  await browser.click(".steps button:nth-child(3)");
  await browser.sees("Marked by the tutor.", ".result");
});

test("a marking with other tools than its form is refused", async () => {
  await browser.click(".steps button:nth-child(6)");
  await browser.type("#text", "With skewed data [tools]");
  await browser.click("[data-confidence='certain']");
  await browser.click("#check");
  await browser.sees("tools that the tutor must not have (Write)", ".problem");
  await browser.sees("Your answer is saved.", ".problem");
});

test("a reply goes on while the learner reads another package", async () => {
  publish((folder) => {
    rename(folder, "geometric-mean", "Geometric mean");
    release(folder);
  }, "geometric-mean");
  await update();
  await browser.sees("Geometric mean", ".primer-card");

  await open("explainer");
  await browser.click("#tutor-switch");
  await ask("Slowly please [slow]");
  await browser.sees("The mean", ".message.tutor");
  await browser.run(() => {
    location.hash = "#/package/geometric-mean/explainer";
  });
  await browser.sees("Ask about anything on this page.", "#tutor");
  assert.equal(await browser.run(() => document.querySelector("#send").innerText), "Ask");
  await open("explainer");
  await browser.sees("Slowly please", "#tutor");
  await browser.click("#send", "Stop");
  await browser.until("the end of the reply", () => document.querySelector("#send").innerText === "Ask");
  await browser.click("#clear-conversation");
  await browser.click(".confirm button", "Delete it");
  await browser.sees("Ask about anything on this page.", "#tutor");
  await closeTutor();
});

test("output appears while the code runs and stays when the learner comes back", async () => {
  await open("practice");
  await browser.sees("is ready, with data.table", "#r-state");
  const code = 'for (i in 1:60) { cat("line", i, "\\n"); Sys.sleep(0.25) }';
  await browser.type(cell("mean-by-hand", "textarea"), code);
  await browser.click(cell("mean-by-hand", "[data-action='run']"), "Run");
  await browser.sees("line 2", cell("mean-by-hand", ".output"));
  await browser.click(".tab", "Explainer");
  await browser.sees("The idea", ".prose h2");
  await sleep(1200);
  await browser.click(".tab", "R practice");
  await browser.sees("person", cell("load-data", ".output"));
  await browser.sees("line 6", cell("mean-by-hand", ".output"));
  await browser.click(cell("mean-by-hand", "[data-action='run']"), "Stop");
  await browser.sees("Stopped. R starts again with the next run", '[data-step="mean-by-hand"]');
  await browser.sees("line 2", cell("mean-by-hand", ".output"));
  await browser.click(cell("mean-by-hand", "[data-action='reset']"));
});

test("a wrong attempt does not spoil the right solution", async () => {
  await browser.type(
    cell("group-means", "textarea"),
    'people <- people[group == "A"]; people[, visits := 0]\nby_group <- people[, .(mean = mean(visits)), keyby = group]',
  );
  await browser.click(cell("group-means", "[data-action='run']"), "Run and check");
  await browser.sees("Not yet", cell("group-means", ".verdict"));
  await browser.sees('Compared: by_group[group == "A", mean]', cell("group-means", ".checked"));
  await browser.click(cell("group-means", "[data-action='solution']"));
  await browser.click(cell("group-means", ".solution button"), "Put it into the cell");
  await browser.click(cell("group-means", "[data-action='run']"), "Run and check");
  await browser.sees("Solved", cell("group-means", ".verdict"));
});

test("the learner's own data stay on this computer", async () => {
  await browser.type(cell("own-data", "textarea"), 'own <- data.table(name = "Erika Muster 47"); own');
  await browser.click(cell("own-data", "[data-action='run']"), "Run");
  await browser.sees("Erika Muster 47", cell("own-data", ".output"));

  /** Selects from the start of the text before the step to the end of an element. */
  const offered = (selector) =>
    browser.run((selector) => {
      const texts = [...document.querySelectorAll(".workbench > .prose")];
      const range = document.createRange();
      range.setStart(texts.at(-1).querySelector("p").firstChild, 0);
      const end = document.querySelector(selector);
      range.setEnd(end, selector.includes("output") ? end.childNodes.length : 0);
      const selection = getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      return new Promise((done) =>
        setTimeout(() => done(!document.querySelector("#selection-tools").hidden), 200),
      );
    }, selector);
  assert.equal(await offered('[data-step="own-data"]'), true, "the paragraph before the step");
  assert.equal(await offered('[data-step="own-data"] .output'), false, "the output of the step");

  const refused = await browser.runAsync(async (id) => {
    const { invoke, Channel } = window.__TAURI__.core;
    const passage = "Your own data\n1: Erika Muster 47";
    const situation = { part: "practice", selection: passage };
    const entry = {
      ...{ package: id, part: "practice", section: null, place: "R practice" },
      ...{ passage, kind: "wrong", comment: "" },
    };
    const messages = [];
    for (const [command, input] of [
      ["ask_tutor", { id, situation, text: "Hello", updates: new Channel() }],
      ["add_remark", { entry }],
    ]) {
      try {
        await invoke(command, input);
        messages.push(`${command} was accepted`);
      } catch (problem) {
        messages.push(problem.message);
      }
    }
    return messages.join("\n");
  }, ID);
  assert.match(refused, /stays on this device/);
  assert.ok(!calls().some((call) => call.message.includes("Erika")));

  // The step has a workspace of its own, so its objects do not reach other steps
  await browser.type(cell("without-extreme", "textarea"), "mean_without <- exists('own')\nmean_without");
  await browser.click(cell("without-extreme", "[data-action='run']"), "Run and check");
  await browser.sees("FALSE", cell("without-extreme", ".output"));
});

test("a damaged file is kept, and the learner hears about it", async () => {
  const file = join(data, "practice", `${ID}.json`);
  const before = readdirSync(join(data, "practice"));
  assert.ok(existsSync(file), before.join(", "));
  await sleep(800);
  await stop();
  const damaged = readFileSync(file, "utf8").replace("{", "{,");
  writeFileSync(file, damaged);
  await start();
  await open("practice");
  await browser.sees("Your code of the practice could not be read", ".notice");
  await picture("30-damaged-file");
  assert.equal(readFileSync(join(data, "practice", `${ID}.unreadable-1.json`), "utf8"), damaged);
  await browser.click(".notice button");
});

test("a new version in preparation leaves the released one open", async () => {
  publish((folder) => {
    changeJson(folder, "package.json", (manifest) => {
      manifest.version = "1.1.0";
    });
    changeJson(folder, "sources.json", ({ sources }) => {
      sources[3].key = true;
    });
  });
  await update();
  await browser.sees("Version 1.1.0 is in preparation. You can go on with version 1.0.0.", "#in-preparation");
  await browser.sees("An application for tests.", "#in-preparation .missing");
  await picture("31-new-version");
  await browser.click(".primer-card", "Arithmetic mean");
  await browser.click(".tab", "Evidence");
  await browser.sees("Version 1.0.0, released on");

  publish((folder) => {
    changeJson(folder, "package.json", (manifest) => {
      manifest.version = "1.1.0";
    });
    release(folder);
  });
  await update();
  assert.equal(await browser.run(() => document.querySelector("#in-preparation")), null);
  await browser.click(".primer-card", "Arithmetic mean");
  await browser.click(".tab", "Evidence");
  await browser.sees("Version 1.1.0, released on");
  await open("quiz");
  await browser.sees("Question 4 of 8", ".question");
});

test("a refresher can be repeated at once", async () => {
  const finish = async () => {
    await browser.runAsync(async (id) => {
      const { invoke } = window.__TAURI__.core;
      const { questions } = await invoke("open_session", { id, mode: "refresh", fresh: false });
      for (const { id: question, kind, options } of questions) {
        const call = { id, mode: "refresh", question, confidence: "certain" };
        if (kind === "text") {
          await invoke("reveal_rubric", { ...call, text: "Something" });
          const { questions: open } = await invoke("open_session", { id, mode: "refresh", fresh: false });
          const { rubric } = open.find((entry) => entry.id === question).self_marking;
          const criteria = rubric.map((criterion) => ({ id: criterion.id, verdict: "met" }));
          await invoke("mark_own_text", { id, mode: "refresh", question, criteria });
        } else {
          const value = kind === "choice" ? options[0].id : "1";
          await invoke("answer", { ...call, answer: { type: kind, value } });
        }
      }
      return "done";
    }, ID);
  };
  await finish();
  await open("refresher");
  await browser.sees("Refresher: summary");
  await open();
  await browser.sees("What you can do afterwards");
  await open("refresher", "new");
  await browser.sees("What do you remember about");
  assert.match(await browser.run(() => location.hash), /\/refresher$/);
  await browser.type("#recall", "The sum by the number");
  await browser.click(".tab", "Explainer");
  await browser.click(".tab", "Refresher");
  assert.equal(await browser.value("#recall"), "The sum by the number");
});

test("after a new quiz, the tutor no longer knows the answers of the last one", async () => {
  await open("explainer");
  await browser.click("#tutor-switch");
  // The quiz starts while the tutor is still writing the first reply
  await ask("What was the answer? [slow]");
  await browser.sees("The mean adds up", ".message.tutor");
  await browser.runAsync(async (id) => {
    await window.__TAURI__.core.invoke("open_session", { id, mode: "quiz", fresh: true });
  }, ID);
  await browser.sees("What happens to the mean", ".message.tutor");
  await ask("And now?");
  await browser.until("two replies", () => document.querySelectorAll(".message.tutor .reply").length === 2);
  const last = calls().at(-1);
  assert.ok(last.args.includes("--session-id"), "a new session");
  assert.ok(!last.message.includes("What was the answer?"));
  await closeTutor();
});

test("the code of a package from a ZIP file runs only after the learner has agreed", async () => {
  withdraw(ID);
  writeExample(join(data, "imported", ID), (folder) => {
    changeJson(folder, "package.json", (manifest) => {
      manifest.version = "2.0.0";
    });
    release(folder);
  });
  await update();
  await open();
  await browser.sees("Imported from a ZIP file.", "#desk .facts");
  await open("practice");
  await browser.sees("Allow it only if you know where the file comes from.", "#r-state");
  await browser.click(cell("load-data", "[data-action='run']"), "Run");
  await browser.sees("This package comes from a ZIP file.", cell("load-data", ".problem"));
  await picture("32-foreign-code");
  await browser.click("#r-state [data-action='trust']");
  await browser.sees("is ready, with data.table", "#r-state");
  await browser.click(cell("load-data", "[data-action='run']"), "Run");
  await browser.sees("person", cell("load-data", ".output"));
});

test("in a narrow window, the tutor stands beside the page", async () => {
  await browser.command("POST", "/window/rect", { width: 960, height: 700 });
  await browser.click("#tutor-switch");
  const places = await browser.run(() => {
    const box = (selector) => document.querySelector(selector).getBoundingClientRect();
    return { page: box("#desk"), tutor: box("#tutor"), contents: box("#contents").width };
  });
  assert.equal(places.contents, 0);
  assert.ok(places.page.right <= places.tutor.left + 1, "the tutor must not cover the page");
  assert.ok(places.page.width > 480, `${places.page.width}`);
  await picture("33-narrow");
  await closeTutor();
  assert.ok((await browser.run(() => document.querySelector("#contents").offsetWidth)) > 0);
});
