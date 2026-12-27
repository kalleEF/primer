// @ts-check
/**
 * The learner's files in the storage of the browser. The core works in memory; after each command, the
 * bridge brings the changes here. A change that cannot be stored waits for the next attempt.
 */

const DATABASE = "primer";
const FILES = "files";

/** @type {IDBDatabase | null} */
let database = null;

/** Whether the files were read. Before that, nothing may be stored, because it would replace them. */
let known = false;

/** Changes that are not stored yet. @type {Map<string, Uint8Array | null>} */
const waiting = new Map();

/** @template T @param {IDBRequest<T>} request @returns {Promise<T>} */
function result(request) {
  return new Promise((resolve, reject) => {
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
}

/** @param {IDBTransaction} transaction @returns {Promise<void>} */
function completed(transaction) {
  return new Promise((resolve, reject) => {
    transaction.oncomplete = () => resolve();
    transaction.onerror = () => reject(transaction.error);
    transaction.onabort = () => reject(transaction.error);
  });
}

async function connect() {
  const request = indexedDB.open(DATABASE, 1);
  request.onupgradeneeded = () => request.result.createObjectStore(FILES);
  const connection = await result(request);
  // The browser may end the connection at any time. The next access opens another one.
  connection.onclose = () => {
    database = null;
  };
  database = connection;
  return connection;
}

/** @param {IDBTransactionMode} mode */
async function begin(mode) {
  try {
    if (database) return database.transaction(FILES, mode);
  } catch (error) {
    console.info(error);
  }
  return (await connect()).transaction(FILES, mode);
}

/**
 * Opens the storage and reads all files.
 *
 * @returns {Promise<Map<string, Uint8Array>>}
 */
export async function open() {
  const files = (await begin("readonly")).objectStore(FILES);
  const [names, contents] = await Promise.all([result(files.getAllKeys()), result(files.getAll())]);
  known = true;
  return new Map(names.map((name, index) => [String(name), contents[index]]));
}

/**
 * Stores changed files, and those that could not be stored before. `null` stands for a file that no
 * longer exists.
 *
 * @param {Map<string, Uint8Array | null>} changes
 */
export async function save(changes) {
  if (!known) return;
  for (const [name, content] of changes) waiting.set(name, content);
  if (waiting.size === 0) return;
  const transaction = await begin("readwrite");
  const files = transaction.objectStore(FILES);
  const now = [...waiting];
  for (const [name, content] of now) {
    if (content === null) files.delete(name);
    else files.put(content, name);
  }
  await completed(transaction);
  // Meanwhile, a file can have changed once more
  for (const [name, content] of now) if (waiting.get(name) === content) waiting.delete(name);
}

/** Whether there are changes that could not be stored yet. */
export const isBehind = () => waiting.size > 0;

/** Deletes all files of the learner. Afterwards, this page stores nothing any more. */
export async function clear() {
  const before = known;
  known = false;
  try {
    const transaction = await begin("readwrite");
    transaction.objectStore(FILES).clear();
    await completed(transaction);
    waiting.clear();
  } catch (error) {
    // Everything is still there, so the page goes on as before
    known = before;
    throw error;
  }
}
