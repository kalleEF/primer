// @ts-check
/**
 * The way from the interface to the core in the web app. It takes the place of the file with the same
 * name in the program: the core runs as WebAssembly inside the page, the learner's files lie in the
 * storage of the browser, and R runs in a thread of the page.
 */

import init, { Primer } from "../core/primer.js";
import { IMPRESSUM, notify } from "./app.js";
import { byId, h } from "./dom.js";
import { clearPlaces } from "./places.js";
import { Machine, stillToLoad, STORE } from "./r.js";
import * as store from "./store.js";
import { claimTab, handedOver } from "./tab.js";

/** Largest file of the learner that R receives. The memory of a browser is limited. */
const LARGEST_FILE = 200_000_000;

/** Pause before changes that could not be stored are tried again, in milliseconds. */
const TRY_AGAIN = 5000;

/** Passes the output of a running command on. The program has a class with this name from Tauri. */
export class Channel {
  /** @type {(message: any) => void} */
  onmessage = () => {};
}

const machine = new Machine();

/** Messages of the page itself, for `take_notices`. @type {string[]} */
const notices = [];

/** Address of the content of each package. @type {Map<string, string>} */
const contents = new Map();

const ready = start();

ready.catch((error) => {
  console.error(error);
  byId("page").replaceChildren(
    h(
      "div.view",
      {},
      h("h1", {}, "Primer could not start"),
      h(
        "p.lead",
        {},
        "The first visit needs a connection to the internet and an up-to-date browser. Your progress stays in this browser.",
      ),
      h(
        "div.actions.block-of-page",
        {},
        h("button.button.primary", { type: "button", onclick: () => location.reload() }, "Try again"),
      ),
      h("p.soft.block-of-page", {}, `Reason: ${error?.message ?? error}`),
      h("footer.foot", {}, h("a", { href: IMPRESSUM }, "Impressum")),
    ),
  );
});

/** Brings the core to life with the learner's files and the list of packages. */
async function start() {
  await claimTab(() => {
    machine.end();
    letGo();
    return store.isBehind() ? () => invoke("save_progress") : null;
  });
  if (!("popover" in HTMLElement.prototype && "checkVisibility" in Element.prototype)) {
    notices.push("Your browser is older than Primer expects, so parts of it may not work. Please update it.");
  }
  const [files, index] = await Promise.all([openStore(), read("library.json"), init()]);
  const core = new Primer(files, machine);
  core.setLibrary(index);
  for (const { id, content } of JSON.parse(index).packages) contents.set(id, content);
  void keepOffline();
  return core;
}

/** Lets the browser keep the web app, so that it also opens without a connection. */
async function keepOffline() {
  try {
    await navigator.serviceWorker?.register("sw.js");
  } catch (error) {
    // Private windows can refuse this. The web app then needs a connection each time.
    console.info(error);
  }
}

/** @returns {Promise<Map<string, Uint8Array>>} */
async function openStore() {
  try {
    // Asks the browser to keep the files when space gets scarce. It may refuse.
    void navigator.storage?.persist?.();
    return await store.open();
  } catch (error) {
    console.error(error);
    notices.push(
      "Primer cannot read its storage in this browser. Earlier progress does not appear, and nothing new is kept when you close the page. Load the page again. If that does not help, a private window or the settings for website data can be the reason.",
    );
    return new Map();
  }
}

/** @param {string} address */
async function read(address) {
  const reply = await fetch(address);
  if (!reply.ok) throw problem("package", `${address} could not be loaded (${reply.status}).`);
  return reply.text();
}

/** @param {string} kind @param {string} message */
const problem = (kind, message) => ({ kind, message });

/** Message on the page as long as something is not stored. @type {HTMLElement | null} */
let warning = null;

/** The next attempt to store it. */
let attempt = 0;

/** Asks before the page is closed with changes that are not stored. @param {BeforeUnloadEvent} event */
const hold = (event) => event.preventDefault();

/** Lets the page be closed without a question, and tries nothing again. */
function letGo() {
  clearTimeout(attempt);
  removeEventListener("beforeunload", hold);
}

/** Brings the changes of the core into the storage. @param {Primer} core */
async function keep(core) {
  clearTimeout(attempt);
  if (handedOver) {
    letGo();
    return;
  }
  try {
    await store.save(core.takeChanges());
    if (!warning) return;
    warning.remove();
    warning = null;
    letGo();
    notify("Your progress is stored again.");
  } catch (error) {
    console.error(error);
    attempt = window.setTimeout(() => keep(core), TRY_AGAIN);
    if (warning?.isConnected) return;
    warning = notify(
      "Your latest progress could not be stored in this browser. Is there enough space left? Primer keeps trying, so leave the page open.",
      { lasting: true },
    );
    addEventListener("beforeunload", hold);
  }
}

/** Fetches the content of a package. @param {Primer} core @param {string} id */
async function load(core, id) {
  let content;
  try {
    content = await read(contents.get(id) ?? "");
  } catch (error) {
    if (!(error instanceof TypeError)) throw error;
    throw problem(
      "package",
      "This primer is not in your browser yet, and there is no connection to the internet.",
    );
  }
  core.addPackage(id, content);
}

/**
 * Carries out a command of the core. If it needs the content of a package that is not there yet, the
 * content is fetched and the command repeated.
 *
 * @param {string} command
 * @param {Record<string, unknown>} args
 * @param {(update: string) => void} [report]
 */
async function call(command, args, report) {
  const core = await ready;
  for (;;) {
    try {
      return JSON.parse(await core.call(command, JSON.stringify(args), report));
    } catch (error) {
      const known = asProblem(error);
      if (known.kind !== "not_loaded") throw known;
      await load(core, known.message);
    } finally {
      await keep(core);
    }
  }
}

/** The core reports problems as JSON. Everything else is a fault of the web app itself. @param {unknown} error */
function asProblem(error) {
  if (typeof error === "string") return JSON.parse(error);
  if (error && typeof error === "object" && "kind" in error) return error;
  console.error(error);
  return problem("other", "Something went wrong in Primer. Load the page again; your progress is stored.");
}

// What the page does itself -------------------------------------------------------------------------

/** Lets the learner choose a file. @param {string} [accept] @returns {Promise<File | null>} */
function chooseFile(accept) {
  document.getElementById("file-choice")?.remove();
  return new Promise((resolve) => {
    // Safari reports the choice only if the field is part of the page
    const input = /** @type {HTMLInputElement} */ (
      h("input", { type: "file", accept, id: "file-choice", hidden: true })
    );
    const finish = (/** @type {File | null} */ file) => {
      input.remove();
      resolve(file);
    };
    input.addEventListener("change", () => finish(input.files?.[0] ?? null));
    input.addEventListener("cancel", () => finish(null));
    document.body.append(input);
    input.click();
  });
}

/**
 * Gives a file to the learner. A phone or tablet asks where it should go, if the browser allows this for
 * the type of file. Otherwise it lands in the downloads.
 *
 * @param {string} name
 * @param {BlobPart} content
 * @param {string} type
 * @returns {Promise<string | null>} The name in the downloads.
 */
async function handOut(name, content, type) {
  const file = new File([content], name, { type });
  if (matchMedia("(pointer: coarse)").matches && navigator.canShare?.({ files: [file] })) {
    try {
      await navigator.share({ files: [file] });
      return null;
    } catch (error) {
      // The learner has closed the dialog
      if (error instanceof DOMException && error.name === "AbortError") return null;
      console.info(error);
    }
  }
  const address = URL.createObjectURL(file);
  const link = h("a", { href: address, download: name });
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(address), 60_000);
  return name;
}

/** Commands that the core does not know, because they concern the browser. @type {Record<string, (args: any) => any>} */
const OWN = {
  show_window: async () => {
    await ready;
  },
  take_notices: async () => [...notices.splice(0), ...(await call("take_notices", {}))],
  open_link: ({ address }) => void window.open(address, "_blank", "noopener,noreferrer"),

  /** Megabytes of R that this browser does not have yet. */
  r_to_load: async ({ packages }) => stillToLoad(packages),

  /** The file stays in this page. Its path is the one that the code sees. */
  choose_data_file: async () => {
    const file = await chooseFile();
    if (!file) return null;
    if (file.size > LARGEST_FILE) {
      throw problem("input", "Files of more than 200 MB are too large for R in the browser.");
    }
    const name = file.name.replace(/[^\p{L}\p{N}._ -]/gu, "_");
    return machine.addFile(name, new Uint8Array(await file.arrayBuffer()));
  },

  save_progress: async () => {
    const { name, content } = await call("progress_file", {});
    return handOut(name, content, "application/json");
  },
  load_progress: async () => {
    const file = await chooseFile(".json,application/json");
    return file && call("load_progress", { text: await file.text() });
  },
  delete_everything: async () => {
    await ready;
    machine.end();
    try {
      await store.clear();
    } catch (error) {
      console.error(error);
      throw problem(
        "other",
        "This browser did not delete your data. Try again, or delete the data of this website in the settings of the browser.",
      );
    }
    letGo();
    await caches.delete(STORE).catch(() => false);
    clearPlaces();
    location.replace(location.pathname);
  },

  save_practice: async ({ id }) => {
    const core = await ready;
    await call("open_practice", { id });
    let content;
    try {
      content = new Uint8Array(core.practiceCopy(id));
    } catch (error) {
      throw asProblem(error);
    }
    return handOut(`${id}-practice.zip`, content, "application/zip");
  },
};

/**
 * Calls a command, as `invoke` of Tauri does in the program.
 *
 * @param {string} command
 * @param {Record<string, any>} [args]
 * @returns {Promise<any>}
 */
export async function invoke(command, args = {}) {
  const { updates, ...rest } = args;
  const own = OWN[command];
  if (own) return own(rest);
  return call(
    command,
    rest,
    updates && ((/** @type {string} */ text) => updates.onmessage(JSON.parse(text))),
  );
}
