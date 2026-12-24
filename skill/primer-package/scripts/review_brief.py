"""Prepares the independent review of a package.

    python review_brief.py FOLDER WORKFOLDER [--texts DIR]

The script creates one folder for each reviewer in WORKFOLDER/round-N: a brief, a copy of the package
without the records of the author, the quiz without and with its key, and a prepared report. The
method reviewer also receives the texts of the sources from DIR.

From the second round on, each reviewer finds the earlier findings of the same role with the answers of
the author, and a list of all changes since then. A reviewer who has approved the current content is
left out.

While the package waits for important texts, a round shows early what has to be improved. The brief
names the missing texts, and a further round is needed when they have been read.
"""

from __future__ import annotations

import argparse
import difflib
import json
import shutil
import sys
from pathlib import Path

from primer_format import (
    CRITERIA,
    DRAFT,
    LOCK_CODES,
    RECORDS,
    REVIEWERS,
    content_checksum,
    read_files,
    validate,
)
from quiz_sheet import sheet

BRIEFS = Path(__file__).resolve().parents[1] / "assets" / "review"

ROLES = {
    "learner": "You work through the package exactly as the learner would and report what that is like.",
    "teaching": "You judge the teaching.",
    "method": "You check statements, numbers and code.",
}


def rounds(workfolder: Path) -> list[Path]:
    """Folders of all earlier rounds in their order."""
    folders = [path for path in workfolder.glob("round-*") if path.name[6:].isdigit()]
    return sorted(folders, key=lambda path: int(path.name[6:]))


def changes(before: Path, after: Path) -> str:
    """All changes between two copies of a package."""
    lines: list[str] = []
    names = {path.relative_to(root).as_posix() for root in (before, after) for path in root.rglob("*")}
    for name in sorted(names):
        old, new = before / name, after / name
        if old.is_dir() or new.is_dir():
            continue
        texts = []
        for path in (old, new):
            content = path.read_bytes() if path.exists() else b""
            texts.append(content.decode("utf-8", errors="replace").splitlines())
        lines += difflib.unified_diff(texts[0], texts[1], f"before/{name}", f"after/{name}", lineterm="")
    return "\n".join(lines) + "\n"


def last_report(earlier: list[Path], reviewer: str) -> tuple[Path, dict] | None:
    """The latest folder in which this role has delivered a report."""
    for folder in reversed(earlier):
        path = folder / reviewer / "report.json"
        if path.exists():
            return folder / reviewer, json.loads(path.read_text(encoding="utf-8"))
    return None


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def waiting_for(missing: list[str]) -> str:
    """Section of the brief about important texts that the author has not read yet."""
    if not missing:
        return ""
    section = (BRIEFS / "missing-texts.md").read_text(encoding="utf-8")
    return section.replace("{{TEXTS}}", "\n".join(f"- {text}" for text in missing))


def prepare(
    package: Path,
    target: Path,
    reviewer: str,
    texts: Path | None,
    earlier: list[Path],
    missing: list[str],
) -> None:
    """Creates the folder of one reviewer."""
    files, _ = read_files(package)
    for name, content in files.items():
        if name not in RECORDS:
            path = target / "package" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
    (target / "quiz.md").write_text(sheet(package), encoding="utf-8", newline="\n")
    (target / "quiz-key.md").write_text(sheet(package, key=True), encoding="utf-8", newline="\n")
    if texts and reviewer == "method":
        shutil.copytree(texts, target / "sources")

    reviews_file = package / "reviews.json"
    known = json.loads(reviews_file.read_text(encoding="utf-8")) if reviews_file.exists() else {}
    open_findings = [
        {
            **{name: finding[name] for name in ("id", "artifact", "criterion", "finding", "resolution")},
            "settled": None,
            "comment": "",
        }
        for finding in known.get("findings", [])
        if finding["reviewer"] == reviewer and not finding["settled"]
    ]
    before = last_report(earlier, reviewer)
    if before:
        folder, report = before
        write_json(target / "earlier-ratings.json", report["ratings"])
        difference = changes(folder / "package", target / "package")
        (target / "changes.diff").write_text(difference, encoding="utf-8", newline="\n")

    manifest = json.loads(files["package.json"].decode("utf-8"))
    learner = manifest["learner"]
    brief = (BRIEFS / "common.md").read_text(encoding="utf-8")
    for name, value in {
        "{{TITLE}}": manifest["title"],
        "{{REVIEWER}}": reviewer,
        "{{ROLE}}": ROLES[reviewer],
        "{{LEARNER}}": f"{learner['note']} Familiarity with the topic: {learner['level']}.",
        "{{MISSING}}": waiting_for(missing),
        "{{EARLIER}}": (BRIEFS / "next-round.md").read_text(encoding="utf-8") if before else "",
    }.items():
        brief = brief.replace(name, value)
    brief += (BRIEFS / f"{reviewer}.md").read_text(encoding="utf-8")
    (target / "brief.md").write_text(brief, encoding="utf-8", newline="\n")

    write_json(
        target / "report.json",
        {
            "reviewer": reviewer,
            "content": content_checksum(files),
            "completed": "TODO date as YYYY-MM-DD",
            "independent": None,
            "approach": "TODO what you did, with counts",
            "verdict": "TODO your judgement in two to five sentences",
            "approved": None,
            "ratings": [
                {"artifact": artifact, "criterion": name, "rating": None, "reason": "TODO evidence"}
                for name, criterion in CRITERIA.items()
                if criterion.reviewer == reviewer
                for artifact in criterion.artifacts
            ],
            "earlier": open_findings,
            "findings": [
                {
                    "artifact": "TODO explainer, toy, case, quiz, practice or package",
                    "criterion": "TODO one of your criteria",
                    "severity": "TODO serious or minor",
                    "finding": "TODO where, what, why it matters, what would solve it",
                }
            ],
        },
    )


def waiting(package: Path) -> list[str]:
    """Reviewers who have not approved the current content."""
    files, _ = read_files(package)
    content = content_checksum(files)
    if "reviews.json" not in files:
        return list(REVIEWERS)
    reviews = json.loads(files["reviews.json"].decode("utf-8"))
    done = {
        reviewer["id"]
        for reviewer in reviews["reviewers"]
        if reviewer["content"] == content and reviewer["approved"]
    }
    return [reviewer for reviewer in REVIEWERS if reviewer not in done]


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare the independent review of a Primer package.")
    parser.add_argument("folder", type=Path, help="package folder")
    parser.add_argument("workfolder", type=Path, help="folder for the review, outside the package")
    parser.add_argument("--texts", type=Path, help="folder with the texts of the sources")
    options = parser.parse_args()

    issues = validate(options.folder, DRAFT)
    missing = [issue.message for issue in issues if issue.code in LOCK_CODES]
    if len(missing) < len(issues):
        print("The package breaks rules of the format:")
        for issue in issues:
            print(f"  {issue}")
        print("The review starts when this is solved.")
        return 1
    if missing:
        print("Important texts are missing. This round shows early what has to be improved. The release")
        print("needs a further round after the texts have been read.")
    reviews_file = options.folder / "reviews.json"
    if reviews_file.exists():
        findings = json.loads(reviews_file.read_text(encoding="utf-8"))["findings"]
        silent = [
            entry["id"] for entry in findings if not entry["settled"] and not entry["resolution"].strip()
        ]
        if silent:
            print(f"Answer these findings in reviews.json first (field resolution): {', '.join(silent)}")
            return 1

    reviewers = waiting(options.folder)
    if not reviewers:
        print("All reviewers have approved the current content.")
        return 0
    earlier = rounds(options.workfolder)
    number = int(earlier[-1].name[6:]) + 1 if earlier else 1
    for reviewer in reviewers:
        target = (options.workfolder / f"round-{number}" / reviewer).resolve()
        prepare(options.folder, target, reviewer, options.texts, earlier, missing)
        print(f"{reviewer}: {target / 'brief.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
