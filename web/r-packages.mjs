// Fetches the R packages of all practices for the browser, with everything they need:
//
//     node r-packages.mjs [FOLDER]        r-packages without a name
//
// The compiled packages come from the project webR. Most of them are free software under the GNU
// licence, which obliges us to offer their source code beside them, so it comes along from CRAN.
//
//     packages/         compiled packages, and their list PACKAGES in the format of R
//     sources/          source code of the same versions
//     packages.json     for the build: version, licence, files, and the packages behind each one
import { mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const TARGET = process.argv[2] ?? join(HERE, "r-packages");
const PRIMERS = join(HERE, "..", "packages");

/** Version of R in webR, without its last number. Compiled packages fit only this one. */
const SERIES = "4.6";
const COMPILED = `https://repo.r-wasm.org/bin/emscripten/contrib/${SERIES}`;
const CRAN = "https://cran.r-project.org/src/contrib";

/** Packages that belong to R. */
const OF_R = new Set(
  "R base compiler datasets graphics grDevices grid methods parallel splines stats stats4 tcltk tools utils".split(
    " ",
  ),
);

/** Fetches a file, with patience for a server that does not answer at once. @param {string} address */
async function get(address) {
  for (let attempt = 1; ; attempt += 1) {
    try {
      const reply = await fetch(address);
      if (reply.ok) return Buffer.from(await reply.arrayBuffer());
      if (reply.status === 404) return null;
      throw new Error(`${address} has the state ${reply.status}.`);
    } catch (error) {
      if (attempt === 4) throw error;
      await new Promise((resolve) => setTimeout(resolve, 5000 * attempt));
    }
  }
}

/** Reads the list of a repository. @param {string} text @returns {Map<string, Record<string, string>>} */
function readList(text) {
  const entries = text.split(/\n\s*\n/).map((block) => {
    const lines = block.replace(/\n[ \t]+/g, " ").split("\n");
    return Object.fromEntries(
      lines.filter((line) => line.includes(": ")).map((line) => line.split(/: (.*)/, 2)),
    );
  });
  return new Map(entries.filter((entry) => entry.Package).map((entry) => [entry.Package, entry]));
}

/** Names in a field such as "R (>= 3.5), methods, zoo". @param {string | undefined} field */
const namesIn = (field) =>
  (field ?? "").split(",").flatMap((part) => part.trim().match(/^[\w.]+/)?.[0] ?? []);

const wanted = new Set(
  readdirSync(PRIMERS, { withFileTypes: true })
    .filter((entry) => entry.isDirectory())
    .flatMap(
      ({ name }) => JSON.parse(readFileSync(join(PRIMERS, name, "practice", "tasks.json"), "utf8")).packages,
    ),
);

const list = await get(`${COMPILED}/PACKAGES`);
if (!list) throw new Error(`There are no packages for R ${SERIES}.`);
const known = readList(list.toString("utf8"));

/**
 * Everything that a package needs while it works, without itself and without R.
 *
 * @param {string} name
 * @param {Set<string>} [found]
 */
function needsOf(name, found = new Set()) {
  const entry = known.get(name);
  for (const need of [...namesIn(entry?.Depends), ...namesIn(entry?.Imports)]) {
    if (OF_R.has(need) || found.has(need)) continue;
    found.add(need);
    needsOf(need, found);
  }
  return found;
}

rmSync(TARGET, { recursive: true, force: true });
for (const folder of ["packages", "sources"]) mkdirSync(join(TARGET, folder), { recursive: true });

const chosen = [...new Set([...wanted].flatMap((name) => [name, ...needsOf(name)]))].sort();
/** @type {Record<string, unknown>} */
const index = {};
const blocks = [];
let total = 0;
for (const name of chosen) {
  const entry = known.get(name);
  if (!entry) {
    // The practice then says that it runs only in the program
    console.log(`::warning::The R package ${name} does not exist for the browser.`);
    continue;
  }
  const version = entry.Version;
  const file = `${name}_${version}.tgz`;
  const source = `${name}_${version}.tar.gz`;
  const compiled = await get(`${COMPILED}/${file}`);
  const code = (await get(`${CRAN}/${source}`)) ?? (await get(`${CRAN}/Archive/${name}/${source}`));
  if (!compiled || !code)
    throw new Error(`${name} ${version} is not complete: ${compiled ? "source" : "package"}`);
  writeFileSync(join(TARGET, "packages", file), compiled);
  writeFileSync(join(TARGET, "sources", source), code);
  total += compiled.length;
  index[name] = {
    version,
    licence: entry.License ?? "see the source code",
    file,
    source,
    needs: [...needsOf(name)].filter((need) => known.has(need)).sort(),
  };
  const { Package, Version, Depends, Imports, License } = entry;
  const fields = Object.entries({ Package, Version, Depends, Imports, License }).filter(([, text]) => text);
  blocks.push(fields.map(([field, text]) => `${field}: ${text}`).join("\n"));
  console.log(
    `${file}  ${(compiled.length / 1024).toFixed(0)} KB, source ${(code.length / 1024).toFixed(0)} KB`,
  );
}
writeFileSync(join(TARGET, "packages", "PACKAGES"), `${blocks.join("\n\n")}\n`);
writeFileSync(join(TARGET, "packages.json"), JSON.stringify(index, null, 1));
console.log(`${Object.keys(index).length} packages, ${(total / 1e6).toFixed(1)} MB`);
