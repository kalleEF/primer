/**
 * Tests of the complete program: window, commands, Git and the connection to the tutor.
 *
 * The program runs for real. Only two things are replaced: Claude Code by `fake-claude.mjs`, and
 * the repository on GitHub by a local one.
 *
 *   PRIMER_APP=<program> node --test tests/window
 *
 * On Linux, tauri-driver starts the program. On Windows, the tests start it and connect the Edge
 * driver (PRIMER_NATIVE_DRIVER) to port 9222. The workflow opens this port with a policy, because
 * WebView2 ignores the usual environment variables in programs with administrator rights.
 *
 * With PRIMER_SHOTS=<folder>, the tests save pictures of the window.
 */

import assert from "node:assert/strict";
import { execFileSync, spawn } from "node:child_process";
import { once } from "node:events";
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { after, before, test } from "node:test";
import { fileURLToPath, pathToFileURL } from "node:url";
import { Browser } from "./webdriver.js";

const here = dirname(fileURLToPath(import.meta.url));
const windows = process.platform === "win32";
const application = resolve(process.env.PRIMER_APP ?? join(here, "../../target/debug/primer"));
const example = join(here, "../../../fixtures/valid/arithmetic-mean");
const work = mkdtempSync(join(tmpdir(), "primer-window-"));
const origin = join(work, "origin");
const data = join(work, "data");
const log = join(work, "claude.jsonl");
const shots = process.env.PRIMER_SHOTS;
const browser = new Browser("http://127.0.0.1:4444");
const debugPort = "http://127.0.0.1:9222/json/version";
let environment;
let driver;
let program;

const git = (...args) =>
  execFileSync("git", ["-C", origin, "-c", "user.name=Test", "-c", "user.email=test@example.org", ...args], {
    stdio: "pipe",
  });

/** Puts a version of the example into the replacement for GitHub. */
function publish(version) {
  const target = join(origin, "packages/arithmetic-mean");
  cpSync(example, target, { recursive: true });
  const file = join(target, "package.json");
  writeFileSync(file, readFileSync(file, "utf8").replace('"version": "1.0.0"', `"version": "${version}"`));
  git("add", "--all");
  git("commit", "--quiet", "--message", `Version ${version}`);
}

const calls = () =>
  existsSync(log)
    ? readFileSync(log, "utf8")
        .trim()
        .split("\n")
        .map((line) => JSON.parse(line))
    : [];

async function picture(name) {
  if (!shots) return;
  await browser.until("typeset fonts", () => document.fonts.status === "loaded");
  await new Promise((resolve) => setTimeout(resolve, 250));
  writeFileSync(join(shots, `${name}.png`), await browser.screenshot());
}

const events = () =>
  readFileSync(join(data, "progress.jsonl"), "utf8")
    .trim()
    .split("\n")
    .map((line) => JSON.parse(line));

/** Waits until an address answers, or until it no longer does. */
async function wait(address, answers = true) {
  for (let attempt = 0; attempt < 200; attempt += 1) {
    const reached = await fetch(address).then(
      () => true,
      () => false,
    );
    if (reached === answers) return;
    await new Promise((resolve) => setTimeout(resolve, 100));
  }
  throw new Error(`${address} ${answers ? "does not answer" : "still answers"}`);
}

async function start() {
  if (windows) {
    program = spawn(application, { env: environment, stdio: "inherit" });
    await wait(debugPort);
    await browser.open({
      browserName: "webview2",
      "ms:edgeOptions": { debuggerAddress: "127.0.0.1:9222" },
    });
  } else {
    await browser.open({ "tauri:options": { application } });
  }
  await browser.until("the interface", () => document.querySelector("#contents .brand") !== null);
}

async function stop() {
  await browser.close();
  if (program?.exitCode === null) {
    program.kill();
    await once(program, "exit");
    await wait(debugPort, false);
  }
}

before(async () => {
  if (shots) mkdirSync(shots, { recursive: true });
  mkdirSync(origin, { recursive: true });
  mkdirSync(data, { recursive: true });
  git("init", "--quiet", "--initial-branch=main");
  writeFileSync(join(origin, ".gitattributes"), "packages/** -text\n");
  writeFileSync(join(origin, "README.md"), "Not needed by the program\n");
  publish("1.0.0");

  // Git replaces the address of the test library by the local folder.
  const config = join(work, "gitconfig");
  writeFileSync(
    config,
    `[url "${pathToFileURL(origin).href}"]\n\tinsteadOf = https://github.com/test/library.git\n[uploadpack]\n\tallowFilter = true\n[safe]\n\tdirectory = *\n`,
  );
  writeFileSync(
    join(data, "settings.json"),
    JSON.stringify({
      repository: "https://github.com/test/library",
      claude_path: join(here, windows ? "fake-claude.cmd" : "fake-claude.mjs"),
      theme: "light",
    }),
  );
  environment = {
    ...process.env,
    PRIMER_DATA: data,
    FAKE_CLAUDE_LOG: log,
    GIT_CONFIG_GLOBAL: config,
    ANTHROPIC_API_KEY: "must-not-be-used",
  };
  const [command, ...args] = windows
    ? [process.env.PRIMER_NATIVE_DRIVER, "--port=4444"]
    : ["tauri-driver", "--port", "4444", "--native-port", "4445"];
  driver = spawn(command, args, { env: environment, stdio: "inherit" });
  await wait(`${browser.address}/status`);
  await start();
});

after(async () => {
  await stop().catch(() => {});
  driver?.kill();
  rmSync(work, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
});

test("the first start fetches the library", async () => {
  await browser.sees("Learn a concept, check yourself, come back later");
  await picture("01-welcome");
  await browser.click("button", "Fetch the packages");
  await browser.sees("Arithmetic mean", ".package");
  await browser.sees("about 60 minutes");
  assert.ok(existsSync(join(data, "library/packages/arithmetic-mean/quiz.json")));
  await browser.sees("Weighted mean", ".topic");
  await picture("02-library");
});

test("the overview shows goals and scope", async () => {
  await browser.click(".package button", "Start");
  await browser.sees("What you can do afterwards");
  await browser.sees("Explain why single extreme values shift the mean.", ".goals");
  await browser.sees("Needs its own package.");
  await picture("03-overview");
  await browser.click("button", "Start with the explainer");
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
  assert.equal(counts.passages, 6);
  assert.equal(counts.notes, 6);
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
  await browser.sees("https://doi.org/10.1000/test.1", "#evidence");
  await browser.sees("The passage was checked in the full text. Checked on 24 December 2026.", "#evidence");
  await picture("04-evidence-card");
  await browser.press("Escape");
  await browser.click(".reading-tools input");
  await picture("05-explainer-evidence");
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
  await picture("06-tutor");

  const [call] = calls();
  assert.equal(call.apiKey, null, "the API key must not reach the process");
  assert.equal(call.args[call.args.indexOf("--tools") + 1], "WebSearch,WebFetch");
  assert.equal(call.args[call.args.indexOf("--disallowedTools") + 1], "mcp__*");
  assert.match(call.message, /Part on screen: explainer\nSection: The idea/);
  assert.match(call.instructions, /You are the tutor for one Primer package/);
  assert.doesNotMatch(call.instructions, /Each value enters the sum with its full size/, "answer key");
  assert.equal(resolve(call.folder), resolve(join(data, "tutor")));
});

test("the conversation continues and web use is marked", async () => {
  await browser.type("#question-for-tutor", "Who invented it? [web]");
  await browser.click("#send");
  await browser.sees("This reply used the web", ".message.tutor");
  await browser.sees("example.org/mean", ".web");
  const [first, second] = calls();
  const id = first.args[first.args.indexOf("--session-id") + 1];
  assert.equal(second.args[second.args.indexOf("--resume") + 1], id);
});

test("a lost session continues with the stored messages", async () => {
  await browser.type("#question-for-tutor", "Go on [lost]");
  await browser.click("#send");
  await browser.until("three replies", () => document.querySelectorAll(".message.tutor .reply").length === 3);
  const last = calls().at(-1);
  assert.ok(last.args.includes("--session-id"));
  assert.match(last.message, /<earlier_conversation>\nLearner: What is a mean\?/);
});

test("problems are explained and the question is kept", async () => {
  await browser.type("#question-for-tutor", "More [tools]");
  await browser.click("#send");
  await browser.sees("tools that the tutor must not have (Read, Write)", "#tutor .problem");
  assert.equal(await browser.run(() => document.querySelector("#question-for-tutor").value), "More [tools]");
  await browser.type("#question-for-tutor", "More [limit]");
  await browser.click("#send");
  await browser.sees("You've hit your session limit", "#tutor .problem");
  assert.equal(await browser.run(() => document.querySelectorAll(".message.tutor .reply").length), 3);
});

test("a reply can be stopped", async () => {
  await browser.type("#question-for-tutor", "Slowly please [slow]");
  await browser.click("#send");
  await browser.sees("The mean", ".message.tutor:last-of-type");
  await browser.until(
    "some words",
    () => [...document.querySelectorAll(".message.tutor")].at(-1).innerText.length > 20,
  );
  await browser.click("#send", "Stop");
  await browser.until("the end of the reply", () => document.querySelector("#send").innerText === "Ask");
  const text = await browser.run(() => [...document.querySelectorAll(".message.tutor")].at(-1).innerText);
  assert.ok(text.startsWith("The mean") && !text.includes("doubles"), text);
  await browser.click("#tutor .icon-button[aria-label='Close the tutor']");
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
  await picture("07-toy");
  await browser.click("#tutor-switch");
  await browser.type("#question-for-tutor", "What do I see?");
  await browser.click("#send");
  await browser.until("a reply", () => document.querySelector("#send").innerText === "Ask");
  assert.match(
    calls().at(-1).message,
    /State of the toy example: \{"state":\{"largest":3\},"values":\{"mean":2,"median":2\}\}/,
  );
  await browser.click("#tutor .icon-button[aria-label='Close the tutor']");
  await browser.click("button", "Done, go to the real-world example");
  await browser.sees("Reading the result", ".prose h2");
  await browser.click("button", "Done, go to the quiz");
});

test("choice and number questions are marked, also with the keyboard", async () => {
  await browser.sees("Question 1 of 8");
  await picture("08-quiz");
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
  await picture("09-quiz-right");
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
  await picture("10-quiz-wrong");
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
  await picture("11-quiz-text");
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
  await picture("12-own-marking");
  await browser.click("#save-marking");
  await browser.sees("Marked by yourself.", ".result");
  await browser.sees("Partly correct", ".verdict");
});

test("an interrupted quiz continues after a restart", async () => {
  await stop();
  await start();
  await browser.sees("Explainer done", ".package");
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
  const table = await browser.run(() =>
    [...document.querySelectorAll(".confidence-table td strong")].map((cell) => cell.innerText),
  );
  assert.deepEqual(table, ["4", "1", "1", "2"]);
  const first = await browser.run(() => document.querySelector(".revisit li").innerText);
  assert.match(first, /Calculate the mean of 1, 2 and 30\.\s+Wrong, although you were sure\./);
  await picture("13-summary");
  const finished = events().filter((event) => event.event === "session_finished");
  assert.equal(finished.length, 1);
  assert.equal(events().filter((event) => event.event === "answered").length, 8);
});

test("the refresher starts with recall and repeats weak points", async () => {
  await browser.click(".tab", "Refresher");
  await browser.type("#recall", "The sum divided by the number.");
  await picture("14-recall");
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

test("the evidence page lists checks, sources and statements", async () => {
  await browser.click(".tab", "Evidence");
  await browser.sees("Unchanged since the final check");
  await browser.sees("This package contains test data.");
  await browser.sees("further reading, not checked", ".sources");
  assert.equal(await browser.run(() => document.querySelectorAll(".statements li").length), 7);
  await picture("15-evidence");
});

test("a new version arrives, and a changed file is reported", async () => {
  publish("1.1.0");
  await browser.click(".tab", "Library");
  await browser.click("button", "Look for new packages");
  await browser.sees("The library is up to date and has new content.");
  // The published package.json differs from the sealed one.
  await browser.sees("Files of this package were changed after the final check.", ".package");
  await browser.click(".package a", "Show details");
  await browser.sees("package.json was changed");
});

test("settings are applied and kept", async () => {
  await browser.click(".tab", "Settings");
  await browser.sees("The tutor is ready", "#connection");
  await browser.sees("Claude Code 2.1.358, signed in as learner@example.org", "#connection");
  await picture("16-settings");
  await browser.click(".choices label", "Chalkboard");
  await browser.until("the dark theme", () => document.documentElement.dataset.theme === "dark");
  await browser.until("the stored setting", () => true);
  await browser.click(".tab", "Library");
  await browser.click(".package button", "Continue");
  await browser.click(".tab", "Explainer");
  await browser.click(".reading-tools input");
  await picture("17-chalkboard");
  assert.equal(JSON.parse(readFileSync(join(data, "settings.json"), "utf8")).theme, "dark");
});
