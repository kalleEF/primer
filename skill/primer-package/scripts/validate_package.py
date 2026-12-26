"""Checks package folders: python validate_package.py [--draft] FOLDER [FOLDER ...]

With `--draft`, the independent review and the seal may still be missing.

For each valid package, the script also prints the number of sources and statements, important sources
that no statement cites, and the minutes of each part next to an estimate from its content. These are
remarks for the author.

Exit code: 0 every package is valid or only waits for an important text, 1 there are problems.
"""

import argparse
import re
import sys
from pathlib import Path

from primer_format import (
    DRAFT,
    LOCK_CODES,
    SEALED,
    TASK,
    WORKED,
    Document,
    has_open_step,
    load,
    load_json,
    require_package,
    validate,
)

# Usual numbers in a package for one hour. Fewer leave gaps, more overload learner and reviewers.
USUAL = {"sources": range(8, 21), "claims": range(25, 61)}

# Minutes for somebody who meets the topic for the first time. `verification.md` explains the numbers.
WORDS_PER_MINUTE = 150
CHECK = 1.5  # a question in the text, a table or a figure
EXPERIMENT = 3  # an experiment or a challenge of the toy example
QUESTION = {"choice": 1.5, "number": 2, "text": 3}
STEP, FILLED_TASK, OPEN_TASK = 3, 5, 10


def extent(folder: Path) -> str:
    """How many sources and statements the package has, with a remark if that is unusual."""
    parts = []
    for name, usual in USUAL.items():
        count = len(load_json(folder / f"{name}.json").get(name, []))
        remark = "" if count in usual else f" (usual are {usual.start} to {usual.stop - 1})"
        parts.append(f"{count} {'statements' if name == 'claims' else name}{remark}")
    return ", ".join(parts)


def unused_key_sources(folder: Path) -> list[str]:
    """Sources that are marked as important although no statement cites them."""
    claims = load_json(folder / "claims.json").get("claims", [])
    cited = {support["source"] for claim in claims for support in claim["support"]}
    sources = load_json(folder / "sources.json").get("sources", [])
    return [source["id"] for source in sources if source["key"] and source["id"] not in cited]


def estimated_minutes(folder: Path) -> dict[str, float]:
    """Minutes of each part, estimated from its content."""
    package, _ = load(folder)
    texts = package.texts

    def reading(document: Document, text: str) -> float:
        tables = len(re.findall(r"^\|[ :|-]+\|$", text, re.MULTILINE))
        extras = text.count(":::check") + tables + len(document.images)
        return document.words_main / WORDS_PER_MINUTE + CHECK * extras

    figure = texts["toy/index.html"]
    core = [entry for entry in package.data["quiz.json"]["questions"] if entry["set"] == "core"]
    tasks = [step for step in package.worksheet.steps if step.kind == TASK]
    steps = sum(step.kind == WORKED for step in package.worksheet.steps)
    return {
        "explainer": reading(package.explainer, texts["explainer.md"]),
        "toy": EXPERIMENT * len(re.findall(r"\b(?:after|solved):", figure)),
        "case": reading(package.case, texts["case.md"]),
        "quiz": sum(QUESTION[entry["type"]] for entry in core),
        "practice": STEP * steps
        + sum(OPEN_TASK if has_open_step(task.code) else FILLED_TASK for task in tasks)
        + CHECK * texts["practice/practice.Rmd"].count("::: check"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Check Primer packages against the format.")
    parser.add_argument("folders", nargs="+", type=Path, help="package folders")
    parser.add_argument("--draft", action="store_true", help="skip the review and the seal")
    options = parser.parse_args()

    failed = False
    for folder in options.folders:
        require_package(folder)
        issues = validate(folder, DRAFT if options.draft else SEALED)
        locked = bool(issues) and all(issue.code in LOCK_CODES for issue in issues)
        if locked:
            state = f"closed, {len(issues)} important texts are missing"
        else:
            state = f"{len(issues)} problems" if issues else "valid"
        print(f"{folder}: {state}")
        for issue in issues:
            print(f"  {issue}")
        if locked or not issues:
            print(f"  {extent(folder)}")
            if unused := unused_key_sources(folder):
                print(f"  Important sources that no statement cites: {', '.join(unused)}")
            stated = load_json(folder / "package.json")["minutes"]
            minutes = [
                f"{part} {stated[part]}" + (f" ({value:.0f})" if value else "")
                for part, value in estimated_minutes(folder).items()
            ]
            print(f"  Minutes, estimated ones in brackets: {', '.join(minutes)}")
        failed = failed or (bool(issues) and not locked)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
