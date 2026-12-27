"""Checks the toy example of a package.

    python check_toy.py FOLDER                 numbers in the page and in R against the reference
    python check_toy.py FOLDER --shots DIR     also open the page and save pictures of it

The script calculates every case of `toy/reference.json` twice: with the model from
`toy/index.html` in Node, and with `toy/toy.R` in R. Both have to reproduce each value within the
tolerance. With `--shots` it opens the page under the same restrictions as the application, checks
its messages, plays through the experiments and the challenges, looks for errors, and prints the
marked answer of each experiment next to the values, so that you can compare them. A check whose
program is missing counts as open.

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

from primer_format import load_json, require_package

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

# Collects what the content part of the template shows: all states with their place, the rows that
# each experiment hides, and the challenges
PAGE_CONTENT = """() => {
  const start = toyModel.defaults;
  const views = EXPERIMENTS.flatMap((entry, index) => [entry.before, entry.after].flatMap((view) =>
    [view.now, view.other].filter(Boolean).map((state) => [`Experiment ${index + 1}`, state])));
  const examples = CHALLENGES.map((entry, index) => [`Challenge ${index + 1}`, entry.example]);
  const results = (view) => toyModel.compute({ ...start, ...view.now });
  return {
    states: [["Start", start], ...views, ...examples].map(([name, state]) => [name, { ...start, ...state }]),
    hidden: EXPERIMENTS.map((entry) => entry.hide ?? []),
    answers: EXPERIMENTS.map((entry) => ({
      question: entry.question,
      answer: entry.options[entry.correct],
      before: results(entry.before),
      after: results(entry.after),
    })),
    challenges: CHALLENGES.map((entry) => ({
      example: entry.example,
      solved_at_start: Boolean(entry.solved({ ...start }, toyModel.compute(start))),
    })),
  };
}"""


# Presses each visible button below the figure once. A button that changes a text of the state, such as
# who is counted, has to change it for both distributions. Otherwise the comparison shows wrong numbers.
ONE_SIDED = """() => {
  if (!view.other) return [];
  const texts = Object.keys(view.now).filter((key) => typeof view.now[key] === "string");
  const same = (key) => view.now[key] === view.other[key];
  const buttons = [...document.querySelectorAll("#tools button")].filter((button) => !button.hidden);
  return buttons.flatMap((button) => {
    const start = view;
    const agreed = texts.filter(same);
    const name = button.textContent;
    button.click();
    const broken = Boolean(view.other) && !agreed.every(same);
    view = start;
    refresh();
    return broken ? [name] : [];
  });
}"""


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
                problems.extend(play_experiments(view, reference, shots))
            else:
                problems.extend(narrow_problems(view))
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


def narrow_problems(view) -> list[str]:
    """Goes through all tabs at 320 pixels, the width that remains at a magnification of 400 per cent."""
    view.set_viewport_size({"width": 336, "height": 900})  # the host page has margins of 8 pixels
    frame = next(frame for frame in view.frames if frame.url.startswith("http://toy.test"))
    tabs = frame.locator("[role=tab]")
    problems = []
    for index in range(tabs.count()):
        tabs.nth(index).click()
        if frame.locator("#task .choices input").count():
            frame.locator("#task .choices input").first.check()
            frame.locator("#task .button.primary").click()
        view.wait_for_timeout(700)  # the figure moves for 600 milliseconds
        excess = frame.evaluate("document.documentElement.scrollWidth - innerWidth")
        if excess > 0:
            problems.append(f"At 320 pixels, tab {index + 1} is {excess} pixels too wide.")
    return problems


def play_experiments(view, reference: dict, shots: Path) -> list[str]:
    """Works through a page that follows the template: every experiment, then the challenges.

    The states on screen need a reference case, which protects against pictures that nobody has
    recalculated. Numbers with three decimals in the texts have to appear in the table of values or
    among the reference values, which protects against explanations that no longer fit the model.
    """
    frame = next(frame for frame in view.frames if frame.url.startswith("http://toy.test"))
    tabs = frame.locator("[role=tab]")
    if tabs.count() < 3 or not frame.evaluate("typeof CHALLENGES === 'object'"):
        return ["The page does not follow the template, so its experiments were not played."]

    problems = []
    content = frame.evaluate(PAGE_CONTENT)
    counts = len(content["answers"]), len(content["challenges"])
    if not (3 <= counts[0] <= 4 and 2 <= counts[1] <= 3):
        problems.append(f"Found {counts[0]} experiments and {counts[1]} challenges, needed: 3 to 4, 2 to 3.")
    for number, entry in enumerate(content["answers"], start=1):
        print(f"Experiment {number}: {entry['question']} {entry['answer']}")
        for name in ("before", "after"):
            values = ", ".join(f"{key} {value:.4g}" for key, value in entry[name].items())
            print(f"  {name}: {values}")
    recalculated = [case["state"] for case in reference["cases"]]
    for name, state in content["states"]:
        if state not in recalculated:
            problems.append(f"{name}: no case in reference.json has the state {json.dumps(state)}.")

    values = [value for case in reference["cases"] for value in case["values"].values()]
    known = {f"{abs(value):.3f}" for value in values}

    def numbers(selector: str) -> set[str]:
        text = " ".join(frame.locator(selector).all_inner_texts())
        return set(re.findall(r"\d+\.\d{3}\b", text))

    def picture(name: str) -> None:
        view.wait_for_timeout(900)  # the figure moves for 600 milliseconds
        view.screenshot(path=shots / f"{name}.png", full_page=True)

    last = tabs.count() - 1
    for index in range(1, last):
        tabs.nth(index).click()
        picture(f"experiment-{index}-before")
        shown = numbers("table.values")
        secrets = content["hidden"][index - 1]
        if frame.locator("table.values td", has_text=re.compile(r"^\?$")).count() != len(secrets):
            problems.append(f"Experiment {index}: the table does not hide {', '.join(secrets)}.")
        frame.locator(".choices input").first.check()
        frame.locator(".task .button.primary").click()
        if frame.evaluate("document.activeElement.id") != "outcome":
            problems.append(f"Experiment {index}: the explanation does not receive the focus.")
        picture(f"experiment-{index}-after")
        shown |= numbers("table.values")
        for number in sorted(numbers("#task") - shown - known):
            problems.append(f"Experiment {index}: {number} is in the text, but not in the table.")
        for name in frame.evaluate(ONE_SIDED):
            problems.append(f'Experiment {index}: "{name}" changes only one of the two states.')

    tabs.nth(last).click()
    picture("challenges-before")
    for index, challenge in enumerate(content["challenges"], start=1):
        if challenge["solved_at_start"]:
            problems.append(f"Challenge {index} is already solved by the starting values.")
        frame.evaluate("(state) => { change(state); rest(); }", challenge["example"])
        if frame.locator(".challenges li").nth(index - 1).get_attribute("class") != "solved":
            problems.append(f"Challenge {index} is not solved by its example.")
    picture("challenges-after")
    return problems


def check_dragging(page: str) -> list[str]:
    """A finger scrolls the page and loses its element, unless the drawing keeps hold of it."""
    draggable = re.search(r'\w\.addEventListener\(\s*"pointerdown"', page)
    needed = (r"setPointerCapture\(", r"touch-action:\s*none", r"pointerId\s*[!=]==", "pointercancel")
    if not draggable or all(re.search(part, page) for part in needed):
        return []
    return [
        "An element can be dragged, but not safely with a finger. The drawing needs touch-action, "
        "setPointerCapture, a check of the pointerId, and an answer to pointercancel, "
        "as references/toy-example.md describes."
    ]


def check_calculations(folder: Path) -> list[str]:
    """Compares the page model and the R script with the reference values."""
    toy = folder / "toy"
    reference = load_json(toy / "reference.json")
    page = (toy / "index.html").read_text(encoding="utf-8")
    return check_model(page, reference) + check_dragging(page) + check_script(toy / "toy.R", reference)


def main() -> int:
    parser = argparse.ArgumentParser(description="Check the toy example of a Primer package.")
    parser.add_argument("folder", type=Path, help="package folder")
    parser.add_argument("--shots", type=Path, help="open the page and save pictures in this folder")
    options = parser.parse_args()
    require_package(options.folder)

    toy = options.folder / "toy"
    files = ("index.html", "toy.R", "reference.json")
    if missing := [name for name in files if not (toy / name).is_file()]:
        parser.error(f"missing in {toy}: {', '.join(missing)}")
    page = (toy / "index.html").read_text(encoding="utf-8")
    reference = load_json(toy / "reference.json")
    values = sum(len(case["values"]) for case in reference["cases"])

    checks = {
        "page model": check_model(page, reference),
        "dragging": check_dragging(page),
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
