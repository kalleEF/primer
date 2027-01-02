// What the site under test offers, copies of it that a test may change, and progress from a file.
import { createHash, randomUUID } from "node:crypto";
import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { SITE } from "./visit.mjs";

/** A primer with everything that the tests need. */
export const ID = "concentration-index";
export const TITLE = "The concentration index";

/** The skill tree and the primers of the site. */
export const { tree, packages } = JSON.parse(readFileSync(join(SITE, "library.json"), "utf8"));

/**
 * Statement with a note of its own in the explainer of the main package. Either one of its sources
 * was read in full, or all of them in part.
 *
 * @param {boolean} inFull
 */
export function findStatement(inFull) {
  const entry = packages.find((/** @type {any} */ one) => one.id === ID);
  const { texts } = JSON.parse(readFileSync(join(SITE, entry.content), "utf8"));
  const { sources } = JSON.parse(texts["sources.json"]);
  const complete = new Set(
    sources
      .filter((/** @type {any} */ source) => source.read === "full_text")
      .map((/** @type {any} */ source) => source.id),
  );
  const { claims } = JSON.parse(texts["claims.json"]);
  return claims.find(
    (/** @type {any} */ { id, basis, support }) =>
      basis === "full_text" &&
      texts["explainer.md"].includes(`]{${id}}`) &&
      support.some((/** @type {any} */ place) => complete.has(place.source)) === inFull,
  ).id;
}

/** All sections of the skill tree. @type {any[]} */
export const sections = tree.areas.flatMap((/** @type {any} */ area) => area.sections);

/** All primers of the skill tree. @type {any[]} */
export const primers = sections.flatMap((section) => section.primers);

/** Whether a primer is released. @param {string} id */
export const isReleased = (id) => packages.some((/** @type {any} */ entry) => entry.id === id);

/** The section with the primer of the tests, and a primer that is planned. */
export const SECTION = sections.find((section) =>
  section.primers.some((/** @type {any} */ one) => one.id === ID),
);
export const PLANNED = primers.find(({ id }) => !isReleased(id));

/**
 * A copy of the site that a test may change. R is not part of it, because copying it would take long.
 *
 * @param {(site: string, change: (path: string, edit: (text: string) => string) => void) => Promise<void>} work
 */
export async function withCopy(work) {
  const site = mkdtempSync(join(tmpdir(), "primer-site-"));
  const list = join(site, "site.json");
  try {
    cpSync(SITE, site, { recursive: true, filter: (path) => !/[\\/]r[\\/](\d|packages|sources)/.test(path) });
    await work(site, (path, edit) => {
      const text = edit(readFileSync(join(site, path), "utf8"));
      writeFileSync(join(site, path), text);
      const files = JSON.parse(readFileSync(list, "utf8"));
      files[path] = createHash("sha256").update(text).digest("hex");
      writeFileSync(list, JSON.stringify(files));
    });
  } finally {
    rmSync(site, { recursive: true, force: true });
  }
}

/** A finished quiz. @param {{ id: string, card: any }} primer @param {number} score of ten points @param {string} [at] */
export function quiz({ id, card }, score, at = "2026-12-20T10:00:00Z") {
  const about = { at, package: id, version: card.version };
  return { ...about, event: "session_finished", session: randomUUID(), mode: "quiz", score, total: 10 };
}

/** Everything that completes some primers. @param {{ id: string, card: any }[]} primers */
export function completed(primers) {
  return primers.flatMap((primer) => {
    const passed = quiz(primer, 9);
    const { at, package: id, version } = passed;
    return [passed, { at, package: id, version, event: "part_marked", part: "practice", done: true }];
  });
}

/**
 * Adds progress from a file, on the page of the settings.
 *
 * @param {Pick<Awaited<ReturnType<typeof import("./visit.mjs").visit>>, "page" | "open">} visitor
 * @param {{ events?: object[], practices?: object }} progress
 */
export async function addProgress({ page, open }, { events = [], practices = {} }) {
  await open("#/settings");
  // The message on an earlier file may still be there
  await page.evaluate(() => document.getElementById("notice")?.replaceChildren());
  const [chooser] = await Promise.all([page.waitForEvent("filechooser"), page.click("#load-progress")]);
  const file = { primer_progress: 1, saved: "2026-12-21T10:00:00Z", events, practices };
  const buffer = Buffer.from(JSON.stringify(file));
  await chooser.setFiles({ name: "progress.json", mimeType: "application/json", buffer });
  await page.waitForSelector('.notice:has-text("Your progress was added")');
}
