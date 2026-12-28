/**
 * The program in a closed test environment.
 *
 * The program runs for real. Only two things are replaced: Claude Code by `fake-claude.mjs`, and
 * the repository on GitHub by a local one.
 *
 *   PRIMER_APP=<program> npm run window
 *
 * On Linux, tauri-driver starts the program. On Windows, the tests start it and connect the Edge
 * driver (PRIMER_NATIVE_DRIVER) to port 9222. The workflow opens this port with a policy, because
 * WebView2 ignores the usual environment variables in programs with administrator rights.
 *
 * With PRIMER_SHOTS=<folder>, the tests save pictures of the window.
 */

import { execFileSync, spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { once } from "node:events";
import {
  cpSync,
  existsSync,
  mkdirSync,
  mkdtempSync,
  readdirSync,
  readFileSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { Browser } from "./webdriver.js";

const here = dirname(fileURLToPath(import.meta.url));
const windows = process.platform === "win32";
const application = resolve(process.env.PRIMER_APP ?? join(here, "../../target/debug/primer"));
const example = join(here, "../../../fixtures/valid/arithmetic-mean");
const shots = process.env.PRIMER_SHOTS;
const debugPort = "http://127.0.0.1:9222/json/version";
const work = mkdtempSync(join(tmpdir(), "primer-window-"));
const origin = join(work, "origin");
const log = join(work, "claude.jsonl");
let environment;
let driver;
let program;

/** Folder with the learner's data. */
export const data = join(work, "data");

export const browser = new Browser("http://127.0.0.1:4444");

const git = (...args) =>
  execFileSync("git", ["-C", origin, "-c", "user.name=Test", "-c", "user.email=test@example.org", ...args], {
    stdio: "pipe",
  });

// Packages ----------------------------------------------------------------------------------------

/**
 * Writes the example into a folder, if wanted with another name and with changes.
 *
 * @param {string} target
 * @param {(folder: string) => void} [change]
 */
export function writeExample(target, change) {
  rmSync(target, { recursive: true, force: true });
  cpSync(example, target, { recursive: true });
  change?.(target);
}

/** Puts a package into the replacement for GitHub. */
export function publish(change, id = "arithmetic-mean") {
  writeExample(join(origin, "packages", id), change);
  commit();
}

/** The skill tree of the replacement for GitHub: an area with the example, and one that is only planned. */
const tree = {
  next: ["weighted-mean", "variance"],
  areas: [
    {
      id: "describing-data",
      title: "Describing data",
      description: "What a column of numbers has to say.",
      sections: [
        {
          id: "averages",
          title: "Averages",
          question: "Which number can stand for many?",
          primers: [
            {
              id: "arithmetic-mean",
              title: "Arithmetic mean",
              why: "Shares a total equally.",
              builds_on: [],
            },
            {
              id: "weighted-mean",
              title: "Weighted mean",
              why: "Lets some values count more.",
              builds_on: ["arithmetic-mean"],
            },
          ],
        },
      ],
    },
    {
      id: "differences",
      title: "Differences",
      description: "How far values lie apart.",
      sections: [
        {
          id: "spread",
          title: "Spread",
          question: "How far do values lie from their mean?",
          primers: [
            {
              id: "variance",
              title: "Variance",
              why: "Measures distances from the mean.",
              builds_on: ["arithmetic-mean"],
            },
          ],
        },
      ],
    },
  ],
};

/** Takes a package out of the replacement for GitHub. */
export function withdraw(id) {
  rmSync(join(origin, "packages", id), { recursive: true, force: true });
  commit();
}

function commit() {
  git("add", "--all");
  git("commit", "--quiet", "--allow-empty", "--message", "Test");
}

/** Changes a JSON file of a package. */
export function changeJson(folder, name, change) {
  const file = join(folder, name);
  const value = JSON.parse(readFileSync(file, "utf8"));
  change(value);
  writeFileSync(file, JSON.stringify(value));
}

/** Gives a package another name. */
export function rename(folder, id, title) {
  changeJson(folder, "package.json", (manifest) => Object.assign(manifest, { id, title }));
}

/** Renews review and seal, as if the changed package had been approved. */
export function release(folder) {
  const records = ["reviews.json", "seal.json", "verification.json"];
  const checksum = (content) => createHash("sha256").update(content).digest("hex");
  const names = readdirSync(folder, { recursive: true, withFileTypes: true })
    .filter((entry) => entry.isFile())
    .map((entry) =>
      join(entry.parentPath, entry.name)
        .slice(folder.length + 1)
        .replaceAll("\\", "/"),
    )
    .sort();
  const file = (name) => checksum(readFileSync(join(folder, name)));
  const content = names.filter((name) => !records.includes(name)).map((name) => `${file(name)}  ${name}\n`);
  changeJson(folder, "reviews.json", ({ reviewers }) => {
    for (const reviewer of reviewers) reviewer.content = checksum(content.join(""));
  });
  changeJson(folder, "seal.json", (seal) => {
    seal.files = Object.fromEntries(
      names.filter((name) => name !== "seal.json").map((name) => [name, file(name)]),
    );
  });
}

// Records -----------------------------------------------------------------------------------------

const lines = (file) =>
  existsSync(file)
    ? readFileSync(file, "utf8")
        .trim()
        .split("\n")
        .map((line) => JSON.parse(line))
    : [];

/** All calls of the stand-in for Claude Code. */
export const calls = () => lines(log);

/** The learner's record. */
export const events = () => lines(join(data, "progress.jsonl"));

// Window ------------------------------------------------------------------------------------------

/** Selector within a step of the practice. */
export const cell = (label, part) => `[data-step="${label}"] ${part}`;

export async function picture(name) {
  if (!shots) return;
  await browser.until("typeset fonts", () => document.fonts.status === "loaded");
  await sleep(250);
  writeFileSync(join(shots, `${name}.png`), await browser.screenshot());
}

export const sleep = (time) => new Promise((resolve) => setTimeout(resolve, time));

/** Sends a question to the tutor as soon as the last reply has ended. */
export async function ask(text) {
  await browser.until("the end of the last reply", () => document.querySelector("#send").innerText === "Ask");
  await browser.type("#question-for-tutor", text);
  await browser.click("#send", "Ask");
}

export async function closeTutor() {
  await browser.click("#tutor .icon-button[aria-label='Close the tutor']");
}

/** Fetches the current state of the replacement for GitHub. */
export async function update() {
  await browser.until("the end of the message", () => document.querySelectorAll(".notice").length === 0);
  await browser.click(".tab", "Skill tree");
  await browser.click("button", "Look for new packages");
  await browser.sees("The library is up to date and has new content.");
}

// Start and end -----------------------------------------------------------------------------------

/** Waits until an address answers, or until it no longer does. */
async function wait(address, answers = true) {
  for (let attempt = 0; attempt < 200; attempt += 1) {
    const reached = await fetch(address).then(
      () => true,
      () => false,
    );
    if (reached === answers) return;
    await sleep(100);
  }
  throw new Error(`${address} ${answers ? "does not answer" : "still answers"}`);
}

export async function start() {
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

export async function stop() {
  await browser.close();
  if (program?.exitCode === null) {
    program.kill();
    await once(program, "exit");
    await wait(debugPort, false);
  }
}

/**
 * Prepares library, settings and driver, and starts the program.
 *
 * @param {() => void} [prepare] Runs before the first start.
 */
export async function setUp(prepare) {
  if (shots) mkdirSync(shots, { recursive: true });
  mkdirSync(origin, { recursive: true });
  mkdirSync(data, { recursive: true });
  git("init", "--quiet", "--initial-branch=main");
  writeFileSync(join(origin, ".gitattributes"), "packages/** -text\n");
  writeFileSync(join(origin, "README.md"), "Not needed by the program\n");
  mkdirSync(join(origin, "packages"));
  writeFileSync(join(origin, "packages", "tree.json"), JSON.stringify(tree));
  publish();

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
  prepare?.();
  const [command, ...args] = windows
    ? [process.env.PRIMER_NATIVE_DRIVER, "--port=4444"]
    : ["tauri-driver", "--port", "4444", "--native-port", "4445"];
  driver = spawn(command, args, { env: environment, stdio: "inherit" });
  await wait(`${browser.address}/status`);
  await start();
}

export async function tearDown() {
  await stop().catch(() => {});
  if (driver) {
    driver.kill();
    await once(driver, "exit");
  }
  rmSync(work, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
}
