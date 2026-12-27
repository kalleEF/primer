// Runs all steps and solutions of the practices in the browser's R (under Node) and compares the results.
import { readFileSync } from "node:fs";
import { createServer } from "node:http";
import { join } from "node:path";
import { ChannelType, WebR } from "webr";

const [, , stepsFile, library, only] = process.argv;
const root = new URL("../../packages/", import.meta.url).pathname;

// The packages come from an address, as in the browser
const server = createServer((request, response) => {
  try {
    response.end(readFileSync(join(library, decodeURIComponent(request.url))));
  } catch {
    response.statusCode = 404;
    response.end();
  }
}).listen(0);
await new Promise((resolve) => server.on("listening", resolve));
const repository = `http://127.0.0.1:${server.address().port}`;

const RUN = `function(code) {
  problems <- character()
  text <- utils::capture.output({
    problem <- tryCatch(withCallingHandlers({
      for (part in as.list(parse(text = code, keep.source = FALSE))) {
        result <- withVisible(eval(part, envir = globalenv()))
        if (result$visible) print(result$value)
      }
      NULL
    }, warning = function(w) {
      problems <<- c(problems, paste("warning:", conditionMessage(w)))
      tryInvokeRestart("muffleWarning")
    }, message = function(m) tryInvokeRestart("muffleMessage")), error = function(e) paste("error:", conditionMessage(e)))
  })
  c(problems, problem)
}`;

let failures = 0;
for (const entry of JSON.parse(readFileSync(stepsFile, "utf8"))) {
  if (only && entry.package !== only) continue;
  console.log(`\n== ${entry.package}`);
  const started = performance.now();
  const webR = new WebR({ channelType: ChannelType.PostMessage, interactive: false });
  await webR.init();
  const ready = performance.now();
  const names = entry.needs.map((name) => `"${name}"`).join(",");
  await webR.evalRVoid(
    `options(width = 96); webr::install(c(${names}), repos = "${repository}", quiet = TRUE)`,
  );
  const installed = performance.now();
  await webR.evalRVoid(`
    dir.create("/home/web_user/practice/data", recursive = TRUE)
    setwd("/home/web_user/practice")
    options(device = function(...) {
      grDevices::png("/tmp/plot-%02d.png", width = 7, height = 4.3, units = "in", res = 192, type = "cairo")
    })`);
  for (const file of entry.files) {
    const content = readFileSync(join(root, entry.package, "practice", file));
    await webR.FS.writeFile(`/home/web_user/practice/${file}`, content);
  }
  console.log(`start ${Math.round(ready - started)} ms, packages ${Math.round(installed - ready)} ms`);

  for (const step of entry.steps) {
    const begin = performance.now();
    let notes = [];
    try {
      const reply = await webR.evalR(`(${RUN})(code)`, { env: { code: step.code } });
      notes = (await reply.toArray()).filter(Boolean);
      await webR.evalRVoid("grDevices::graphics.off()");
      for (const check of entry.checks[step.label] ?? []) {
        const value = await webR
          .evalRNumber(`as.numeric(${check.value})`)
          .catch((error) => Number.NaN + `${error}`.length * 0);
        if (!(Math.abs(value - check.expected) <= check.tolerance)) {
          notes.push(`CHECK ${check.label}: ${value}, expected ${check.expected}`);
        }
      }
    } catch (error) {
      notes.push(`FAILED ${error}`);
    }
    const time = String(Math.round(performance.now() - begin)).padStart(7);
    if (notes.some((note) => /^(error|CHECK|FAILED)/.test(note))) failures += 1;
    const remarks = notes.length > 0 ? `  ${notes.join(" | ").slice(0, 400)}` : "";
    console.log(`${time} ms  ${step.kind.padEnd(6)} ${step.label}${remarks}`);
  }
  const memory = await webR.evalRNumber("sum(gc()[, 6])").catch(() => Number.NaN);
  const whole = Math.round(process.memoryUsage().rss / 1024 / 1024);
  console.log(`largest memory of R: ${memory} MB, whole process ${whole} MB`);
  webR.close();
}
console.log(`\n${failures} steps with problems`);
process.exit(0);
