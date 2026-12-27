// What happens when something goes wrong: storage that fails, a full device, damaged files, a browser
// that allows nothing. Progress must not get lost, and a visitor must always get on.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { after, test } from "node:test";
import { endBrowser, ENGINE, SITE, textOf, until, visit } from "./visit.mjs";

after(endBrowser);

const ID = "concentration-index";

const read = (/** @type {string} */ path) => JSON.parse(readFileSync(join(SITE, path), "utf8"));
const offer = read("r/files.json");
/** A primer whose practice runs on this site. */
const practised = read("library.json").packages.find((/** @type {any} */ { content }) => {
  const { packages } = JSON.parse(read(content).texts["practice/tasks.json"]);
  return packages.every((/** @type {string} */ name) => name in offer.packages);
})?.id;

/** Marks the part on screen as done. @param {import("playwright").Page} page */
const finishPart = (page) => page.locator(".end-of-part .button.primary").click();

/** Text on the card of the primer. @param {Awaited<ReturnType<typeof visit>>} visitor */
async function cardOf({ page, open }) {
  await open();
  return textOf(page, `[data-package="${ID}"]`);
}

test("a change that could not be stored is stored as soon as possible", async () => {
  const visitor = await visit();
  const { page, open, reload, close } = visitor;
  await open(`#/package/${ID}/explainer`);
  await page.evaluate(() => {
    const { put } = IDBObjectStore.prototype;
    Object.assign(window, { broken: true });
    IDBObjectStore.prototype.put = function (/** @type {any} */ value, /** @type {any} */ key) {
      if (Reflect.get(window, "broken")) throw new DOMException("simulated", "UnknownError");
      return put.call(this, value, key);
    };
  });
  await finishPart(page);
  await page.waitForSelector('.notice:has-text("could not be stored")');
  await page.evaluate(() => Object.assign(window, { broken: false }));
  await page.waitForSelector('.notice:has-text("Your progress is stored again.")');
  assert.equal(await page.locator('.notice:has-text("could not be stored")').count(), 0);
  await reload();
  assert.match(await cardOf(visitor), /Explainer done/);
  await close();
});

test("progress that cannot be read is not replaced", async () => {
  const visitor = await visit();
  const { page, context, open, reload, close } = visitor;
  await open(`#/package/${ID}/explainer`);
  await finishPart(page);
  await page.waitForSelector("iframe.toy-frame");
  await context.addInitScript(() => {
    if (sessionStorage.getItem("read")) return;
    sessionStorage.setItem("read", "failed once");
    IDBObjectStore.prototype.getAll = () => {
      throw new DOMException("simulated", "DataError");
    };
  });
  await reload();
  await page.waitForSelector('.notice:has-text("cannot read its storage")');
  await finishPart(page);
  await page.waitForTimeout(500);
  await reload();
  assert.match(await cardOf(visitor), /Explainer done/);
  await close();
});

test("a browser that allows no storage still opens Primer", async () => {
  const visitor = await visit("phone");
  const { page, context, open, close } = visitor;
  await context.addInitScript(() => {
    const refuse = () => {
      throw new DOMException("simulated", "SecurityError");
    };
    for (const name of ["sessionStorage", "localStorage"])
      Object.defineProperty(window, name, { get: refuse });
    IDBFactory.prototype.open = refuse;
    if (navigator.locks) LockManager.prototype.request = async () => refuse();
    CacheStorage.prototype.open = async () => refuse();
  });
  await open(`#/package/${ID}/explainer`);
  await page.waitForSelector('.notice:has-text("cannot read its storage")');
  await page.getByRole("button", { name: "Close the message" }).click();
  await finishPart(page);
  await page.waitForSelector("iframe.toy-frame");
  if (practised) {
    await open(`#/package/${practised}/practice`);
    await page.click("#load-r");
    await page.waitForSelector('#r-state :text("is ready")', { timeout: 120_000 });
  }
  await close();
});

test("a damaged file of R is found and fetched again", { skip: !practised }, async () => {
  const { page, context, open, close } = await visit();
  await context.clock.install();
  await open(`#/package/${practised}/practice`);
  await page.waitForSelector("#load-r");
  await page.evaluate(async () => {
    const { base } = await (await fetch("r/files.json")).json();
    const { path } = base.find((/** @type {any} */ part) => part.path.endsWith("R.wasm"));
    const store = await caches.open("primer-r");
    await store.put(new URL(`r/${path}`, location.href), new Response("damaged"));
  });
  await page.click("#load-r");
  await page.waitForSelector('#r-state :text("Starting R")');
  // The time for the start begins a moment after these words
  const given = page.locator('#r-state .problem:has-text("R has not started")');
  await until(async () => {
    await context.clock.fastForward("01:00");
    return given.isVisible();
  }, "Primer gives up the start of R");
  await page.getByRole("button", { name: "Try again" }).click();
  await page.waitForSelector('#r-state :text("is ready")', { timeout: 120_000 });
  await close();
});

/** Leaves the site no more space than it uses. @param {Awaited<ReturnType<typeof visit>>} visitor @param {number} rest */
async function fill({ page, context, address }, rest) {
  const usage = await page.evaluate(async () => (await navigator.storage.estimate()).usage ?? 0);
  const tools = await context.newCDPSession(page);
  const origin = new URL(address).origin;
  await tools.send("Storage.overrideQuotaForOrigin", { origin, quotaSize: usage + rest });
}

test("without space, R is fetched each time", { skip: !practised || ENGINE !== "chromium" }, async () => {
  const visitor = await visit();
  const { page, open, close } = visitor;
  await open(`#/package/${practised}/practice`);
  await page.waitForSelector("#load-r");
  await page.evaluate(() => navigator.serviceWorker.ready.then(() => null));
  await page.waitForTimeout(500);
  await fill(visitor, 5_000_000);
  await page.click("#load-r");
  await page.waitForSelector('.notice:has-text("no space left to keep R")');
  await page.waitForSelector('#r-state :text("is ready")', { timeout: 120_000 });
  await close();
});

test("without space, Primer still opens after a new version", { skip: ENGINE !== "chromium" }, async () => {
  const site = mkdtempSync(join(tmpdir(), "primer-site-"));
  try {
    cpSync(SITE, site, { recursive: true, filter: (path) => !/[\\/]r[\\/](\d|packages|sources)/.test(path) });
    const visitor = await visit("phone", { site });
    const { page, open, reload, close } = visitor;
    await open();
    await page.evaluate(() => navigator.serviceWorker.ready.then(() => null));
    const [index, list] = ["library.json", "site.json"].map((name) => join(site, name));
    writeFileSync(index, readFileSync(index, "utf8").replaceAll("The concentration index", "A new title"));
    const files = JSON.parse(readFileSync(list, "utf8"));
    files["library.json"] = createHash("sha256").update(readFileSync(index)).digest("hex");
    writeFileSync(list, JSON.stringify(files));
    await reload();
    const fetched = () =>
      page.evaluate(async () => Boolean(await (await caches.open("primer-site")).match("./?next")));
    await until(fetched, "the browser has fetched the new version");
    await fill(visitor, 0);
    for (let start = 1; start <= 3; start += 1) {
      await reload();
      await page.waitForSelector(".package");
    }
    await close();
  } finally {
    rmSync(site, { recursive: true, force: true });
  }
});
