// The R practice in the browser: every step and every solution of every primer, and what a learner does
// besides. A site that was built without R packages can only run the practices that need none.
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { after, test } from "node:test";
import { endBrowser, ENGINE, SITE, textOf, until, visit } from "./visit.mjs";

after(endBrowser);

/** Longest time for a single step, in milliseconds. */
const LIMIT = 240_000;

/** A section of the file with the solutions: the name of a task, and code up to the next name. */
const SECTION = /^## ---- (.+) ----$([\s\S]*?)(?=^## ---- |$(?![\s\S]))/gm;

const read = (/** @type {string} */ path) => JSON.parse(readFileSync(join(SITE, path), "utf8"));
const offer = read("r/files.json");

/** @type {{ id: string, needs: string[], solutions: Record<string, string>, runs: boolean }[]} */
const practices = read("library.json").packages.map((/** @type {any} */ { id, content }) => {
  const { texts } = read(content);
  const needs = JSON.parse(texts["practice/tasks.json"]).packages;
  /** @type {Record<string, string>} */
  const solutions = {};
  for (const [, label, code] of texts["practice/solutions.R"].matchAll(SECTION))
    solutions[label] = code.trim();
  const runs = needs.every((/** @type {string} */ name) => name in offer.packages);
  return { id, needs, solutions, runs };
});

/** Practice for everything that does not depend on the primer. */
const any = practices.find(({ runs }) => runs);

/** Opens a practice and starts R. @param {Awaited<ReturnType<typeof visit>>} visitor @param {string} id */
async function begin({ page, open }, id) {
  await open(`#/package/${id}/practice`);
  await page.waitForSelector("#load-r");
  const size = await textOf(page, "#r-state p");
  await page.click("#load-r");
  await page.waitForSelector('#r-state :text("is ready")', { timeout: LIMIT });
  return size;
}

/** @param {import("playwright").Page} page @param {string} label */
const stepOf = (page, label) => page.locator(`[data-step="${label}"]`);

/** Runs a step, with other code if given, and waits for its end. */
async function run(
  /** @type {import("playwright").Page} */ page,
  /** @type {string} */ label,
  /** @type {string} */ code = "",
) {
  const step = stepOf(page, label);
  if (code) await step.locator("textarea").fill(code);
  await step.locator('[data-action="run"]').click();
  await finished(page, label);
  const output = step.locator(".output");
  return (await output.isVisible()) ? output.innerText() : "";
}

/** @param {import("playwright").Page} page @param {string} label */
async function finished(page, label) {
  const button = stepOf(page, label).locator('[data-action="run"]');
  await until(async () => !/^Stop/.test(await button.innerText()), `the end of ${label}`, LIMIT);
}

for (const { id, needs, solutions, runs } of practices) {
  if (!runs && offer.index === "") {
    test(`every step and every solution works: ${id}`, { skip: `needs ${needs.join(", ")}` });
    continue;
  }
  if (!runs) {
    test(`a practice that R in the browser cannot run leads to the program: ${id}`, async () => {
      const { page, open, end } = await visit();
      await open(`#/package/${id}/practice`);
      await page.waitForSelector('#r-state :text("which the web app does not have")');
      await end();
    });
    continue;
  }
  test(`every step and every solution works: ${id}`, async (t) => {
    const visitor = await visit(ENGINE === "webkit" ? "phone" : "computer");
    const { page, end } = visitor;
    t.diagnostic(await begin(visitor, id));
    t.diagnostic(await textOf(page, "#r-state"));
    const labels = await page
      .locator("[data-step]")
      .evaluateAll((all) => all.map((step) => step.getAttribute("data-step") ?? ""));
    assert.ok(Object.keys(solutions).every((label) => labels.includes(label)));
    for (const label of labels) {
      const start = Date.now();
      const output = await run(page, label, solutions[label]);
      const step = stepOf(page, label);
      assert.equal(await step.locator(".output .error, .problem").count(), 0, `${label}: ${output}`);
      if (label in solutions) {
        assert.equal(await step.locator(".verdict").innerText(), "Solved", `${label}: ${output}`);
      }
      const seconds = (Date.now() - start) / 1000;
      if (seconds > 5) t.diagnostic(`${label}: ${seconds.toFixed(0)} seconds`);
    }
    await end();
  });
}

test("a learner stops R, starts it again and keeps the code", { skip: !any }, async () => {
  const visitor = await visit();
  const { page, reload, end } = visitor;
  await begin(visitor, any?.id ?? "");
  const label = "own-data";
  await stepOf(page, label).locator("textarea").fill("repeat { }");
  await stepOf(page, label).locator('[data-action="run"]').click();
  await page.waitForTimeout(1500);
  await stepOf(page, label).locator('[data-action="run"]').click();
  await finished(page, label);
  assert.match(await stepOf(page, label).innerText(), /Stopped\. R starts again/);
  // R writes a great deal here, and the page still hears the button
  await stepOf(page, label).locator("textarea").fill('repeat cat("and on\\n")');
  await stepOf(page, label).locator('[data-action="run"]').click();
  await page.waitForTimeout(1500);
  await stepOf(page, label).locator('[data-action="run"]').click();
  await finished(page, label);
  assert.match(await run(page, label, 'cat("back again\\n"); warning("take care")'), /back again/);
  assert.match(await run(page, label, 'stop("not like this")'), /not like this/);
  assert.match(await run(page, label, "q()"), /R stays open here/);
  assert.match(await run(page, label, "x <- 6 * 7\nx"), /42/);
  await reload();
  assert.equal(await stepOf(page, label).locator("textarea").inputValue(), "x <- 6 * 7\nx");
  await end();
});

test("the learner's own file reaches R and stays in the page", { skip: !any }, async () => {
  const visitor = await visit();
  const { page, end } = visitor;
  await begin(visitor, any?.id ?? "");
  const [chooser] = await Promise.all([
    page.waitForEvent("filechooser"),
    stepOf(page, "own-data").locator('[data-action="file"]').click(),
  ]);
  await chooser.setFiles({
    name: "my survey.csv",
    mimeType: "text/csv",
    buffer: Buffer.from("group,value\na,1\nb,41\n"),
  });
  const code = stepOf(page, "own-data").locator("textarea");
  await until(
    async () => (await code.inputValue()).includes("own-data/my survey.csv"),
    "the path in the code",
  );
  assert.match(
    await run(page, "own-data", 'mine <- read.csv("own-data/my survey.csv")\nsum(mine$value)'),
    /42/,
  );
  await end();
});

test("code that comes with a file has to be allowed", { skip: !any }, async () => {
  const visitor = await visit();
  const { page, open, end } = visitor;
  const change = { text: 'cat("from the file\\n")', original: "", at: "2026-12-20T10:00:00Z" };
  const practices = { [any?.id ?? ""]: { code: { "own-data": change }, tasks: {} } };
  const progress = { primer_progress: 1, saved: "2026-12-20T10:00:00Z", events: [], practices };
  await open("#/settings");
  const [chooser] = await Promise.all([page.waitForEvent("filechooser"), page.click("#load-progress")]);
  const buffer = Buffer.from(JSON.stringify(progress));
  await chooser.setFiles({ name: "progress.json", mimeType: "application/json", buffer });
  await page.waitForSelector('.notice:has-text("1 new entry")');
  await open(`#/package/${any?.id}/practice`);
  await page.click("#load-r");
  await page.waitForSelector('#r-state :text("comes from a file with progress")');
  await page.locator('#r-state [data-action="trust"]').click();
  await page.waitForSelector('#r-state :text("is ready")', { timeout: LIMIT });
  assert.match(await run(page, "own-data"), /from the file/);
  await end();
});

test("a copy for RStudio holds the code of the learner", { skip: !any }, async () => {
  const { page, open, end } = await visit();
  await open(`#/package/${any?.id}/practice`);
  await stepOf(page, "own-data").locator("textarea").fill("# my own line");
  const [file] = await Promise.all([page.waitForEvent("download"), page.click("#save-copy")]);
  assert.equal(file.suggestedFilename(), `${any?.id}-practice.zip`);
  const texts = execFileSync("unzip", ["-p", await file.path(), "*.Rmd"], { encoding: "utf8" });
  assert.match(texts, /# my own line/);
  await end();
});

test(
  "the practice works without a connection once R was there",
  { skip: !any || ENGINE !== "chromium" },
  async () => {
    const visitor = await visit();
    const { page, context, reload, end } = visitor;
    await visitor.open();
    await page.evaluate(() => navigator.serviceWorker.ready.then(() => null));
    await begin(visitor, any?.id ?? "");
    const [first] = await page
      .locator("[data-step]")
      .evaluateAll((all) => all.map((step) => step.getAttribute("data-step") ?? ""));
    await run(page, first);
    await context.setOffline(true);
    await reload();
    await page.waitForSelector('#r-state :text("is ready")', { timeout: LIMIT });
    await run(page, first);
    assert.equal(await stepOf(page, first).locator(".output .error, .problem").count(), 0);
    await end();
  },
);
