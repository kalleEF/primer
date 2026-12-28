// Opens the finished site in a real browser, and notes everything that must not happen there.
//
//     PRIMER_BROWSER   chromium (default), firefox or webkit
//     PRIMER_CHROME    path of an installed Chrome, in place of the browser of Playwright
//     PRIMER_SITE      folder of the site, if it is not web/site
import assert from "node:assert/strict";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as playwright from "playwright";
import { serve } from "../serve.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
export const ENGINE = process.env.PRIMER_BROWSER ?? "chromium";
export const SITE = process.env.PRIMER_SITE ?? join(HERE, "..", "site");

/** Sizes of the screen. @type {Record<string, import("playwright").BrowserContextOptions>} */
export const DEVICES = {
  computer: { viewport: { width: 1280, height: 860 } },
  phone: {
    viewport: { width: 390, height: 844 },
    hasTouch: true,
    // Firefox cannot pretend to be a phone
    ...(ENGINE === "firefox" ? {} : { isMobile: true }),
  },
};

/** @type {import("playwright").Browser | null} */
let browser = null;

export async function endBrowser() {
  await browser?.close();
  browser = null;
}

/** Somebody who has opened all primers, so that a test can look into each one. */
const EXPERIENCED = { open_all: true };

/**
 * A visitor with a browser of their own, without any traces of earlier visits except for the settings.
 *
 * @param {string} [device]
 * @param {{ site?: string, settings?: object | null }} [options] `settings: null` stands for a new visitor.
 */
export async function visit(device = "computer", { site = SITE, settings = EXPERIENCED } = {}) {
  browser ??= await playwright[/** @type {"chromium"} */ (ENGINE)].launch(
    process.env.PRIMER_CHROME
      ? { executablePath: process.env.PRIMER_CHROME, args: ["--no-sandbox"] }
      : undefined,
  );
  const { server, address } = await serve(site);
  // A failed test ends without closing its visit
  server.unref();
  const context = await browser.newContext({ ...DEVICES[device], acceptDownloads: true });
  /** @type {string[]} */
  const faults = [];
  context.on("request", (request) => {
    const url = request.url();
    if (!/^(data|blob|about):/.test(url) && !url.startsWith(address)) faults.push(`asked ${url}`);
  });
  context.on("weberror", (error) => faults.push(`error: ${error.error()}`));
  // Firefox also reports what it no longer needs, because the page was left before the file arrived
  const left =
    /downloadable font: download failed .* status=2152398850|Failed to load ‘’\. A ServiceWorker intercepted/;
  context.on("console", (message) => {
    if (message.type() === "error" && !left.test(message.text())) faults.push(`console: ${message.text()}`);
  });
  const page = await context.newPage();
  page.setDefaultTimeout(20_000);
  if (settings) {
    // This page has no script, so Primer starts later and finds the file as if it had written it
    await page.goto(`${address}impressum.html`);
    await page.evaluate(store, ["settings.json", JSON.stringify(settings)]);
  }

  /** Opens a page of Primer, such as `#/sheets`. @param {string} [hash] */
  const open = async (hash = "") => {
    await page.goto(address + hash);
    await page.waitForSelector("#page h1");
  };
  /** Starts the page again, as with the button of the browser. */
  const reload = async () => {
    await page.reload();
    await page.waitForSelector("#page h1");
  };
  const close = async () => {
    await context.close();
    server.close();
    server.closeAllConnections();
  };
  /** Ends the visit and makes sure that nothing went wrong on the way. */
  const end = async () => {
    await close();
    assert.deepEqual(faults, []);
  };
  return { page, context, server, address, faults, open, reload, close, end };
}

/** Writes a file into the storage of Primer. Runs in the page. @param {string[]} file */
function store([name, text]) {
  return new Promise((done, fail) => {
    const request = indexedDB.open("primer", 1);
    request.onupgradeneeded = () => request.result.createObjectStore("files");
    request.onerror = () => fail(request.error);
    request.onsuccess = () => {
      const transaction = request.result.transaction("files", "readwrite");
      transaction.objectStore("files").put(new TextEncoder().encode(text), name);
      transaction.onerror = () => fail(transaction.error);
      transaction.oncomplete = () => {
        request.result.close();
        done(null);
      };
    };
  });
}

/**
 * Takes the connection away from Chrome, together with the files that it keeps for ten minutes on its own.
 * What still works then comes from the stores of Primer.
 *
 * @param {import("playwright").Page} page
 */
export async function disconnect(page) {
  const chrome = await page.context().newCDPSession(page);
  await chrome.send("Network.clearBrowserCache");
  await page.context().setOffline(true);
}

/**
 * Asks again and again until the answer is yes. For everything that has no element to wait for.
 *
 * @param {() => Promise<unknown>} check
 * @param {string} what
 * @param {number} [limit] in milliseconds
 */
export async function until(check, what, limit = 20_000) {
  const end = Date.now() + limit;
  while (!(await check())) {
    if (Date.now() > end) throw new Error(`Waited in vain: ${what}`);
    await new Promise((done) => setTimeout(done, 100));
  }
}

/** Text of an element as a visitor sees it. @param {import("playwright").Page} page @param {string} selector */
export const textOf = (page, selector) => page.locator(selector).first().innerText();
