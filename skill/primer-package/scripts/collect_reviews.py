"""Takes the reports of the reviewers over into the package.

    python collect_reviews.py FOLDER WORKFOLDER/round-N

The script reads every `report.json` of the round, checks that it is complete, and writes
`reviews.json`. Ratings and verdicts of a reviewer replace the earlier ones. New findings are added at
the end, and only a reviewer can settle one. The script then lists what still prevents the release.

Exit code: 0 all reviewers have approved the package, 1 something is open.
"""

from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path

from primer_format import (
    ARTIFACTS,
    CRITERIA,
    DRAFT,
    LOCK_CODES,
    REVIEWERS,
    content_checksum,
    read_files,
    validate,
)


def report_problems(report: dict, reviewer: str, content: str, open_findings: set[str]) -> list[str]:
    """Lists everything that is missing or wrong in a report."""
    problems = []
    if report.get("reviewer") != reviewer:
        problems.append(f"the report belongs to {report.get('reviewer')}")
    if report.get("content") != content:
        problems.append("the report is about another version of the package")
    if report.get("independent") is not True:
        problems.append("independent is not true, so another agent has to repeat this review")
    if not isinstance(report.get("approved"), bool):
        problems.append("approved has to be true or false")
    elif report["approved"] and (
        report.get("findings") or any(entry["settled"] is False for entry in report.get("earlier", []))
    ):
        problems.append("approved is true although findings are open")
    try:
        datetime.date.fromisoformat(report.get("completed", ""))
    except ValueError:
        problems.append("completed is not a date such as 2026-12-24")
    problems += [
        f"{name} is empty"
        for name in ("approach", "verdict")
        if not report.get(name, "").strip() or "TODO" in report[name]
    ]

    expected = {
        (artifact, name)
        for name, criterion in CRITERIA.items()
        if criterion.reviewer == reviewer
        for artifact in criterion.artifacts
    }
    rated = [(entry["artifact"], entry["criterion"]) for entry in report.get("ratings", [])]
    if set(rated) != expected or len(rated) != len(expected):
        problems.append("the ratings do not cover every criterion and artifact exactly once")
    for entry in report.get("ratings", []):
        place = f"{entry['criterion']} of {entry['artifact']}"
        if entry["rating"] not in (1, 2, 3, 4):
            problems.append(f"{place} has no rating from 1 to 4")
        if not entry["reason"].strip() or "TODO" in entry["reason"]:
            problems.append(f"{place} has no reason")

    answered = {entry["id"] for entry in report.get("earlier", []) if isinstance(entry["settled"], bool)}
    if missing := open_findings - answered:
        problems.append(f"no decision on earlier findings: {', '.join(sorted(missing))}")
    for number, entry in enumerate(report.get("findings", []), start=1):
        # An error can lie where the criterion is not rated, for example in the briefing of the tutor
        own = entry["criterion"] in CRITERIA and CRITERIA[entry["criterion"]].reviewer == reviewer
        if not own or entry["artifact"] not in ARTIFACTS:
            problems.append(f"finding {number} names no artifact or a criterion of another reviewer")
        if entry["severity"] not in ("serious", "minor") or "TODO" in entry["finding"]:
            problems.append(f"finding {number} is not complete")

    weak = {
        (entry["artifact"], entry["criterion"])
        for entry in report.get("ratings", [])
        if entry["rating"] in (1, 2, 3) and entry["rating"] < CRITERIA[entry["criterion"]].required
    }
    explained = {(entry["artifact"], entry["criterion"]) for entry in report.get("findings", [])} | {
        (entry["artifact"], entry["criterion"])
        for entry in report.get("earlier", [])
        if entry["settled"] is False
    }
    problems += [
        f"{criterion} of {artifact} is rated too low for a release, but no finding says why"
        for artifact, criterion in sorted(weak - explained)
    ]
    return problems


def merge(reviews: dict, report: dict) -> None:
    """Replaces the judgement of a reviewer and adds new findings."""
    name = report["reviewer"]
    entry = {
        "id": name,
        **{
            key: report[key]
            for key in ("independent", "completed", "content", "approach", "verdict", "approved")
        },
    }
    others = [reviewer for reviewer in reviews["reviewers"] if reviewer["id"] != name]
    reviews["reviewers"] = sorted([*others, entry], key=lambda reviewer: REVIEWERS.index(reviewer["id"]))
    kept = [rating for rating in reviews["ratings"] if CRITERIA[rating["criterion"]].reviewer != name]
    order = list(CRITERIA)
    reviews["ratings"] = sorted(
        [*kept, *report["ratings"]], key=lambda rating: order.index(rating["criterion"])
    )
    decisions = {entry["id"]: entry for entry in report["earlier"]}
    for finding in reviews["findings"]:
        if decision := decisions.get(finding["id"]):
            finding["settled"] = decision["settled"]
            if not decision["settled"]:
                finding["finding"] += f" Second look: {decision['comment'].strip()}"
                finding["resolution"] = ""
    for finding in report["findings"]:
        reviews["findings"].append(
            {
                "id": f"F{len(reviews['findings']) + 1}",
                "reviewer": name,
                **{key: finding[key] for key in ("artifact", "criterion", "severity", "finding")},
                "resolution": "",
                "settled": False,
            }
        )


def obstacles(reviews: dict, content: str) -> list[str]:
    """What still prevents the release."""
    found = []
    done = {reviewer["id"]: reviewer for reviewer in reviews["reviewers"]}
    for name in REVIEWERS:
        if name not in done:
            found.append(f"{name}: no report yet")
        elif done[name]["content"] != content:
            found.append(f"{name}: the content has changed since this review")
        elif not done[name]["approved"]:
            found.append(f"{name}: not approved. {done[name]['verdict']}")
    for rating in reviews["ratings"]:
        if rating["rating"] < CRITERIA[rating["criterion"]].required:
            place = f"{rating['criterion']} of {rating['artifact']}"
            found.append(f"{place} is rated {rating['rating']}: {rating['reason']}")
    for finding in reviews["findings"]:
        if not finding["settled"]:
            found.append(
                f"{finding['id']} ({finding['reviewer']}, {finding['artifact']}, {finding['severity']}): "
                f"{finding['finding']}"
            )
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect the reviews of a Primer package.")
    parser.add_argument("folder", type=Path, help="package folder")
    parser.add_argument("round", type=Path, help="folder of the round, for example work/round-1")
    options = parser.parse_args()

    files, _ = read_files(options.folder)
    content = content_checksum(files)
    path = options.folder / "reviews.json"
    reviews = {"reviewers": [], "ratings": [], "findings": []}
    if path.exists():
        reviews = json.loads(path.read_text(encoding="utf-8"))

    reports = [name for name in REVIEWERS if (options.round / name / "report.json").exists()]
    if not reports:
        parser.error(f"{options.round} contains no reports")
    failed = False
    for name in reports:
        report = json.loads((options.round / name / "report.json").read_text(encoding="utf-8"))
        open_findings = {
            finding["id"]
            for finding in reviews["findings"]
            if finding["reviewer"] == name and not finding["settled"]
        }
        if problems := report_problems(report, name, content, open_findings):
            failed = True
            print(f"The report of the reviewer {name} cannot be used:")
            for problem in problems:
                print(f"  {problem}")
        else:
            merge(reviews, report)
    if failed:
        print("Nothing was changed. Let the reviewers complete their reports.")
        return 1

    text = json.dumps(reviews, indent=2, ensure_ascii=False) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")
    found = obstacles(reviews, content)
    if not found:
        locked = any(issue.code in LOCK_CODES for issue in validate(options.folder, DRAFT))
        next_step = "It still waits for the missing texts." if locked else "It can be sealed."
        print(f"All three reviewers have approved the package. {next_step}")
        return 0
    print(f"{len(found)} points are open:")
    for text in found:
        print(f"  {text}")
    print("Solve them, write your answer to each finding in reviews.json (field resolution), and prepare")
    print("the next round with review_brief.py.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
