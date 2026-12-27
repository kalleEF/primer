// @ts-check
/**
 * R inside the page. webR runs it in a thread of its own, so the page stays usable while R is working.
 * The core decides what R does. This module loads R and its packages, keeps the learner's files for the
 * session, and passes commands and lines on.
 */

import { announce, notify } from "./app.js";

/** Folder with everything for R on this site. */
const PLACE = new URL("../r/", import.meta.url);

/** Folders inside R: the working folder of the learner, and the exchange with the script. */
const WORK = "/home/web_user/practice";
const EXCHANGE = "/home/web_user/exchange";

/** Folder for the learner's own files, as the code sees it. */
const OWN = "own-data";

/** Time in which lines are collected before they go to the page, in milliseconds. */
const COLLECT = 10;

/**
 * Time that R gets for its start, in seconds. webR does not report that its thread has failed, so the
 * page cannot wait for ever. If R cannot use the store, its files arrive only during the start.
 */
const PATIENCE = { stored: 120, fetched: 900 };

/** Time without any new byte after which a download has failed, in seconds. */
const SILENCE = 60;

/**
 * Time that the worker of this site gets to take over the page, in milliseconds: while it still fetches
 * the site during the first visit, and otherwise.
 */
const TAKE_OVER = { first: 120_000, later: 2000 };

const NO_CONNECTION =
  "R could not be loaded. The practice needs a connection to the internet the first time. Check it and try again.";

const INTERRUPTED =
  "The connection was interrupted, so R is not complete yet. Try again, and only the missing files are fetched. If this happens each time, your network may hold back large files. The practice also works in the program for Windows.";

const STUCK =
  "R has not started. Maybe this device has too little memory for it. Close other pages, load this one again, and try once more. The practice also works in the program for Windows.";

/**
 * What the site offers for R. `home` is the folder of its version, `base` what each start needs, and
 * `packages` has the files of each package together with those of the packages behind it. `index` is the
 * list of packages in the format of R.
 *
 * @typedef {{ path: string, size: number, hash: string }} Part
 * @typedef {{ home: string, base: Part[], index: string, packages: Record<string, Part[]> }} Offer
 */

/** @type {Promise<Offer> | null} */
let offer = null;

/** @returns {Promise<Offer>} */
function readOffer() {
  offer ??= fetch(new URL("files.json", PLACE))
    .then((reply) => {
      if (!reply.ok) throw new Error(`The list of files has the state ${reply.status}.`);
      return reply.json();
    })
    .catch((error) => {
      offer = null;
      throw error instanceof TypeError ? new Error(NO_CONNECTION) : error;
    });
  return offer;
}

/**
 * All files for a practice.
 *
 * @param {string[]} packages
 * @returns {Promise<Part[]>}
 */
async function partsFor(packages) {
  const { base, packages: known } = await readOffer();
  const missing = packages.filter((name) => !(name in known));
  if (missing.length > 0) {
    throw new Error(
      `This practice needs the R ${missing.length === 1 ? "package" : "packages"} ${missing.join(", ")}, which the web app does not have. You can work through it in the program for Windows.`,
    );
  }
  const all = [...base, ...packages.flatMap((name) => known[name])];
  return [...new Map(all.map((part) => [part.path, part])).values()];
}

/** Name of the store of the browser for R. */
export const STORE = "primer-r";

/** Opens the store. Some browsers have none in private windows. */
async function openCache() {
  try {
    return await caches.open(STORE);
  } catch {
    return null;
  }
}

/** @param {Part} part */
const addressOf = (part) => new URL(part.path, PLACE).href;

/** Whether the browser has no space left for the site. @param {unknown} error */
const isFull = (error) => error instanceof DOMException && error.name === "QuotaExceededError";

/** A file that did not arrive completely. */
class Interruption extends Error {
  constructor() {
    super(INTERRUPTED);
  }
}

/**
 * Removes files of earlier versions of R and of its packages, which would only take up space.
 *
 * @param {Cache} cache
 */
async function tidyUp(cache) {
  const { home, base, packages } = await readOffer();
  const current = new Set([...base, ...Object.values(packages).flat()].map(addressOf));
  const own = new URL(home, PLACE).href;
  for (const { url } of await cache.keys()) {
    if (!current.has(url) && !url.startsWith(own)) await cache.delete(url);
  }
}

/**
 * Looks after a failed start whether a stored file is damaged. The next start then fetches it again.
 *
 * @param {string[]} packages
 */
async function removeDamaged(packages) {
  const cache = await openCache();
  if (!cache) return;
  for (const part of await partsFor(packages)) {
    const content = await (await cache.match(addressOf(part)))?.arrayBuffer();
    if (!content) continue;
    const hash = new Uint8Array(await crypto.subtle.digest("SHA-256", content));
    const text = [...hash].map((byte) => byte.toString(16).padStart(2, "0")).join("");
    if (text !== part.hash) await cache.delete(addressOf(part));
  }
}

/**
 * Megabytes that still have to be fetched for a practice.
 *
 * @param {string[]} packages
 */
export async function stillToLoad(packages) {
  const parts = await partsFor(packages);
  const cache = await openCache();
  const stored = new Set((await cache?.keys())?.map((request) => request.url));
  const bytes = parts.reduce((sum, part) => sum + (stored.has(addressOf(part)) ? 0 : part.size), 0);
  return Math.ceil(bytes / 1_000_000);
}

/**
 * Calls `onEnd` once the page has been awake and visible for a number of seconds. A phone halts pages in
 * the background, and this time must not count.
 *
 * @param {number} seconds
 * @param {() => void} onEnd
 */
function countDown(seconds, onEnd) {
  let left = seconds;
  const timer = window.setInterval(() => {
    if (document.hidden) return;
    left -= 1;
    if (left > 0) return;
    clearInterval(timer);
    onEnd();
  }, 1000);
  return {
    stop: () => clearInterval(timer),
    again: () => {
      left = seconds;
    },
  };
}

/** The worker of this site that is on its way during the first visit. */
async function comingWorker() {
  const registration = await navigator.serviceWorker?.getRegistration().catch(() => null);
  if (!registration) return null;
  const { installing, waiting, active } = registration;
  return installing ?? waiting ?? (active?.state === "activating" ? active : null);
}

/**
 * Whether R of this page can use the store. It asks for its files itself, and only the worker of this site
 * can answer from there. Some browsers have no worker in private windows.
 */
const canUseStore = async () => Boolean(navigator.serviceWorker?.controller ?? (await comingWorker()));

/** Waits until the worker has taken over, and says whether it has. @returns {Promise<boolean>} */
async function hasWorker() {
  const workers = navigator.serviceWorker;
  if (workers.controller) return true;
  const coming = await comingWorker();
  return new Promise((resolve) => {
    const answer = () => resolve(workers.controller !== null);
    workers.addEventListener("controllerchange", answer, { once: true });
    coming?.addEventListener("statechange", () => {
      if (coming.state === "redundant") answer();
    });
    setTimeout(answer, coming ? TAKE_OVER.first : TAKE_OVER.later);
  });
}

/** Code that installs packages from this site. R knows their list already. @param {string[]} packages */
function installation(packages) {
  const names = packages.map((name) => `"${name}"`).join(", ");
  return `local({
    info <- utils::available.packages(contriburl = "file:${EXCHANGE}", filters = list())
    info[, "Repository"] <- "${new URL("packages", PLACE).href}"
    webr::install(c(${names}), info = info, quiet = TRUE)
  })`;
}

export class Machine {
  /** The running R. @type {any} */
  #r = null;
  /** Number of starts and ends so far. A start that is no longer the latest one gives up. */
  #turn = 0;
  /** Stops the download of the current start. */
  #download = new AbortController();
  /** Lines that nobody has fetched yet. @type {string[]} */
  #lines = [];
  /** Hands lines to the core, which is waiting for them. @type {((lines: string[] | null) => void) | null} */
  #waiting = null;
  #flush = 0;
  /** Hears of the first line of R. @type {() => void} */
  #firstLine = () => {};
  /** Files of the learner by name. R loses them when it ends, so they are kept here. @type {Map<string, Uint8Array>} */
  #own = new Map();

  // Called by the core ----------------------------------------------------------------------------

  /**
   * Starts R with the packages and files of a practice.
   *
   * @param {string[]} packages
   * @param {Map<string, Uint8Array>} files
   * @param {string} script
   */
  async start(packages, files, script) {
    this.end();
    const turn = this.#turn;
    const check = () => {
      if (turn !== this.#turn) throw new Error("The start of R was stopped.");
    };
    let stored = false;
    if (await canUseStore()) stored = (await this.#load(packages)) && (await hasWorker());
    else {
      notify(
        "Primer cannot use the storage of this browser for R, so R is loaded anew. With a slow connection, this takes some minutes.",
      );
    }
    check();
    /** @type {(error: Error) => void} */
    let giveUp = () => {};
    const patience = new Promise((_, reject) => {
      giveUp = reject;
    });
    const limit = countDown(stored ? PATIENCE.stored : PATIENCE.fetched, () => giveUp(new Error(STUCK)));
    try {
      await Promise.race([this.#boot(packages, files, script, check), patience]);
    } catch (error) {
      check();
      this.end();
      await removeDamaged(packages).catch((problem) => console.info(problem));
      throw error instanceof TypeError ? new Error(NO_CONNECTION) : error;
    } finally {
      limit.stop();
    }
  }

  /**
   * Starts the thread, installs the packages, hands over the files and waits for the script.
   *
   * @param {string[]} packages
   * @param {Map<string, Uint8Array>} files
   * @param {string} script
   * @param {() => void} check Throws if this start is no longer wanted.
   */
  async #boot(packages, files, script, check) {
    const { home, index } = await readOffer();
    const place = new URL(home, PLACE).href;
    const { ChannelType, WebR } = await import(`${place}webr.js`);
    check();
    const r = new WebR({
      baseUrl: place,
      repoUrl: PLACE.href,
      // The other channel would need headers that a simple web server cannot send
      channelType: ChannelType.PostMessage,
      interactive: false,
      RArgs: ["--quiet", "--no-echo", "--no-save", "--no-restore"],
    });
    this.#r = r;
    this.#listen(r);
    await r.init();
    check();
    const text = new TextEncoder();
    for (const folder of [WORK, `${WORK}/data`, `${WORK}/${OWN}`, EXCHANGE]) await r.FS.mkdir(folder);
    if (packages.length > 0) {
      await r.FS.writeFile(`${EXCHANGE}/PACKAGES`, text.encode(index));
      await r.evalRVoid(installation(packages));
      check();
    }
    for (const [name, content] of files) await r.FS.writeFile(`${WORK}/${name}`, content);
    for (const [name, content] of this.#own) await r.FS.writeFile(`${WORK}/${OWN}/${name}`, content);
    await r.FS.writeFile(`${EXCHANGE}/runner.R`, text.encode(script));
    await r.FS.writeFile(`${EXCHANGE}/folder.txt`, text.encode(`${WORK}\n`));
    check();
    const answer = new Promise((resolve) => {
      this.#firstLine = () => resolve(null);
    });
    r.writeConsole(`setwd("${EXCHANGE}"); source("runner.R")`);
    await answer;
  }

  isAlive() {
    return this.#r !== null;
  }

  /** @param {string} name @param {string} content */
  async put(name, content) {
    await this.#r.FS.writeFile(`${EXCHANGE}/${name}`, new TextEncoder().encode(content));
  }

  /** The script waits for its commands at the prompt of R. @param {string} command */
  send(command) {
    this.#r?.writeConsole(`base::getOption("primer")("${command}")`);
  }

  /** The lines since the last call, as soon as there are any, or `null` once R is gone. */
  lines() {
    if (this.#lines.length > 0) return Promise.resolve(this.#lines.splice(0));
    if (!this.#r) return Promise.resolve(null);
    return new Promise((resolve) => {
      this.#waiting = resolve;
    });
  }

  /** @param {string} file */
  async picture(file) {
    const path = `${EXCHANGE}/${file}`;
    const content = await this.#r.FS.readFile(path);
    await this.#r.FS.unlink(path);
    return content;
  }

  /** Ends R at once, also in the middle of a calculation. */
  end() {
    this.#turn += 1;
    this.#download.abort();
    this.#download = new AbortController();
    this.#r?.close();
    this.#r = null;
    this.#lines = [];
    this.#waiting?.(null);
    this.#waiting = null;
  }

  // Called by the page ----------------------------------------------------------------------------

  /**
   * Takes over a file of the learner and returns its path as the code sees it.
   *
   * @param {string} name
   * @param {Uint8Array} content
   */
  async addFile(name, content) {
    this.#own.set(name, content);
    await this.#r?.FS.writeFile(`${WORK}/${OWN}/${name}`, content);
    return `${OWN}/${name}`;
  }

  // Internal --------------------------------------------------------------------------------------

  /** Reads what R writes until it ends. @param {any} r */
  async #listen(r) {
    for await (const { type, data } of r.stream()) {
      if (r !== this.#r) return;
      if (type === "stdout") this.#receive(data);
      else if (type === "stderr") console.info(data);
    }
    if (r !== this.#r) return;
    this.#r = null;
    this.#deliver();
  }

  /** Collects lines for a moment, because running code can write thousands of them. @param {string} line */
  #receive(line) {
    this.#firstLine();
    this.#lines.push(line);
    this.#flush ||= window.setTimeout(() => this.#deliver(), COLLECT);
  }

  #deliver() {
    clearTimeout(this.#flush);
    this.#flush = 0;
    if (!this.#waiting || (this.#lines.length === 0 && this.#r)) return;
    const waiting = this.#waiting;
    this.#waiting = null;
    waiting(this.#lines.length > 0 ? this.#lines.splice(0) : null);
  }

  /**
   * Fetches everything for a practice into the store of the browser and says how far it is. R then finds
   * its files there, also without a connection.
   *
   * @param {string[]} packages
   * @returns Whether everything is in the store.
   */
  async #load(packages) {
    const parts = await partsFor(packages);
    const cache = await openCache();
    if (!cache) return false;
    await tidyUp(cache);
    const stored = new Set((await cache.keys()).map((request) => request.url));
    const waiting = parts.filter((part) => !stored.has(addressOf(part)));
    const total = waiting.reduce((sum, part) => sum + part.size, 0);
    /** @type {Set<Part>} */
    const complete = new Set();
    let loaded = 0;
    let silent = false;
    const download = this.#download;
    const { signal } = download;
    const silence = countDown(SILENCE, () => {
      silent = true;
      download.abort();
    });
    const tell = () => {
      silence.again();
      announce("loading-r", { loaded, total });
    };
    /** Counts the bytes of a file, and refuses one that arrives incomplete. @param {Part} part */
    const count = (part) => {
      let arrived = 0;
      return new TransformStream({
        transform(piece, target) {
          arrived += piece.length;
          loaded += piece.length;
          tell();
          target.enqueue(piece);
        },
        flush(target) {
          if (arrived === part.size) complete.add(part);
          else target.error(new Error(`${part.path} has ${arrived} bytes in place of ${part.size}.`));
        },
      });
    };
    const next = async () => {
      for (let part = waiting.shift(); part; part = waiting.shift()) {
        // The worker of this site leaves these files to the page
        const reply = await fetch(addressOf(part), { signal, cache: "no-store" });
        if (!reply.ok || !reply.body) throw new Error(`${part.path} has the state ${reply.status}.`);
        const type = reply.headers.get("Content-Type") ?? "application/octet-stream";
        const copy = new Response(reply.body.pipeThrough(count(part)), {
          headers: { "Content-Type": type },
        });
        await cache.put(addressOf(part), copy).catch((error) => {
          if (isFull(error) || complete.has(part)) throw error;
          // Each browser has an error of its own for a file that breaks off
          console.info(error);
          throw new Interruption();
        });
      }
    };
    tell();
    try {
      await Promise.all([next(), next(), next(), next()]);
    } catch (error) {
      if (silent) throw new Interruption();
      if (signal.aborted) throw error;
      // The other files are still on their way
      download.abort();
      if (isFull(error)) {
        notify("This browser has no space left to keep R, so it is loaded again for each practice.");
        return false;
      }
      if (error instanceof Interruption) throw error;
      throw new Error(error instanceof TypeError ? NO_CONNECTION : `R could not be loaded. ${error}`);
    } finally {
      silence.stop();
    }
    return true;
  }
}
