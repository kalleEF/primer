// @ts-check
/// <reference lib="webworker" />
/**
 * Keeps the web app in the browser, so that it opens at once and also without a connection.
 *
 * The build enters all files of the site with their checksums. A new version of the site has another
 * list, so the browser installs it beside the running one: unchanged files are taken from the store,
 * the others are fetched and compared with their checksum. The page changes to the new version at its
 * next start. Files of R have their own store, which the page fills when a practice needs them.
 */

const worker = /** @type {ServiceWorkerGlobalScope} */ (/** @type {unknown} */ (self));

/** Checksums by path. @type {Record<string, string>} */
const FILES = /* FILES */ {};

const SITE = "primer-site";
const R = "primer-r";

/** Name under which a version of a file is kept. @param {string} path */
const keyOf = (path) => new URL(`${path}?${FILES[path]}`, worker.registration.scope).href;

/** @param {ArrayBuffer} content */
async function checksum(content) {
  const bytes = new Uint8Array(await crypto.subtle.digest("SHA-256", content));
  return [...bytes].map((byte) => byte.toString(16).padStart(2, "0")).join("");
}

/** Fetches a file, unless this version is there already. @param {Cache} store @param {string} path */
async function fetchFile(store, path) {
  if (await store.match(keyOf(path))) return;
  const reply = await fetch(new URL(path, worker.registration.scope), { cache: "no-cache" });
  const content = await reply.clone().arrayBuffer();
  // Shortly after a release, a server can still hand out the earlier version. The browser tries again
  // at the next visit.
  if (!reply.ok || (await checksum(content)) !== FILES[path]) throw new Error(`${path} is not up to date.`);
  await store.put(keyOf(path), new Response(content, { headers: reply.headers }));
}

worker.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(SITE).then((store) => Promise.all(Object.keys(FILES).map((path) => fetchFile(store, path)))),
  );
});

/** Removes the files of earlier versions. */
async function tidyUp() {
  const current = new Set(Object.keys(FILES).map(keyOf));
  const store = await caches.open(SITE);
  for (const request of await store.keys()) {
    if (!current.has(request.url)) await store.delete(request);
  }
  await worker.clients.claim();
}

worker.addEventListener("activate", (event) => event.waitUntil(tidyUp()));

// The page asks for this at its start, before it has loaded anything else
worker.addEventListener("message", (event) => {
  if (event.data === "take-over") void worker.skipWaiting();
});

/** @param {Request} request @param {string} path */
async function answer(request, path) {
  if (path in FILES) {
    const store = await caches.open(SITE);
    return (await store.match(keyOf(path))) ?? fetch(request);
  }
  if (!path.startsWith("r/")) return fetch(request);
  const store = await caches.open(R);
  const known = await store.match(request.url);
  if (known) return known;
  const reply = await fetch(request);
  if (reply.ok) await store.put(request.url, reply.clone());
  return reply;
}

worker.addEventListener("fetch", (event) => {
  const { request } = event;
  const { origin, pathname, href } = new URL(request.url);
  const { scope } = worker.registration;
  if (request.method !== "GET" || origin !== worker.location.origin || !href.startsWith(scope)) return;
  const path = decodeURIComponent(pathname.slice(new URL(scope).pathname.length)) || "index.html";
  event.respondWith(answer(request, path));
});
