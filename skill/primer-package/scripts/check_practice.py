"""Runs the R practice of a package.

    python check_practice.py FOLDER              run everything and compare all results
    python check_practice.py FOLDER --out DIR    also keep printed output, plots and the document

1. All worked steps run in order in an empty session. The step for own data runs in another one, because
   the learner takes this script along.
2. Each task runs in its own session: the worked steps before it, then its solution, twice, because a
   learner runs a chunk again and again. The checks of the task have to accept the results, and no
   typical error may count as right.
3. `second_route.R` runs alone and has to reach the same results.
4. The R lines of the cheat sheet run with the data of the practice, as `sheet_test.R` prepares them, and
   have to reach the values that the script expects.
5. RStudio's converter turns `practice.Rmd` into a page.

Exit code: 0 all checks passed, 1 a check failed or stayed open.
Needs Rscript with the packages of the practice; the last check needs rmarkdown and Pandoc.
"""

from __future__ import annotations

import argparse
import csv
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from practice_format import OWN_DATA, TASK, WORKED, Step, read_sections, read_worksheet
from primer_format import SHEET_TEST, load_json, read_sheet, require_package

# Runs numbered files in one session. Each file gets its own plots; the last one also the values that
# a check needs. Printed text goes to the screen. local() hides the variables of this script, so that
# the names in the practice are free.
SESSION_RUNNER = r"""
local({
  folder <- commandArgs(trailingOnly = TRUE)[1]
  files <- sort(list.files(folder, pattern = "\\.R$", full.names = TRUE))
  notes <- file(file.path(folder, "notes.txt"), open = "w", encoding = "UTF-8")
  # data.table stays silent after `:=` below this name, if nothing stands between it and R's own print
  source <- function(value) base::print(value)
  for (file in files) {
    name <- sub("\\.R$", "", basename(file))
    size <- as.numeric(readLines(file.path(folder, paste0(name, ".size"))))
    cat("\n#### ", name, "\n", sep = "")
    grDevices::png(
      file.path(folder, paste0(name, "-%02d.png")),
      width = size[1], height = size[2], units = "in", res = 150
    )
    problem <- tryCatch(
      withCallingHandlers(
        {
          for (part in as.list(parse(file, keep.source = FALSE, encoding = "UTF-8"))) {
            result <- withVisible(eval(part, envir = globalenv()))
            if (result$visible) source(result$value)
          }
          NULL
        },
        warning = function(condition) {
          writeLines(paste0(name, ": warning: ", conditionMessage(condition)), notes)
          invokeRestart("muffleWarning")
        }
      ),
      error = function(condition) paste0(name, ": error: ", conditionMessage(condition))
    )
    invisible(grDevices::dev.off())
    if (!is.null(problem)) {
      writeLines(problem, notes)
      break
    }
  }
  checks <- file.path(folder, "checks.txt")
  if (file.exists(checks)) {
    values <- vapply(readLines(checks, encoding = "UTF-8"), function(line) {
      tryCatch(
        {
          value <- eval(parse(text = line), envir = new.env(parent = globalenv()))
          if (is.numeric(value) && length(value) == 1L) format(value, digits = 17) else "not one number"
        },
        error = function(condition) paste("error:", conditionMessage(condition))
      )
    }, "", USE.NAMES = FALSE)
    writeLines(values, file.path(folder, "values.txt"))
  }
  close(notes)
})
"""

# Mark of a solution that runs for the second time in its session
REPEATED = "-again"

ROUTE_RUNNER = """
source("second_route.R", echo = FALSE, encoding = "UTF-8")
stopifnot(data.table::is.data.table(results), c("task", "check", "value") %in% names(results))
exported <- results[, .(task, check, value = format(as.numeric(value), digits = 17))]
data.table::fwrite(exported, commandArgs(trailingOnly = TRUE)[1])
"""


@dataclass
class Session:
    """Result of one R session."""

    printed: str = ""
    notes: list[str] = field(default_factory=list)
    values: list[str] = field(default_factory=list)


def rscript(arguments: list[str], folder: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["Rscript", "--vanilla", *arguments],
        cwd=folder,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=900,
        check=False,
    )


def run_session(practice: Path, steps: list[Step], checks: list[str], pictures: Path | None) -> Session:
    """Runs steps in an empty session that starts in a copy of the practice folder."""
    with tempfile.TemporaryDirectory() as workspace:
        folder, work = Path(workspace) / "steps", Path(workspace) / "practice"
        folder.mkdir()
        shutil.copytree(practice, work)
        for number, step in enumerate(steps, start=1):
            name = f"{number:02d}-{step.label}"
            (folder / f"{name}.R").write_text(step.code + "\n", encoding="utf-8")
            (folder / f"{name}.size").write_text(f"{step.width}\n{step.height}\n", encoding="utf-8")
        if checks:
            (folder / "checks.txt").write_text("\n".join(checks) + "\n", encoding="utf-8")
        runner = Path(workspace) / "runner.R"
        runner.write_text(SESSION_RUNNER, encoding="utf-8")
        run = rscript([str(runner), str(folder)], work)
        notes = folder / "notes.txt"
        values = folder / "values.txt"
        session = Session(
            printed=run.stdout,
            notes=notes.read_text(encoding="utf-8").splitlines() if notes.exists() else [],
            values=values.read_text(encoding="utf-8").splitlines() if values.exists() else [],
        )
        if run.returncode != 0:
            session.notes.append(f"R stopped: {run.stderr.strip()[-600:]}")
        if pictures:
            pictures.mkdir(parents=True, exist_ok=True)
            for picture in sorted(folder.glob("*.png")):
                if REPEATED not in picture.name:
                    shutil.copy(picture, pictures / picture.name)
        return session


def check_task(task: dict, values: list[str]) -> list[str]:
    """Compares the results of a solution with the checks of its task."""
    problems = []
    for check, value in zip(task["checks"], values, strict=False):
        place = f"{task['chunk']}, {check['label']}"
        try:
            close = abs(float(value) - check["expected"]) <= check["tolerance"]
        except ValueError:
            problems.append(f"{place}: the solution gives {value}")
            continue
        if not close:
            problems.append(f"{place}: the solution gives {value}, expected is {check['expected']}")
        problems += [
            f"{place}: the typical error {slip['value']} would count as right"
            for slip in check.get("slips", [])
            if abs(slip["value"] - check["expected"]) <= 2 * check["tolerance"]
        ]
    if len(values) != len(task["checks"]):
        problems.append(f"{task['chunk']}: the checks could not be calculated")
    return problems


def check_second_route(practice: Path, tasks: list[dict]) -> list[str]:
    """Runs the independent calculation and compares it with every expected value."""
    with tempfile.TemporaryDirectory() as workspace:
        work, output = Path(workspace) / "practice", Path(workspace) / "results.csv"
        shutil.copytree(practice, work)
        runner = Path(workspace) / "runner.R"
        runner.write_text(ROUTE_RUNNER, encoding="utf-8")
        run = rscript([str(runner), str(output)], work)
        if run.returncode != 0:
            return [f"The second route failed: {run.stderr.strip()[-600:]}"]
        with output.open(encoding="utf-8", newline="") as file:
            results = {(row["task"], row["check"]): float(row["value"]) for row in csv.DictReader(file)}
    problems = []
    for task in tasks:
        for check in task["checks"]:
            value = results.get((task["chunk"], check["label"]))
            if value is None:
                problems.append(f"The second route lacks {task['chunk']}, {check['label']}")
            elif abs(value - check["expected"]) > check["tolerance"]:
                problems.append(
                    f"{task['chunk']}, {check['label']}: the second route gives {value}, "
                    f"expected is {check['expected']}"
                )
    return problems


# Largest relative difference between a result of the cheat sheet and its expected value
SHEET_TOLERANCE = 1e-6


def check_sheet_lines(folder: Path) -> tuple[list[str], str]:
    """Runs the R lines of the cheat sheet between the two sections of `sheet_test.R`. Returns the
    problems and the printed output."""
    practice = folder / "practice"
    code = read_sheet((folder / "sheet.md").read_text(encoding="utf-8")).code
    test = dict(read_sections((practice / "sheet_test.R").read_text(encoding="utf-8")))
    if code is None or list(test) != SHEET_TEST:
        return ["The R lines of the cheat sheet or the sections of sheet_test.R are missing."], ""
    script = "\n".join([test["before"], code, test["after"], "print(results)"])
    checks = [
        "nrow(results)",
        "max(abs(results$value - results$expected) / pmax(1, abs(results$expected)))",
    ]
    session = run_session(practice, [Step("cheat-sheet", WORKED, script)], checks, None)
    problems = [f"Step {note}" for note in session.notes]
    if not problems:
        count, difference = session.values
        if not count.isdigit() or int(count) == 0:
            problems.append("The table results of sheet_test.R has no rows.")
        elif not is_close(difference):
            problems.append(f"The R lines of the cheat sheet miss an expected value: {difference}")
    return problems, session.printed


def is_close(difference: str) -> bool:
    """Whether the largest difference is a number within the tolerance."""
    try:
        return float(difference) <= SHEET_TOLERANCE
    except ValueError:
        return False


def check_document(practice: Path, out: Path | None) -> list[str]:
    """Converts the document as RStudio does."""
    with tempfile.TemporaryDirectory() as workspace:
        work = Path(workspace) / "practice"
        shutil.copytree(practice, work)
        code = (
            'ready <- requireNamespace("rmarkdown", quietly = TRUE) && rmarkdown::pandoc_available();'
            " if (!ready) quit(status = 3);"
            ' rmarkdown::render("practice.Rmd", output_file = "practice.html", quiet = TRUE)'
        )
        run = rscript(["-e", code], work)
        if run.returncode == 3:
            return ["rmarkdown or Pandoc is not installed, so the document was not converted."]
        if run.returncode != 0:
            return [f"The document cannot be converted: {run.stderr.strip()[-600:]}"]
        if out:
            shutil.copy(work / "practice.html", out / "practice.html")
    return []


def check_practice(folder: Path, out: Path | None) -> list[str]:
    """Runs all checks and returns the problems."""
    practice = folder / "practice"
    sheet = read_worksheet((practice / "practice.Rmd").read_text(encoding="utf-8"))
    tasks = load_json(practice / "tasks.json")["tasks"]
    solutions = dict(read_sections((practice / "solutions.R").read_text(encoding="utf-8")))
    if not shutil.which("Rscript"):
        return ["R is not installed, so the practice was not run."]
    if out:
        out.mkdir(parents=True, exist_ok=True)

    printed, problems = [], []
    for kind in (WORKED, OWN_DATA):
        session = run_session(practice, [step for step in sheet.steps if step.kind == kind], [], out)
        printed.append(session.printed)
        problems += [f"Step {note}" for note in session.notes]

    labels = [step.label for step in sheet.steps]
    for task in tasks:
        if task["chunk"] not in labels:
            problems.append(f"practice.Rmd has no chunk with the label {task['chunk']}")
            continue
        position = labels.index(task["chunk"])
        before = [step for step in sheet.steps[:position] if step.kind == WORKED]
        cell = sheet.steps[position]
        code = solutions.get(cell.label, "")
        solution, repeated = (
            Step(label, TASK, code, cell.width, cell.height) for label in (cell.label, cell.label + REPEATED)
        )
        checks = [check["value"] for check in task["checks"]]
        pictures = out / "tasks" if out else None
        session = run_session(practice, [*before, solution, repeated], checks, pictures)
        problems += [f"Solution {note}" for note in session.notes if cell.label in note]
        problems += check_task(task, session.values)
        sections = session.printed.split("\n#### ")[len(before) + 1 : len(before) + 2]
        printed += [f"\n#### {section}" for section in sections]
    problems += check_second_route(practice, tasks)
    found, lines = check_sheet_lines(folder)
    problems += found
    printed.append(lines)
    problems += check_document(practice, out)
    if out:
        (out / "printed.txt").write_text("\n".join(printed), encoding="utf-8", newline="\n")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the R practice of a Primer package.")
    parser.add_argument("folder", type=Path, help="package folder")
    parser.add_argument("--out", type=Path, metavar="DIR", help="keep printed output, plots and the document")
    options = parser.parse_args()
    require_package(options.folder)
    scripts = ("practice.Rmd", "tasks.json", "solutions.R", "second_route.R", "sheet_test.R")
    for name in ("sheet.md", *(f"practice/{script}" for script in scripts)):
        if not (options.folder / name).exists():
            parser.error(f"{name} is missing in {options.folder}")

    problems = check_practice(options.folder, options.out)
    if problems:
        print(f"{len(problems)} problems:")
        for problem in problems:
            print(f"  {problem}")
        return 1
    print("Every step runs, all solutions pass, and second route and cheat sheet agree.")
    if options.out:
        print(f"Read the output and look at the plots in {options.out}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
