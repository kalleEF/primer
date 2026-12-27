// @ts-check
/**
 * The learner's files in the storage of the browser. The core works in memory; after each command, the
 * bridge brings the changes here.
 */

const DATABASE = "primer";
const FILES = "files";

/** @type {IDBDatabase | null} */
let database = null;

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

/**
 * Opens the storage and reads all files.
 *
 * @returns {Promise<Map<string, Uint8Array>>}
 */
export async function open() {
  const request = indexedDB.open(DATABASE, 1);
  request.onupgradeneeded = () => request.result.createObjectStore(FILES);
  database = await result(request);
  const files = database.transaction(FILES).objectStore(FILES);
  const [names, contents] = await Promise.all([result(files.getAllKeys()), result(files.getAll())]);
  return new Map(names.map((name, index) => [String(name), contents[index]]));
}

/**
 * Stores changed files. `null` stands for a file that no longer exists.
 *
 * @param {Map<string, Uint8Array | null>} changes
 */
export async function save(changes) {
  if (changes.size === 0) return;
  if (!database) throw new Error("There is no storage.");
  const transaction = database.transaction(FILES, "readwrite");
  const files = transaction.objectStore(FILES);
  for (const [name, content] of changes) {
    if (content === null) files.delete(name);
    else files.put(content, name);
  }
  await completed(transaction);
}

/** Deletes all files of the learner. */
export async function clear() {
  if (!database) return;
  const transaction = database.transaction(FILES, "readwrite");
  transaction.objectStore(FILES).clear();
  await completed(transaction);
}
