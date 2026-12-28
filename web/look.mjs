// Works with the published site as a visitor does: opens a primer, starts R and runs a step.
//
//     node look.mjs ADDRESS [CHECKSUM]
//
// The tests before the publication use a server of their own. Only this visit shows whether GitHub Pages
// delivers all files as they are. CHECKSUM belongs to site.json of the version that was just published.
import { createHash } from "node:crypto";
import { chromium } from "playwright";

const [address, checksum] = process.argv.slice(2);
if (!address) throw new Error("Which address? node look.mjs ADDRESS [CHECKSUM]");

/** Opens every primer. A new visitor would find some of them locked, because they build on others. */
const SETTINGS = "#/settings";
const OPEN_ALL = "#open-all";

/** A practice that needs several R packages, and what one of its steps has to print. */
const PRACTICE = "#/package/concentration-index/practice";
const STEP = '[data-step="index"]';
const RESULT = /C\s[^]*-0\.\d+/;

/** Longest wait until GitHub hands out the new version, in milliseconds. */
const PATIENCE = 15 * 60_000;

/** Checksum of the list of files that visitors receive now. */
async function published() {
  const reply = await fetch(new URL("site.json", address), { cache: "no-store" });
  const content = Buffer.from(await reply.arrayBuffer());
  return createHash("sha256").update(content).digest("hex");
}

const start = Date.now();
while (checksum && (await published()) !== checksum) {
  if (Date.now() - start > PATIENCE) throw new Error("The new version has not appeared.");
  await new Promise((resolve) => setTimeout(resolve, 15_000));
}

const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  await page.goto(new URL(SETTINGS, address).href);
  await page.locator(OPEN_ALL).check({ timeout: 60_000 });
  await page.goto(new URL(PRACTICE, address).href);
  await page.locator(`${STEP} [data-action="run"]`).click({ timeout: 60_000 });
  const output = page.locator(`${STEP} .output`);
  const problem = page.locator(".problem");
  await output.or(problem).first().waitFor({ timeout: 300_000 });
  await page.waitForTimeout(1000);
  const state = await page.locator("#r-state").innerText();
  if ((await problem.count()) > 0) throw new Error(await problem.first().innerText());
  const text = await output.innerText();
  if (!RESULT.test(text)) throw new Error(`Unexpected output: ${text}`);
  console.log(`${state}\n${text}\nThe published site works.`);
} finally {
  await browser.close();
}
