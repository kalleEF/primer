// A small web server for the finished site: `node serve.mjs [folder] [port]`. The tests use it, too.
import { createReadStream, statSync } from "node:fs";
import { createServer } from "node:http";
import { extname, join, normalize, resolve } from "node:path";
import { fileURLToPath } from "node:url";

/** @type {Record<string, string>} */
const TYPES = {
  ".css": "text/css; charset=utf-8",
  ".gz": "application/gzip",
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".metadata": "application/json; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".png": "image/png",
  ".svg": "image/svg+xml",
  ".txt": "text/plain; charset=utf-8",
  ".wasm": "application/wasm",
  ".webmanifest": "application/manifest+json",
  ".woff2": "font/woff2",
};

/**
 * Serves a folder below `/primer/`, as GitHub Pages does.
 *
 * @param {string} folder
 * @param {number} [port] Any free one without it.
 * @param {(path: string) => void} [log] Hears of every request.
 */
export async function serve(folder, port = 0, log = () => {}) {
  const root = resolve(folder);
  const server = createServer((request, response) => {
    const path = decodeURIComponent(new URL(request.url ?? "/", "http://localhost").pathname);
    const name = path.replace(/^\/primer\//, "");
    log(name);
    const file = normalize(join(root, name.endsWith("/") || name === "" ? `${name}index.html` : name));
    try {
      if (name === path || !file.startsWith(root)) throw new Error("outside");
      const { size } = statSync(file);
      response.writeHead(200, {
        "Content-Type": TYPES[extname(file)] ?? "application/octet-stream",
        "Content-Length": size,
        "Cache-Control": "max-age=600",
      });
      createReadStream(file).pipe(response);
    } catch {
      response.writeHead(404).end("Not found");
    }
  });
  await new Promise((done) => server.listen(port, "127.0.0.1", () => done(null)));
  const address = /** @type {import("node:net").AddressInfo} */ (server.address());
  return { server, address: `http://localhost:${address.port}/primer/` };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const { address } = await serve(process.argv[2] ?? "site", Number(process.argv[3] ?? 8080));
  console.log(address);
}
