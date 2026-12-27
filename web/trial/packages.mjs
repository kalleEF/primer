// Fetches the R packages of the practices, with everything they need, from the repository of webR.
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const [, , target, ...wanted] = process.argv;
const place = "bin/emscripten/contrib/4.6";
const source = `https://repo.r-wasm.org/${place}`;
const BASE = new Set(
  "R base compiler datasets grDevices graphics grid methods parallel splines stats stats4 tcltk tools utils".split(" "),
);

const index = await (await fetch(`${source}/PACKAGES`)).text();
const entries = new Map();
for (const block of index.split(/\n\s*\n/)) {
  const fields = {};
  for (const line of block.replace(/\n[ \t]+/g, " ").split("\n")) {
    const at = line.indexOf(": ");
    if (at > 0) fields[line.slice(0, at)] = line.slice(at + 2).trim();
  }
  if (fields.Package) entries.set(fields.Package, { fields, block: block.trim() });
}
console.log(`${entries.size} packages in the repository`);

const chosen = new Map();
const visit = (name, asked) => {
  if (BASE.has(name) || chosen.has(name)) return;
  const entry = entries.get(name);
  if (!entry) {
    console.log(`MISSING: ${name}, needed by ${asked}`);
    return;
  }
  chosen.set(name, entry);
  for (const field of ["Depends", "Imports"]) {
    for (const part of (entry.fields[field] ?? "").split(",")) {
      const need = part.trim().split(/[\s(]/)[0];
      if (need) visit(need, name);
    }
  }
};
for (const name of wanted) visit(name, "a practice");

const folder = join(target, place);
mkdirSync(folder, { recursive: true });
let total = 0;
for (const [name, { fields }] of [...chosen].sort()) {
  const file = `${name}_${fields.Version}.tgz`;
  const reply = await fetch(`${source}/${file}`);
  if (!reply.ok) {
    console.log(`FAILED: ${file} ${reply.status}`);
    continue;
  }
  const content = Buffer.from(await reply.arrayBuffer());
  writeFileSync(join(folder, file), content);
  total += content.length;
  console.log(`${file} ${(content.length / 1024).toFixed(0)} KB ${fields.License ?? ""}`);
}
writeFileSync(
  join(folder, "PACKAGES"),
  `${[...chosen]
    .sort()
    .map(([, entry]) => entry.block)
    .join("\n\n")}\n`,
);
console.log(`${chosen.size} packages, ${(total / 1024 / 1024).toFixed(1)} MB`);
