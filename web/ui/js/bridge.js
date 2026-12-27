// @ts-check
/**
 * The way from the interface to the core in the web app. It takes the place of the file with the same
 * name in the program: the core runs as WebAssembly inside the page, the learner's files lie in the
 * storage of the browser, and R runs in a thread of the page.
 */

import init, { Primer } from "../core/primer.js";
import { notify } from "./app.js";
import { byId, h } from "./dom.js";
import { Machine, stillToLoad } from "./r.js";
import * as store from "./store.js";
import { claimTab, handedOver } from "./tab.js";

/** Largest file of the learner that R receives. The memory of a browser is limited. */
const LARGEST_FILE = 200_000_000;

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
    ),
  );
});

/** Brings the core to life with the learner's files and the list of packages. */
async function start() {
  await claimTab();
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
      "This browser does not let Primer store anything. Your progress will be lost when you close the page. A private window can be the reason.",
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

/** Whether the learner knows already that nothing can be stored. */
let told = false;

/** Brings the changes of the core into the storage. @param {Primer} core */
async function keep(core) {
  if (handedOver) return;
  try {
    await store.save(core.takeChanges());
  } catch (error) {
    console.error(error);
    if (told || notices.length > 0) return;
    told = true;
    notify("Your progress could not be stored in this browser. Is there enough space left?", {
      lasting: true,
    });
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
  return new Promise((resolve) => {
    const input = /** @type {HTMLInputElement} */ (h("input", { type: "file", accept }));
    input.addEventListener("change", () => resolve(input.files?.[0] ?? null));
    input.addEventListener("cancel", () => resolve(null));
    input.click();
  });
}

/** Saves content as a file of the learner. @param {string} name @param {BlobPart} content @param {string} type */
function download(name, content, type) {
  const address = URL.createObjectURL(new Blob([content], { type }));
  const link = h("a", { href: address, download: name });
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(address), 60_000);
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
    download(name, content, "application/json");
    return name;
  },
  load_progress: async () => {
    const file = await chooseFile(".json,application/json");
    return file && call("load_progress", { text: await file.text() });
  },
  delete_everything: async () => {
    const core = await ready;
    machine.end();
    core.takeChanges();
    await store.clear();
    await caches.delete("primer-r").catch(() => false);
    location.replace(location.pathname);
  },

  save_practice: async ({ id }) => {
    const core = await ready;
    await call("open_practice", { id });
    const name = `${id}-practice.zip`;
    try {
      download(name, new Uint8Array(core.practiceCopy(id)), "application/zip");
    } catch (error) {
      throw asProblem(error);
    }
    return name;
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
