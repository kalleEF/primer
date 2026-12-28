// @ts-check
/// <reference lib="webworker" />
/**
 * Keeps the web app in the browser, so that it opens at once and also without a connection.
 *
 * `site.json` on the server lists all files of a version with their checksums. The store has one version
 * in use. At each start of the page, the worker looks for another version on the server and fetches the
 * files that are new. Once all of them are there, the next start uses them, so that files of two versions
 * do not mix. R has its own store, which the page fills when a practice needs it.
 *
 * The store only helps. If it is full, broken or not allowed, everything comes from the server.
 */

const worker = /** @type {ServiceWorkerGlobalScope} */ (/** @type {unknown} */ (self));

const SITE = "primer-site";
const R = "primer-r";

/** The list of files on the server. */
const LIST = "site.json";

/** Files of R that never change under their name. */
const OF_R = /^r\/(\d[^/]*|packages)\//;

/** Under these names, the store keeps the list of the version in use and of the one for the next start. */
const IN_USE = "?in-use";
const NEXT = "?next";

/** Checksums by path. @typedef {Record<string, string>} Files */

/** Files of the version in use. @type {Files | null} */
let files = null;

/** The search for another version, while it lasts. @type {Promise<void> | null} */
let search = null;

/** @param {string} path */
const addressOf = (path) => new URL(path, worker.registration.scope).href;

/** Name under which the store keeps a version of a file. @param {string} path @param {string} checksum */
const keyOf = (path, checksum) => addressOf(`${encodeURI(path)}?${checksum}`);

/** @param {ArrayBuffer} content */
async function checksumOf(content) {
  const bytes = new Uint8Array(await crypto.subtle.digest("SHA-256", content));
  return [...bytes].map((byte) => byte.toString(16).padStart(2, "0")).join("");
}

/** Fetches a file, unless it is there already. @param {Cache} store @param {string} path @param {string} checksum */
async function fetchFile(store, path, checksum) {
  const key = keyOf(path, checksum);
  if (await store.match(key)) return;
  const reply = await fetch(addressOf(encodeURI(path)), { cache: "no-cache" });
  const content = await reply.clone().arrayBuffer();
  // Shortly after a release, a server can still hand out the earlier file. The next start tries again.
  if (!reply.ok || (await checksumOf(content)) !== checksum) throw new Error(`${path} is not up to date.`);
  // The browser has to ask for the file each time. Otherwise it takes scripts from its own memory for some
  // minutes, also after the change to another version.
  const type = reply.headers.get("Content-Type") ?? "application/octet-stream";
  const headers = { "Content-Type": type, "Cache-Control": "no-cache" };
  await store.put(key, new Response(content, { headers }));
}

/** Fetches the version of the server, unless it is in use already. */
async function fetchVersion() {
  const store = await caches.open(SITE);
  const reply = await fetch(addressOf(LIST), { cache: "no-cache" });
  if (!reply.ok) throw new Error(`The list of files has the state ${reply.status}.`);
  const list = await reply.text();
  const inUse = await store.match(addressOf(IN_USE));
  if (inUse && (await inUse.text()) === list) {
    await store.delete(addressOf(NEXT));
    return;
  }
  const wanted = Object.entries(/** @type {Files} */ (JSON.parse(list)));
  await Promise.all(wanted.map(([path, checksum]) => fetchFile(store, path, checksum)));
  await store.put(addressOf(inUse ? NEXT : IN_USE), new Response(list));
}

function lookForVersion() {
  search ??= fetchVersion().finally(() => {
    search = null;
  });
  return search;
}

/** Changes to the version for the next start, if there is one. */
async function renew() {
  const store = await caches.open(SITE);
  const next = await store.match(addressOf(NEXT));
  if (!next) return false;
  await store.put(addressOf(IN_USE), next);
  await store.delete(addressOf(NEXT));
  files = null;
  return true;
}

/** Files of the version in use. */
async function filesInUse() {
  if (!files) {
    const store = await caches.open(SITE);
    files = await (await store.match(addressOf(IN_USE)))?.json();
  }
  return files ?? {};
}

/** Removes everything that does not belong to the version in use. */
async function tidyUp() {
  const store = await caches.open(SITE);
  const inUse = Object.entries(await filesInUse()).map(([path, checksum]) => keyOf(path, checksum));
  const current = new Set([addressOf(IN_USE), ...inUse]);
  for (const request of await store.keys()) {
    if (!current.has(request.url)) await store.delete(request);
  }
}

/** Looks for a file in the store. @param {Request} request @param {string} path */
async function find(request, path) {
  const checksum = (await filesInUse())[path];
  if (checksum) return (await caches.open(SITE)).match(keyOf(path, checksum));
  if (OF_R.test(path)) return (await caches.open(R)).match(request.url);
  return undefined;
}

/**
 * What a server says about a file without sending it. R asks for the size of some files before it reads them.
 *
 * @param {Response} file
 */
async function headOf(file) {
  const { size, type } = await file.blob();
  return new Response(null, { headers: { "Content-Type": type, "Content-Length": String(size) } });
}

/** @param {FetchEvent} event @param {string} path */
async function answer(event, path) {
  const { request } = event;
  const known = await find(request, path).catch((error) => console.info(error));
  if (known) return request.method === "HEAD" ? headOf(known) : known;
  const reply = await fetch(request);
  // The page keeps most files of R itself, and marks its requests for them with "no-store"
  if (reply.ok && request.method === "GET" && OF_R.test(path) && request.cache !== "no-store") {
    const copy = reply.clone();
    const keep = async () => (await caches.open(R)).put(request.url, copy);
    event.waitUntil(keep().catch((error) => console.info(error)));
  }
  return reply;
}

/**
 * A start of the page: with the newest version that is complete, and then a look for the next one.
 *
 * @param {FetchEvent} event
 * @param {string} path
 */
async function begin(event, path) {
  let renewed = false;
  try {
    // A search that is still running needs its files, so everything stays as it is until it has ended
    renewed = search === null && (await renew());
  } catch (error) {
    console.info(error);
  }
  const reply = await answer(event, path);
  event.waitUntil(
    (async () => {
      if (renewed) await tidyUp();
      await lookForVersion();
    })().catch((error) => console.info(error)), // without a connection, the version in use is all there is
  );
  return reply;
}

worker.addEventListener("install", (event) => {
  event.waitUntil(lookForVersion().then(() => worker.skipWaiting()));
});

worker.addEventListener("activate", (event) => event.waitUntil(worker.clients.claim()));

// After a reload that passes all stores, the page has no worker and asks for it
worker.addEventListener("message", (event) => event.waitUntil(worker.clients.claim()));

worker.addEventListener("fetch", (event) => {
  const { request } = event;
  const { origin, pathname, href } = new URL(request.url);
  const { scope } = worker.registration;
  const reads = request.method === "GET" || request.method === "HEAD";
  if (!reads || origin !== worker.location.origin || !href.startsWith(scope)) return;
  const path = decodeURIComponent(pathname.slice(new URL(scope).pathname.length)) || "index.html";
  const starts = request.mode === "navigate" && path === "index.html";
  event.respondWith(starts ? begin(event, path) : answer(event, path));
});
