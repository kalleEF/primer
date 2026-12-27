// Builds the web app as a folder of static files:
//
//     node build.mjs [--core FILE] [--packages FOLDER] [--r-packages FOLDER] [--out FOLDER]
//
// The interface comes from app/ui, the core from app/crates/primer-web, the packages from packages/.
// What only the web app needs lies in ui/. With --core, the core is not compiled again. Without
// --r-packages, R knows only the packages that belong to it, which is enough to work on the interface.
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import {
  cpSync,
  existsSync,
  mkdirSync,
  readdirSync,
  readFileSync,
  rmSync,
  statSync,
  writeFileSync,
} from "node:fs";
import { dirname, join, relative, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";

const HERE = dirname(fileURLToPath(import.meta.url));
const APP = join(HERE, "..", "app");
const { values: options } = parseArgs({
  options: {
    core: { type: "string" },
    packages: { type: "string", default: join(HERE, "..", "packages") },
    "r-packages": { type: "string" },
    out: { type: "string", default: join(HERE, "site") },
  },
});
const SITE = options.out;
const PACKAGES = options.packages;

/** Files of webR that every start of R asks for. Whatever else R needs is fetched when it is used. */
const R_START = [
  "webr.js",
  "webr-worker.js",
  "R.js",
  "R.wasm",
  "libRblas.so",
  "libRlapack.so",
  "vfs/etc/fonts/fonts.conf",
  "vfs/usr/lib/R/share.js.metadata",
  "vfs/usr/lib/R/share.data.gz",
  "vfs/usr/lib/R/library/grDevices/libs.js.metadata",
  "vfs/usr/lib/R/library/grDevices/libs.data.gz",
  "vfs/usr/lib/R/library/parallel.js.metadata",
  "vfs/usr/lib/R/library/parallel.data.gz",
  "vfs/usr/lib/R/library/translations/DESCRIPTION",
  "vfs/usr/share/fonts/NotoSans-Regular.ttf",
  "vfs/usr/share/fonts/NotoSans-Bold.ttf",
  "vfs/usr/share/fonts/NotoSansMono-Bold.ttf",
];

/** All files of a folder with their paths, sorted. @param {string} folder @returns {string[]} */
function filesOf(folder) {
  return readdirSync(folder, { recursive: true, withFileTypes: true })
    .filter((entry) => entry.isFile())
    .map((entry) => relative(folder, join(entry.parentPath, entry.name)).split(sep).join("/"))
    .sort();
}

/** @param {string | Buffer} content */
const hash = (content) => createHash("sha256").update(content).digest("hex");

/** @param {string} path @param {string | Buffer} content */
function write(path, content) {
  const place = join(SITE, path);
  mkdirSync(dirname(place), { recursive: true });
  writeFileSync(place, content);
}

/** Tells GitHub about a problem that does not stop the build. @param {string} text */
const warn = (text) => console.log(`${process.env.GITHUB_ACTIONS ? "::warning::" : "Warning: "}${text}`);

// Interface ----------------------------------------------------------------------------------------

rmSync(SITE, { recursive: true, force: true });
// The bridge to the program is replaced by the one of the web app
for (const folder of [join(APP, "ui"), join(HERE, "ui")]) {
  cpSync(folder, SITE, { recursive: true, filter: (path) => !path.endsWith("jsconfig.json") });
}

// Core ---------------------------------------------------------------------------------------------

const TARGET = "wasm32-unknown-unknown";
if (!options.core) {
  const build = ["build", "--package", "primer-web", "--profile", "web", "--target", TARGET, "--locked"];
  execFileSync("cargo", build, { cwd: APP, stdio: "inherit" });
}
const compiled = options.core ?? join(APP, "target", TARGET, "web", "primer_web.wasm");
const lock = readFileSync(join(APP, "Cargo.lock"), "utf8");
const needed = /name = "wasm-bindgen"\nversion = "([^"]+)"/.exec(lock)?.[1];
const present = execFileSync("wasm-bindgen", ["--version"], {
  encoding: "utf8",
})
  .trim()
  .split(" ")[1];
if (needed !== present) {
  throw new Error(
    `The program wasm-bindgen has version ${present}, but the core needs ${needed}. Run: cargo install wasm-bindgen-cli --version ${needed} --locked`,
  );
}
const glue = ["--target", "web", "--no-typescript", "--remove-name-section", "--remove-producers-section"];
execFileSync("wasm-bindgen", [...glue, "--out-dir", join(SITE, "core"), "--out-name", "primer", compiled], {
  stdio: "inherit",
});
const glueFile = join(SITE, "core", "primer.js");
writeFileSync(glueFile, `// @ts-nocheck\n${readFileSync(glueFile, "utf8")}`);
const core = await import(glueFile);
core.initSync({ module: readFileSync(join(SITE, "core", "primer_bg.wasm")) });

// Packages -----------------------------------------------------------------------------------------

/** Scripts inside the toy examples. The rules of the page name them, and allow no other ones. @type {Set<string>} */
const scripts = new Set();

/** Packages that the practices ask for. @type {Set<string>} */
const wanted = new Set();

const listed = [];
for (const id of readdirSync(PACKAGES).sort()) {
  const folder = join(PACKAGES, id);
  if (!statSync(folder).isDirectory()) continue;
  /** @type {{ texts: Record<string, string>, pictures: Record<string, string> }} */
  const bundle = { texts: {}, pictures: {} };
  for (const name of filesOf(folder)) {
    const content = readFileSync(join(folder, name));
    if (name.endsWith(".png")) bundle.pictures[name] = content.toString("base64");
    else bundle.texts[name] = content.toString("utf8");
  }
  const text = JSON.stringify(bundle);
  let card;
  try {
    card = JSON.parse(core.card(id, text));
  } catch (problem) {
    warn(`${id} is not part of the web app, because it cannot be read: ${problem}`);
    continue;
  }
  if (card.release.state !== "open") {
    // A new version belongs on a branch until its release. Otherwise, a primer would disappear here.
    if (bundle.texts["seal.json"]) throw new Error(`${id} was released once, and this version is not.`);
    warn(`${id} is not part of the web app, because it is not released.`);
    continue;
  }
  const content = `packages/${id}/content.json`;
  write(content, text);
  const page = bundle.texts["toy/index.html"];
  write(`packages/${id}/toy/index.html`, page);
  for (const [, code] of page.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/gi)) {
    scripts.add(`'sha256-${createHash("sha256").update(code).digest("base64")}'`);
  }
  for (const name of filesOf(folder).filter((name) => name.startsWith("figures/"))) {
    cpSync(join(folder, name), join(SITE, "packages", id, name));
  }
  for (const name of JSON.parse(bundle.texts["practice/tasks.json"]).packages) wanted.add(name);
  listed.push({ id, card, content });
}
listed.sort((one, other) => one.card.title.toLowerCase().localeCompare(other.card.title.toLowerCase(), "en"));
const areas = JSON.parse(readFileSync(join(PACKAGES, "areas.json"), "utf8"));
write("library.json", JSON.stringify({ areas, packages: listed }));

// R ------------------------------------------------------------------------------------------------

const webr = join(HERE, "node_modules", "webr");
/** Each version of R has a folder of its own, so files of two versions never mix in a browser. */
const home = `${JSON.parse(readFileSync(join(webr, "package.json"), "utf8")).version}/`;
/** The page of webR itself, its tests and its other builds are of no use here. */
const LEFT_OUT = /^(repl|tests|webR)\/|\.(map|cjs|mjs|d\.ts)$/;
for (const name of filesOf(join(webr, "dist")).filter((name) => !LEFT_OUT.test(name))) {
  const target = join(SITE, "r", home, name);
  mkdirSync(dirname(target), { recursive: true });
  cpSync(join(webr, "dist", name), target);
}
/** @param {string} path */
function part(path) {
  const content = readFileSync(join(SITE, "r", path));
  return { path, size: content.length, hash: hash(content) };
}

/** @type {Record<string, { path: string, size: number, hash: string }[]>} */
const packages = {};
/** @type {Record<string, { version: string, licence: string, file: string, source: string, needs: string[] }>} */
let details = {};
let index = "";
if (options["r-packages"]) {
  cpSync(options["r-packages"], join(SITE, "r"), { recursive: true });
  index = readFileSync(join(SITE, "r", "packages", "PACKAGES"), "utf8");
  details = JSON.parse(readFileSync(join(options["r-packages"], "packages.json"), "utf8"));
  for (const [name, { needs }] of Object.entries(details)) {
    packages[name] = [name, ...needs].map((other) => part(`packages/${details[other].file}`));
  }
}
for (const name of wanted) {
  if (!(name in packages)) warn(`R in the web app lacks the package ${name}, which a practice needs.`);
}
const base = R_START.map((name) => part(home + name));
write("r/files.json", JSON.stringify({ home, base, index, packages }));

/** Free software under the GNU licence may only be passed on together with its source code. */
const rows = Object.entries(details).map(
  ([name, { version, licence, source }]) =>
    `<tr><td>${name}</td><td>${version}</td><td>${licence}</td><td><a href="sources/${source}">${source}</a></td></tr>`,
);
for (const name of ["GPL-2.0.txt", "GPL-3.0.txt", "LGPL-2.1.txt"]) {
  cpSync(join(HERE, "..", "LICENSES", name), join(SITE, "r", name));
}
cpSync(join(webr, "LICENSE.md"), join(SITE, "r", "webR-licence.txt"));
write(
  "r/index.html",
  readFileSync(join(HERE, "r.html"), "utf8")
    .replaceAll("WEBR_VERSION", home.slice(0, -1))
    .replace("<!-- PACKAGES -->", rows.join("\n        ")),
);

// Page ---------------------------------------------------------------------------------------------

/**
 * What the page may do. It loads nothing from other addresses, and no text of a package can run as a
 * script, except for the toy examples as they are now.
 */
const rules = [
  "default-src 'self'",
  `script-src 'self' 'wasm-unsafe-eval' ${[...scripts].sort().join(" ")}`,
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data: blob:",
  "object-src 'none'",
  "base-uri 'none'",
  "form-action 'none'",
].join("; ");
/** The page while it is loading. The interface takes its place. */
const loading = readFileSync(join(HERE, "loading.html"), "utf8");
let html = readFileSync(join(SITE, "index.html"), "utf8");
for (const [place, content] of [
  [
    "<title>Primer</title>",
    `<meta http-equiv="Content-Security-Policy" content="${rules}" />\n${readFileSync(join(HERE, "head.html"), "utf8")}`,
  ],
  ['<div id="page" class="sheet" tabindex="-1">', loading],
]) {
  if (!html.includes(place)) throw new Error(`index.html lacks ${place}`);
  html = html.replace(place, () => `${place}\n${content}`);
}
write("index.html", html);

// Offline ------------------------------------------------------------------------------------------

/** Everything except R belongs to the first visit. The service worker keeps it for the next ones. */
const files = Object.fromEntries(
  filesOf(SITE)
    .filter((name) => (!name.startsWith("r/") || name === "r/files.json") && name !== "sw.js")
    .map((name) => [name, hash(readFileSync(join(SITE, name)))]),
);
write("site.json", JSON.stringify(files, null, 1));

const size = (/** @type {string[]} */ names) =>
  (names.reduce((sum, name) => sum + statSync(join(SITE, name)).size, 0) / 1e6).toFixed(1);
const all = filesOf(SITE);
console.log(
  `${relative(process.cwd(), SITE) || SITE}: ${listed.length} packages; ${size(Object.keys(files))} MB for the first visit, ${size(all)} MB in ${all.length} files altogether`,
);
