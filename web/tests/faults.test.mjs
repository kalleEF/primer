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

const read = (/** @type {string} */ path) => JSON.parse(readFileSync(join(SITE, path), "utf8"));
const offer = read("r/files.json");
const library = read("library.json");

/**
 * Primers that a new visitor can open. Without its storage, Primer knows no setting that opens the others.
 *
 * @type {any[]}
 */
const ready = library.packages.filter((/** @type {any} */ { id }) => {
  const sections = library.tree.areas.flatMap((/** @type {any} */ area) => area.sections);
  const place = sections
    .flatMap((/** @type {any} */ section) => section.primers)
    .find((/** @type {any} */ primer) => primer.id === id);
  const released = (/** @type {string} */ name) =>
    library.packages.some((/** @type {any} */ entry) => entry.id === name);
  return !place?.builds_on.some(released);
});
const ID = ready[0].id;
const TITLE = ready[0].card.title;

/** One of them whose practice runs on this site. */
const practised = ready.find(({ content }) => {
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

/**
 * Lets the browser refuse some commands of its storage until `repair` is called.
 *
 * @param {import("playwright").Page} page
 * @param {string[]} commands
 */
async function refuse(page, commands) {
  await page.evaluate((names) => {
    const all = /** @type {Record<string, any>} */ (IDBObjectStore.prototype);
    Object.assign(window, { broken: true });
    for (const name of names) {
      const real = all[name];
      all[name] = function (/** @type {any[]} */ ...values) {
        if (Reflect.get(window, "broken")) throw new DOMException("simulated", "UnknownError");
        return real.apply(this, values);
      };
    }
  }, commands);
}

/** @param {import("playwright").Page} page */
const repair = (page) => page.evaluate(() => Object.assign(window, { broken: false }));

test("a change that could not be stored is stored as soon as possible", async () => {
  const visitor = await visit();
  const { page, open, reload, close } = visitor;
  await open(`#/package/${ID}/explainer`);
  await refuse(page, ["put"]);
  await finishPart(page);
  await page.waitForSelector('.notice:has-text("could not be stored")');
  await repair(page);
  await page.waitForSelector('.notice:has-text("Your progress is stored again.")');
  assert.equal(await page.locator('.notice:has-text("could not be stored")').count(), 0);
  await reload();
  assert.match(await cardOf(visitor), /1 of 5 parts done/);
  await close();
});

test("everything can be deleted while a change waits", async () => {
  const visitor = await visit();
  const { page, open, close } = visitor;
  /** @type {string[]} */
  const questions = [];
  page.on("dialog", (dialog) => {
    questions.push(dialog.type());
    return dialog.accept();
  });
  await open(`#/package/${ID}/explainer`);
  await refuse(page, ["put"]);
  await finishPart(page);
  await page.waitForSelector('.notice:has-text("could not be stored")');
  await page.evaluate(() => (location.hash = "#/settings"));
  await page.click("#delete-everything");
  await page.waitForSelector("#introduction");
  assert.deepEqual(questions, ["confirm"], "the browser does not ask whether to leave the page");
  await open(`#/package/${ID}/explainer`);
  await finishPart(page);
  await page.waitForSelector("iframe.toy-frame");
  assert.match(await cardOf(visitor), /1 of 5 parts done/, "new work is stored");
  await close();
});

test("if nothing can be deleted, Primer says so and goes on storing", async () => {
  const visitor = await visit();
  const { page, open, close } = visitor;
  page.on("dialog", (dialog) => dialog.accept());
  await open("#/settings");
  await refuse(page, ["clear"]);
  await page.click("#delete-everything");
  await page.waitForSelector('.problem:has-text("did not delete your data")');
  await page.evaluate((id) => (location.hash = `#/package/${id}/explainer`), ID);
  await finishPart(page);
  await page.waitForSelector("iframe.toy-frame");
  assert.match(await cardOf(visitor), /1 of 5 parts done/);
  await close();
});

test("a tab with unsaved changes offers them as a file when another one takes over", async () => {
  const { page, context, address, open, close } = await visit();
  await open(`#/package/${ID}/explainer`);
  await refuse(page, ["put"]);
  await finishPart(page);
  await page.waitForSelector('.notice:has-text("could not be stored")');
  const other = await context.newPage();
  await other.goto(address);
  await other.click("#use-this-tab");
  await other.waitForSelector(".package");
  await page.waitForSelector('.lead:has-text("could not store the last part")');
  const [file] = await Promise.all([
    page.waitForEvent("download"),
    page.getByRole("button", { name: "Save my progress as a file" }).click(),
  ]);
  const { events } = JSON.parse(readFileSync(await file.path(), "utf8"));
  assert.ok(events.some((/** @type {any} */ event) => event.part === "explainer" && event.done));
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
  assert.match(await cardOf(visitor), /1 of 5 parts done/);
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
  const { page, context, open, reload, close } = await visit();
  await open(`#/package/${practised}/practice`);
  await page.waitForSelector("#load-r");
  await page.click("#load-r");
  await page.waitForSelector('#r-state :text("is ready")', { timeout: 120_000 });
  await page.evaluate(async () => {
    const { base } = await (await fetch("r/files.json")).json();
    const { path } = base.find((/** @type {any} */ part) => part.path.endsWith("R.wasm"));
    const store = await caches.open("primer-r");
    await store.put(new URL(`r/${path}`, location.href), new Response("damaged"));
  });
  // From here on, the clock runs faster than the browser. This start needs no download, whose time would
  // run out.
  await context.clock.install();
  await reload();
  await page.waitForSelector('#r-state :text("Starting R")');
  const given = page.locator('#r-state .problem:has-text("R has not started")');
  await until(async () => {
    await context.clock.runFor("01:00");
    return given.isVisible();
  }, "Primer gives up the start of R");
  await page.getByRole("button", { name: "Try again" }).click();
  await page.waitForSelector('#r-state :text("is ready")', { timeout: 120_000 });
  await close();
});

test("a connection that goes silent while R arrives is named", { skip: !practised }, async () => {
  const { page, context, open, close } = await visit();
  await context.clock.install();
  await open(`#/package/${practised}/practice`);
  await page.waitForSelector("#load-r");
  await page.evaluate(() => {
    const { fetch } = window;
    Object.assign(window, { silent: true });
    window.fetch = (address, options) => {
      if (!Reflect.get(window, "silent") || !String(address).endsWith("R.wasm"))
        return fetch(address, options);
      return new Promise((_, reject) => {
        options?.signal?.addEventListener("abort", () => reject(new DOMException("ended", "AbortError")));
      });
    };
  });
  await page.click("#load-r");
  await page.waitForSelector('#r-state :text("Loading R")');
  const given = page.locator('#r-state .problem:has-text("The connection was interrupted")');
  await until(async () => {
    await context.clock.runFor("00:20");
    return given.isVisible();
  }, "Primer says that nothing arrives");
  await page.evaluate(() => Object.assign(window, { silent: false }));
  await page.getByRole("button", { name: "Try again" }).click();
  await page.waitForSelector('#r-state :text("is ready")', { timeout: 120_000 });
  await close();
});

test("a connection that breaks off while R arrives is named", { skip: !practised }, async () => {
  const { page, open, close } = await visit();
  await open(`#/package/${practised}/practice`);
  await page.waitForSelector("#load-r");
  await page.evaluate(() => {
    const { fetch } = window;
    window.fetch = async (address, options) => {
      const reply = await fetch(address, options);
      if (!String(address).endsWith("R.wasm")) return reply;
      window.fetch = fetch;
      // Safari hands over the whole file in one or two pieces, so the first one has to break off
      const broken = new TransformStream({
        transform(piece, target) {
          target.enqueue(piece.slice(0, 1000));
          target.error(new TypeError("network error"));
        },
      });
      return new Response(reply.body?.pipeThrough(broken), { headers: reply.headers });
    };
  });
  await page.click("#load-r");
  const problem = page.locator("#r-state .problem");
  await problem.waitFor();
  assert.match(await problem.innerText(), /^The connection was interrupted/);
  // Nothing goes on in the background, which would cost data
  const stored = () => page.evaluate(async () => (await (await caches.open("primer-r")).keys()).length);
  const before = await stored();
  await page.waitForTimeout(1000);
  assert.equal(await stored(), before);
  assert.ok(await problem.isVisible());
  await page.getByRole("button", { name: "Try again" }).click();
  await page.waitForSelector('#r-state :text("is ready")', { timeout: 120_000 });
  await close();
});

test("R starts without the worker of the site, and is not loaded twice", { skip: !practised }, async () => {
  const { page, context, server, open, close } = await visit();
  let sent = 0;
  server.on("request", ({ url }) => {
    if (url?.endsWith("R.wasm")) sent += 1;
  });
  await context.addInitScript(() => {
    ServiceWorkerContainer.prototype.register = async () => {
      throw new DOMException("simulated", "SecurityError");
    };
  });
  await open(`#/package/${practised}/practice`);
  await page.waitForSelector("#load-r");
  await page.click("#load-r");
  await page.waitForSelector('#r-state :text("is ready")', { timeout: 120_000 });
  assert.equal(sent, 1, "the server sends the largest file once");
  await close();
});

/** Notes every message that the page shows for a moment. @param {import("playwright").BrowserContext} context */
async function messagesOf(context) {
  /** @type {string[]} */
  const messages = [];
  await context.exposeFunction("note", (/** @type {string} */ text) => messages.push(text));
  await context.addInitScript(() => {
    new MutationObserver((changes) => {
      for (const node of changes.flatMap(({ addedNodes }) => [...addedNodes])) {
        if (node instanceof HTMLElement && node.matches(".notice"))
          Reflect.get(window, "note")(node.innerText);
      }
    }).observe(document, { childList: true, subtree: true });
  });
  return messages;
}

test("R waits for a worker that is slow to arrive", { skip: !practised }, async () => {
  const { page, context, open, close } = await visit();
  const messages = await messagesOf(context);
  await context.addInitScript(() => {
    const { register } = ServiceWorkerContainer.prototype;
    /** @param {string} address */
    ServiceWorkerContainer.prototype.register = async function (address) {
      await new Promise((resolve) => setTimeout(resolve, 2000));
      return register.call(this, address);
    };
  });
  await open(`#/package/${practised}/practice`);
  await page.waitForSelector("#load-r");
  await page.click("#load-r");
  await page.waitForSelector('#r-state :text("is ready")', { timeout: 120_000 });
  assert.deepEqual(messages, []);
  await close();
});

test(
  "a reload that passes all stores still finds R",
  { skip: !practised || ENGINE !== "chromium" },
  async () => {
    const { page, context, open, close } = await visit();
    const messages = await messagesOf(context);
    await open(`#/package/${practised}/practice`);
    await page.waitForSelector("#load-r");
    await page.click("#load-r");
    await page.waitForSelector('#r-state :text("is ready")', { timeout: 120_000 });
    // As with Shift and the button of the browser
    const tools = await context.newCDPSession(page);
    const loaded = page.waitForEvent("load");
    await tools.send("Page.reload", { ignoreCache: true });
    await loaded;
    await page.waitForSelector('#r-state :text("is ready")', { timeout: 120_000 });
    assert.deepEqual(messages, []);
    await close();
  },
);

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
    writeFileSync(index, readFileSync(index, "utf8").replaceAll(TITLE, "A new title"));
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
