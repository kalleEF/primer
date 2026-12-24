"""Takes the reports of the reviewers over into the package.

    python collect_reviews.py FOLDER WORKFOLDER/round-N

The script reads every `report.json` of the round, checks that it is complete, and writes
`reviews.json`. Ratings and verdicts of a reviewer replace the earlier ones. New findings are added at
the end, and only a reviewer can settle one. The script then lists what still prevents the release.

It can see that a report is complete, and it cannot see whether the reviewer has worked carefully. Read
the reports yourself before you use this script.

Exit code: 0 all reviewers have approved the package, 1 something is open.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from primer_format import (
    CRITERIA,
    DRAFT,
    LOCK_CODES,
    REVIEWERS,
    content_checksum,
    load_json,
    read_files,
    read_json,
    require_package,
    save_json,
    validate,
)
from review_report import problems, remarks


def read_report(path: Path) -> tuple[dict, str]:
    """The report, or the reason why it cannot be read."""
    try:
        report = read_json(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        return {}, f"report.json cannot be read: {error}"
    return (report, "") if isinstance(report, dict) else ({}, "report.json should contain an object")


def merge(reviews: dict, report: dict) -> None:
    """Replaces the judgement of a reviewer and adds new findings."""
    name = report["reviewer"]
    fields = ("independent", "completed", "content", "approach", "verdict", "approved")
    entry = {"id": name, **{field: report[field] for field in fields}}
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
            finding.pop("reply", None)
            if not decision["settled"]:
                finding["reply"] = decision["comment"].strip()
                finding["resolution"] = ""
    for finding in report["findings"]:
        reviews["findings"].append(
            {
                "id": f"F{len(reviews['findings']) + 1}",
                "reviewer": name,
                **{field: finding[field] for field in ("artifact", "criterion", "severity", "finding")},
                "resolution": "",
                "settled": False,
            }
        )


def line(finding: dict) -> str:
    """One finding for the screen."""
    text = finding["finding"]
    if reply := finding.get("reply"):
        text += f" Second look: {reply}"
    return f"{finding['id']} ({finding['reviewer']}, {finding['artifact']}, {finding['severity']}): {text}"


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
            found.append(f"{name}: not approved")
    for rating in reviews["ratings"]:
        if rating["rating"] < CRITERIA[rating["criterion"]].required:
            place = f"{rating['criterion']} of {rating['artifact']}"
            found.append(f"{place} is rated {rating['rating']}: {rating['reason']}")
    serious = [finding for finding in reviews["findings"] if finding["severity"] == "serious"]
    return found + [line(finding) for finding in serious if not finding["settled"]]


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect the reviews of a Primer package.")
    parser.add_argument("folder", type=Path, help="package folder")
    parser.add_argument("round", type=Path, help="folder of the round, for example work/round-1")
    options = parser.parse_args()
    require_package(options.folder)
    round_ = load_json(options.round / "round.json")
    if round_["collected"]:
        sys.exit("The reports of this round are already part of reviews.json.")

    files, _ = read_files(options.folder)
    content = content_checksum(files)
    if round_["content"] != content:
        print("The package has changed since the round started, so the reviewers judged another version.")
        print("Undo the change, collect the reports, and then change the package.")
        return 1
    names = [name for name in files if name.endswith(".json")]
    data = {name: read_json(files[name].decode("utf-8")) for name in names}
    path = options.folder / "reviews.json"
    reviews = data.get("reviews.json", {"reviewers": [], "ratings": [], "findings": []})

    reports, failed = [], False
    for name in round_["reviewers"]:
        known = [
            finding
            for finding in reviews["findings"]
            if finding["reviewer"] == name and not finding["settled"]
        ]
        report, reason = read_report(options.round / name / "report.json")
        only = round_["changes_only"].get(name, [])
        wrong = [reason] if reason else list(problems(report, name, content, known, data, only))
        if wrong:
            failed = True
            print(f"The report of the reviewer {name} cannot be used:")
            for text in wrong:
                print(f"  {text}")
        reports.append(report)
    if failed:
        print("Nothing was changed. Send each reviewer the messages about the report.")
        return 1

    for report in reports:
        merge(reviews, report)
    save_json(path, reviews)
    save_json(options.round / "round.json", {**round_, "collected": True})
    for report in reports:
        print(f"{report['reviewer']}: {report['verdict'].strip()}")
        for text in remarks(report, data):
            print(f"  {text}")

    found = obstacles(reviews, content)
    minor = [entry for entry in reviews["findings"] if entry["severity"] == "minor" and not entry["settled"]]
    if found:
        print(f"\n{len(found)} points prevent the release:")
    elif any(issue.code in LOCK_CODES for issue in validate(options.folder, DRAFT)):
        print("\nAll reviewers have approved the package. It still waits for the missing texts.")
    else:
        print("\nAll three reviewers have approved the package. It can be sealed.")
    for text in found:
        print(f"  {text}")
    if minor:
        print(f"\n{len(minor)} minor findings are open. They do not prevent the release:")
    for finding in minor:
        print(f"  {line(finding)}")
    if found:
        print("\nWrite your answer to each finding in reviews.json (field resolution), and prepare the next")
        print("round with review_brief.py.")
    return int(bool(found))


if __name__ == "__main__":
    sys.exit(main())
