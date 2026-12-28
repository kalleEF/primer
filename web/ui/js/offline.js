// @ts-check
/**
 * The worker of this site from the view of the page. It answers from the storage of the browser, so that
 * Primer opens without a connection, and so that R finds its files there.
 */

/**
 * Time that the worker gets to take over the page, in milliseconds: while it still fetches the site during
 * the first visit, and otherwise.
 */
const TAKE_OVER = { first: 120_000, later: 2000 };

/** The browser's answer to the request for a worker. @type {Promise<ServiceWorkerRegistration | null>} */
let registration = Promise.resolve(null);

/** Lets the browser keep the web app, so that it also opens without a connection. */
export function keepOffline() {
  registration = register();
}

async function register() {
  try {
    return (await navigator.serviceWorker?.register("sw.js")) ?? null;
  } catch (error) {
    // Private windows can refuse this. The web app then needs a connection each time.
    console.info(error);
    return null;
  }
}

/** Whether a worker answers this page, or can do so soon. */
export async function expectsWorker() {
  if (navigator.serviceWorker?.controller) return true;
  const { installing, waiting, active } = (await registration) ?? {};
  // After a reload that passes all stores, the page has no worker until it asks for it
  active?.postMessage("take over");
  return Boolean(installing ?? waiting ?? active);
}

/** Waits until a worker has taken over, and says whether it has. @returns {Promise<boolean>} */
export async function hasWorker() {
  const workers = navigator.serviceWorker;
  if (workers.controller) return true;
  const { installing, waiting } = (await registration) ?? {};
  const coming = installing ?? waiting;
  return new Promise((resolve) => {
    const answer = () => resolve(workers.controller !== null);
    workers.addEventListener("controllerchange", answer, { once: true });
    coming?.addEventListener("statechange", () => {
      if (coming.state === "redundant") answer();
    });
    setTimeout(answer, coming ? TAKE_OVER.first : TAKE_OVER.later);
  });
}
