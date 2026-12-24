"""Checks the toy example of a package.

    python check_toy.py FOLDER                 numbers in the page and in R against the reference
    python check_toy.py FOLDER --shots DIR     also open the page and save pictures of it

The script calculates every case of `toy/reference.json` twice: with the model from
`toy/index.html` in Node, and with `toy/toy.R` in R. Both have to reproduce each value within the
tolerance. With `--shots` it opens the page under the same restrictions as the application, checks
its messages, plays through the experiments and looks for errors. A check whose program is missing
counts as open.

Exit code: 0 all requested checks passed, 1 a check failed or stayed open.
Needs Node and Rscript with data.table; pictures need the Python package playwright and Chrome.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MODEL = re.compile(r"<script\b[^>]*\bid\s*=\s*[\"']toy-model[\"'][^>]*>(.*?)</script>", re.DOTALL)

# Runs the model without access to files, network or the page. Each case is calculated twice from a
# frozen state, which reveals side effects and hidden randomness.
NODE_RUNNER = r"""
const vm = require("node:vm");
const input = JSON.parse(require("node:fs").readFileSync(0, "utf8"));
const area = vm.createContext({});
vm.runInContext(`"use strict";\n${input.model}`, area, { timeout: 5000 });
const freeze = "(value) => { for (const part of Object.values(value)) "
  + "if (part && typeof part === 'object') Object.freeze(part); return Object.freeze(value); }";
const run = vm.runInContext(
  `(text) => JSON.stringify(toyModel.compute((${freeze})({ ...toyModel.defaults, ...JSON.parse(text) })))`,
  area,
);
const results = input.states.map((state) => {
  const first = run(JSON.stringify(state));
  if (first !== run(JSON.stringify(state))) throw new Error("compute() is not repeatable");
  return JSON.parse(first);
});
console.log(JSON.stringify(results));
"""

# Runs the script of the package as it is and exports its result table
R_RUNNER = """
arguments <- commandArgs(trailingOnly = TRUE)
source(arguments[1], echo = FALSE)
stopifnot(data.table::is.data.table(results), c("case", "quantity", "value") %in% names(results))
exported <- results[, .(case, quantity, value = format(as.numeric(value), digits = 17))]
data.table::fwrite(exported, arguments[2])
"""

# Host page that behaves like the application: it frames the toy example and records its messages
HOST_PAGE = """<!doctype html><title>host</title>
<iframe id="toy" sandbox="allow-scripts" src="http://toy.test/"
  style="border:0;width:100%;height:600px"></iframe>
<script>
  window.received = [];
  addEventListener("message", (event) => {
    if (event.data?.source !== "primer-toy") return;
    window.received.push(event.data);
    if (event.data.type === "height") document.getElementById("toy").style.height = event.data.height + "px";
  });
</script>"""

# The same rules as in `app/src-tauri/src/protocol.rs`
PAGE_RULES = (
    "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; "
    "font-src data:; form-action 'none'; base-uri 'none'; sandbox allow-scripts"
)


def compare(expected: dict, values: dict, tolerance: float, where: str) -> list[str]:
    """Lists all reference values that are missing or differ."""
    problems = []
    for quantity, target in expected["values"].items():
        value = values.get(quantity)
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            problems.append(f"{where}, case {expected['case']}: {quantity} is missing")
        elif not abs(value - target) <= tolerance:
            problems.append(f"{where}, case {expected['case']}: {quantity} is {value}, reference {target}")
    return problems


def check_model(page: str, reference: dict) -> list[str]:
    """Runs the model of the page in Node."""
    found = MODEL.search(page)
    if not found:
        return ["The page has no script with the id toy-model."]
    if not shutil.which("node"):
        return ["Node is not installed, so the page model was not checked."]
    states = [case["state"] for case in reference["cases"]]
    run = subprocess.run(
        ["node", "-e", NODE_RUNNER],
        input=json.dumps({"model": found.group(1), "states": states}),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )
    if run.returncode != 0:
        return [f"The page model failed: {run.stderr.strip()[-600:]}"]
    problems = []
    for case, values in zip(reference["cases"], json.loads(run.stdout), strict=True):
        problems += compare(case, values, reference["tolerance"], "Page")
    return problems


def check_script(script: Path, reference: dict) -> list[str]:
    """Runs the R script in an empty folder."""
    if not shutil.which("Rscript"):
        return ["R is not installed, so the R script was not checked."]
    with tempfile.TemporaryDirectory() as workspace:
        runner, output = Path(workspace) / "runner.R", Path(workspace) / "results.csv"
        runner.write_text(R_RUNNER, encoding="utf-8")
        run = subprocess.run(
            ["Rscript", "--vanilla", str(runner), str(script.resolve()), str(output)],
            cwd=workspace,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=300,
            check=False,
        )
        if run.returncode != 0:
            return [f"The R script failed: {run.stderr.strip()[-600:]}"]
        results: dict[str, dict[str, float]] = {}
        with output.open(encoding="utf-8", newline="") as file:
            for row in csv.DictReader(file):
                results.setdefault(row["case"], {})[row["quantity"]] = float(row["value"])
    problems = []
    for case in reference["cases"]:
        problems += compare(case, results.get(case["case"], {}), reference["tolerance"], "R")
    return problems


def check_page(page: str, reference: dict, shots: Path) -> list[str]:
    """Opens the page as the application does and takes pictures in both themes."""
    try:
        from playwright.sync_api import Error, sync_playwright
    except ImportError:
        return ["The Python package playwright is not installed, so the page was not opened."]

    shots.mkdir(parents=True, exist_ok=True)
    problems: list[str] = []
    with sync_playwright() as playwright:
        chrome = shutil.which("google-chrome") or shutil.which("chromium")
        try:
            browser = playwright.chromium.launch()
        except Error:
            if not chrome:
                return ["No Chrome was found, so the page was not opened."]
            browser = playwright.chromium.launch(executable_path=chrome)

        for name, width in (("wide", 980), ("narrow", 480)):
            view = browser.new_page(viewport={"width": width, "height": 900})
            view.on("pageerror", lambda error: problems.append(f"Error in the page: {error}"))
            view.on(
                "console",
                lambda entry: problems.append(f"Console: {entry.text}") if entry.type == "error" else None,
            )
            view.route(
                "http://host.test/",
                lambda route: route.fulfill(body=HOST_PAGE, content_type="text/html"),
            )
            view.route(
                "http://toy.test/",
                lambda route: route.fulfill(
                    body=page,
                    content_type="text/html; charset=utf-8",
                    headers={"Content-Security-Policy": PAGE_RULES},
                ),
            )
            view.goto("http://host.test/")
            view.wait_for_timeout(500)
            for theme in ("light", "dark"):
                view.evaluate(
                    "(theme) => document.getElementById('toy').contentWindow"
                    ".postMessage({ source: 'primer', type: 'theme', theme }, '*')",
                    theme,
                )
                view.wait_for_timeout(300)
                view.screenshot(path=shots / f"{name}-{theme}.png", full_page=True)
            problems.extend(page_problems(view, reference, name))
            if name == "wide":
                problems.extend(play_experiments(view, shots))
            view.close()
        browser.close()
    return sorted(set(problems), key=problems.index)


def page_problems(view, reference: dict, name: str) -> list[str]:
    """Judges the messages and the layout of an opened page."""
    problems = []
    received = view.evaluate("window.received")
    states = [message for message in received if message.get("type") == "state"]
    heights = [message["height"] for message in received if message.get("type") == "height"]
    if not states or not isinstance(states[0].get("values"), dict):
        problems.append("The page does not report its state after loading.")
    if not heights:
        problems.append("The page does not report its height.")
    frame = next(frame for frame in view.frames if frame.url.startswith("http://toy.test"))
    size = frame.evaluate(
        "() => ({ wide: document.documentElement.scrollWidth, room: innerWidth,"
        " tall: document.body.offsetHeight })"
    )
    if size["wide"] > size["room"]:
        problems.append(f"At {name} size the page is {size['wide'] - size['room']} pixels too wide.")
    if heights and abs(heights[-1] - size["tall"]) > 80:
        problems.append(f"The page reports a height of {heights[-1]}, but its body has {size['tall']}.")
    unnamed = frame.evaluate(
        "() => [...document.querySelectorAll('button, input, select')].filter((control) =>"
        " !control.labels?.length && !control.getAttribute('aria-label')"
        " && !control.getAttribute('aria-labelledby') && !control.textContent.trim())"
        ".map((control) => control.outerHTML.slice(0, 80))"
    )
    problems += [f"Control without a name: {control}" for control in unnamed]
    return problems


def play_experiments(view, shots: Path) -> list[str]:
    """Works through the experiments of a page that follows the template.

    Numbers with three decimals in the texts have to appear in the table of values, which protects
    against explanations that no longer fit the model.
    """
    frame = next(frame for frame in view.frames if frame.url.startswith("http://toy.test"))
    tabs = frame.locator("[role=tab]")
    if tabs.count() < 2 or frame.locator("#outcome").count() == 0:
        return ["The page does not follow the template, so its experiments were not played."]

    def numbers(selector: str) -> set[str]:
        text = " ".join(frame.locator(selector).all_inner_texts())
        return set(re.findall(r"−?\d+\.\d{3}\b", text))

    problems = []
    for index in range(1, tabs.count()):
        tabs.nth(index).click()
        view.wait_for_timeout(800)
        shown = numbers("table.values")
        view.screenshot(path=shots / f"experiment-{index}-before.png", full_page=True)
        frame.locator(".choices input").first.check()
        frame.locator(".task .button.primary").click()
        view.wait_for_timeout(900)
        shown |= numbers("table.values")
        view.screenshot(path=shots / f"experiment-{index}-after.png", full_page=True)
        for number in sorted(numbers("#task, #outcome") - shown):
            problems.append(f"Experiment {index}: {number} is in the text, but not in the table.")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Check the toy example of a Primer package.")
    parser.add_argument("folder", type=Path, help="package folder")
    parser.add_argument("--shots", type=Path, help="open the page and save pictures in this folder")
    options = parser.parse_args()

    toy = options.folder / "toy"
    files = ("index.html", "toy.R", "reference.json")
    if missing := [name for name in files if not (toy / name).is_file()]:
        parser.error(f"missing in {toy}: {', '.join(missing)}")
    page = (toy / "index.html").read_text(encoding="utf-8")
    reference = json.loads((toy / "reference.json").read_text(encoding="utf-8"))
    values = sum(len(case["values"]) for case in reference["cases"])

    checks = {
        "page model": check_model(page, reference),
        "R script": check_script(toy / "toy.R", reference),
    }
    if options.shots:
        checks["opened page"] = check_page(page, reference, options.shots)

    print(f"{len(reference['cases'])} cases with {values} reference values")
    for name, problems in checks.items():
        print(f"{name}: {'passed' if not problems else f'{len(problems)} problems'}")
        for problem in problems:
            print(f"  {problem}")
    return int(any(checks.values()))


if __name__ == "__main__":
    sys.exit(main())
