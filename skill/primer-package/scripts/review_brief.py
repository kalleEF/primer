"""Prepares the independent review of a package.

    python review_brief.py FOLDER WORKFOLDER [--texts DIR] [--results DIR] [--wishes FILE]
                           [--packages DIR] [--zip]

The script creates WORKFOLDER/round-N with one folder for each reviewer: a brief, a copy of the package
without the records of the author, the quiz without and with its key, and a prepared report.

    --texts DIR     texts of the sources, for the method reviewer
    --results DIR   pictures and printed output of check_toy.py and check_practice.py
    --wishes FILE   what the learner has asked for in this package, as a short text. The wishes for all
                    packages stand in assets/review/standing-wishes.md, and every reviewer reads them.
    --packages DIR  folder with all packages, tree.json and terms.json, by default the folder around the
                    package. The reviewers learn from it where the primer stands in the skill tree, and
                    they receive the cheat sheets of its released neighbours.
    --zip           also pack each folder, for reviews in separate conversations

A reviewer who has approved the current content is left out. If little has changed since a reviewer in
the same role judged the complete package, the brief asks for the changes only; `--full` prevents that.
If the description of the learner has changed, the reviewer `learner` works through everything again,
because the question whether each part fits this reader is open again.
Everybody else judges the complete package. Each role finds its open findings with the answers of the
author.

While important texts are missing, only the reviewers `learner` and `teaching` are prepared. The method
reviewer compares every statement with its source and starts when the texts are there.
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import shutil
import sys
from collections import Counter
from collections.abc import Iterator
from pathlib import Path

from primer_format import (
    DRAFT,
    LOCK_CODES,
    RECORDS,
    REVIEWERS,
    content_checksum,
    load_json,
    read_files,
    read_json,
    require_package,
    save_json,
    validate,
)
from quiz_sheet import sheet
from review_report import form, rating_form, work_form
from tree import RELEASED, Tree, place, problems

BRIEFS = Path(__file__).resolve().parents[1] / "assets" / "review"
SMALL_CHANGE = 0.1  # added and removed words, as a share of all words, for a look at the changes only
SAME_STATEMENT = 0.4  # share of words that two versions of one statement have in common at least
DATA = "practice/data/"  # tables would hide a change in the texts, or look like one

ROLES = {
    "learner": "You work through the package exactly as the learner would and report what that is like.",
    "teaching": "You judge the teaching.",
    "method": "You check statements, numbers and code.",
}


# ------------------------------------------------------------------------------------------------
# Earlier rounds
# ------------------------------------------------------------------------------------------------


def collected_rounds(workfolder: Path) -> list[Path]:
    """Rounds whose reports are part of the package, in their order. Broken-off rounds do not count."""
    folders = [path for path in workfolder.glob("round-*") if (path / "round.json").exists()]
    finished = [path for path in folders if load_json(path / "round.json")["collected"]]
    return sorted(finished, key=lambda path: int(path.name[6:]))


def next_number(workfolder: Path) -> int:
    """The first number that no folder uses."""
    numbers = [int(path.name[6:]) for path in workfolder.glob("round-*") if path.name[6:].isdigit()]
    return max(numbers, default=0) + 1


def last_round(workfolder: Path, reviewer: str) -> Path | None:
    """The latest collected round in which this role has delivered a report."""
    rounds = [path for path in collected_rounds(workfolder) if (path / reviewer / "report.json").exists()]
    return rounds[-1] if rounds else None


def confirmed_statements(workfolder: Path, claims: list[dict]) -> dict[str, dict]:
    """Results for statements that an earlier round has found supported and that are still the same."""

    def content(claim: dict) -> list:
        return [claim.get(name) for name in ("text", "kind", "support", "basis", "note")]

    now = {claim["id"]: content(claim) for claim in claims}
    confirmed = {}
    for folder in collected_rounds(workfolder):
        report = folder / "method" / "report.json"
        if not report.exists():
            continue
        then = {
            claim["id"]: content(claim) for claim in load_json(folder / "content" / "claims.json")["claims"]
        }
        for entry in load_json(report).get("work", {}).get("statements", []):
            name = entry["id"]
            confirmed.pop(name, None)
            if entry["result"] == "supported" and name in now and then.get(name) == now[name]:
                confirmed[name] = entry
    return confirmed


# ------------------------------------------------------------------------------------------------
# Changes
# ------------------------------------------------------------------------------------------------


def text_of(path: Path) -> str:
    return path.read_bytes().decode("utf-8", errors="replace") if path.is_file() else ""


def changed_files(before: Path, after: Path) -> list[str]:
    """Files that differ between two copies of a package."""
    paths = [path for root in (before, after) for path in root.rglob("*") if path.is_file()]
    names = {path.relative_to(before if before in path.parents else after).as_posix() for path in paths}
    return sorted(name for name in names if text_of(before / name) != text_of(after / name))


def in_the_same_order(before: Path, after: Path) -> tuple[str, str, list[str]]:
    """Both versions of a file, and a note for each list whose order has changed. The entries of a JSON file
    stand in the order of the new version, so that a question that has only moved is no change."""
    old, new = text_of(before), text_of(after)
    if after.suffix != ".json" or not old or not new:
        return old, new, []
    first, second = read_json(old), read_json(new)
    notes = []
    for name, entries in second.items():
        earlier = first.get(name)
        if not (has_identifiers(entries) and has_identifiers(earlier)):
            continue
        place = {entry["id"]: position for position, entry in enumerate(entries)}
        kept = [entry["id"] for entry in earlier if entry["id"] in place]
        if kept != sorted(kept, key=place.__getitem__):
            notes.append(f"The order of {name} has changed. It is now {', '.join(place)}.")
            earlier.sort(key=lambda entry: place.get(entry["id"], len(place)))
    if notes:
        old, new = (json.dumps(version, indent=2, ensure_ascii=False) for version in (first, second))
    return old, new, notes


def has_identifiers(entries: object) -> bool:
    """Whether this is a list of entries with a name each, such as the questions of the quiz."""
    return isinstance(entries, list) and all(isinstance(entry, dict) and "id" in entry for entry in entries)


def difference(before: Path, after: Path, names: list[str]) -> str:
    """All changes in the usual notation: a minus marks the old line, a plus the new one."""
    lines: list[str] = []
    for name in names:
        if name.startswith(DATA):
            rows = [max(0, len(text_of(root / name).splitlines()) - 1) for root in (before, after)]
            lines.append(f"The data file {name} has changed: {rows[0]} rows before, {rows[1]} rows now.")
            continue
        old, new, notes = in_the_same_order(before / name, after / name)
        texts = [text.splitlines() for text in (old, new)]
        lines += [*notes, *difflib.unified_diff(*texts, f"before/{name}", f"after/{name}", lineterm="")]
    return "\n".join(lines) + "\n"


def words_of(path: Path) -> list[str]:
    return re.findall(r"\S+", text_of(path))


def words_in(package: Path) -> int:
    """Words of a package without the data of the practice. A long table makes every change look small."""
    data = package / "practice" / "data"
    files = (path for path in package.rglob("*") if path.is_file() and data not in path.parents)
    return sum(len(words_of(path)) for path in files)


def paragraphs_of(text: str) -> Counter[str]:
    return Counter(part.strip() for part in re.split(r"\n\s*\n", text) if part.strip())


def changed_words(before: Path, after: Path, names: list[str]) -> int:
    """How many words were added or removed, without the data of the practice. A paragraph or a question
    that has only moved does not count."""
    count = 0
    for name in (name for name in names if not name.startswith(DATA)):
        old_text, new_text, _ = in_the_same_order(before / name, after / name)
        first, second = paragraphs_of(old_text), paragraphs_of(new_text)
        old, new = (" ".join(part.elements()).split() for part in (first - second, second - first))
        blocks = difflib.SequenceMatcher(None, old, new, autojunk=False).get_matching_blocks()
        kept = sum(block.size for block in blocks)
        count += len(old) + len(new) - 2 * kept
    return count


# ------------------------------------------------------------------------------------------------
# Folder of a reviewer
# ------------------------------------------------------------------------------------------------


def section(name: str, **values: str) -> str:
    """A part of the brief with its values filled in."""
    text = (BRIEFS / f"{name}.md").read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace(f"{{{{{key.upper()}}}}}", value)
    return text


def read_tree(options: argparse.Namespace) -> Tree | None:
    """The skill tree around the package, if there is one."""
    packages = options.packages or options.folder.resolve().parent
    return Tree(packages) if (packages / "tree.json").exists() else None


def problems_of_the_place(tree: Tree, name: str) -> Iterator[str]:
    """What the reviewers would stumble over: the primer has no place, or its method has no term."""
    yield from problems(tree)
    if name not in tree.primers:
        yield f"{name} has no place in tree.json"
    elif name not in tree.homes:
        yield f"terms.json has no term with its home in {name}"


def surroundings(tree: Tree, name: str, target: Path) -> None:
    """Where the primer stands, and the cheat sheets of its released neighbours."""
    (target / "place.md").write_text("\n".join(place(tree, name)), encoding="utf-8", newline="\n")
    for neighbour in tree.neighbours(name):
        if tree.state(neighbour) != RELEASED:
            continue
        path = target / "neighbours" / f"{neighbour}.md"
        path.parent.mkdir(exist_ok=True)
        text = f"# {tree.primers[neighbour]['title']}\n\n{tree.packages[neighbour].text('sheet.md')}"
        path.write_text(text, encoding="utf-8", newline="\n")


def described_learner(package: Path) -> str:
    """For whom the package is written."""
    return load_json(package / "package.json")["learner"]["note"]


def reused_identifiers(before: Path, after: Path) -> Iterator[str]:
    """Statements whose identifier now stands for something else, with the files that cite it. Such a
    citation leads the learner to a wrong source, and no other check can see it."""
    old, new = (
        {claim["id"]: claim["text"] for claim in load_json(root / "claims.json")["claims"]}
        for root in (before, after)
    )
    for name in sorted(old.keys() & new.keys(), key=lambda name: int(name[1:])):
        words = [text.casefold().split() for text in (old[name], new[name])]
        if difflib.SequenceMatcher(None, *words, autojunk=False).ratio() < SAME_STATEMENT:
            files = [path for path in sorted(after.rglob("*")) if path.suffix in (".md", ".json", ".Rmd")]
            cited = [
                path.relative_to(after).as_posix()
                for path in files
                if path.name != "claims.json" and re.search(rf"\b{name}\b", text_of(path))
            ]
            yield f"{name} ({', '.join(cited) or 'not cited'})"


def open_findings(package: Path, reviewer: str) -> list[dict]:
    """The unsettled findings of a role, prepared for a decision."""
    path = package / "reviews.json"
    findings = load_json(path)["findings"] if path.exists() else []
    names = ("id", "artifact", "criterion", "severity", "finding", "reply", "resolution")
    return [
        {**{name: finding.get(name, "") for name in names}, "settled": None, "comment": ""}
        for finding in findings
        if finding["reviewer"] == reviewer and not finding["settled"]
    ]


def prepare(
    package: Path,
    round_: Path,
    reviewer: str,
    options: argparse.Namespace,
    missing: list[str],
    tree: Tree | None,
) -> list[str] | None:
    """Creates the folder of one reviewer. Returns the changed files if only these are to be judged, and
    `None` for the complete package."""
    target = round_ / reviewer
    files, _ = read_files(package)
    data = {name: read_json(content.decode("utf-8")) for name, content in files.items() if is_json(name)}
    shutil.copytree(round_ / "content", target / "package")
    (target / "quiz.md").write_text(sheet(package), encoding="utf-8", newline="\n")
    (target / "quiz-key.md").write_text(sheet(package, key=True), encoding="utf-8", newline="\n")
    if options.texts and reviewer == "method":
        shutil.copytree(options.texts, target / "sources")
    if options.results:
        shutil.copytree(options.results, target / "results")
    if tree:
        surroundings(tree, data["package.json"]["id"], target)

    findings = open_findings(package, reviewer)
    work, ratings = work_form(reviewer, data), rating_form(reviewer)
    task, context, only = section(reviewer), "", None
    if before := last_round(options.workfolder, reviewer):
        report = load_json(before / reviewer / "report.json")
        names = changed_files(before / "content", round_ / "content")
        text = difference(before / "content", round_ / "content", names)
        (target / "changes.diff").write_text(text, encoding="utf-8", newline="\n")
        changed = changed_words(before / "content", round_ / "content", names)
        few = changed <= SMALL_CHANGE * words_in(round_ / "content")
        if reviewer == "learner":
            few = few and described_learner(before / "content") == described_learner(package)
        if few and not options.full:
            statements = report["work"].get("statements", [])
            unread = [entry["id"] for entry in statements if entry["result"] == "not_opened"]
            only = names + [f"claims.json, {name}" for name in unread]
            work = {"changes": [{"file": name, "checked": "TODO what you checked"} for name in only]}
            ratings = with_new_criteria(report["ratings"], ratings)
            task = section("changes")
            if unread:
                task += section("unread", statements=", ".join(unread))
        else:
            save_json(target / "earlier-ratings.json", {"ratings": report["ratings"]})
            context += section("next-round")
            if reviewer == "method":
                confirmed = confirmed_statements(options.workfolder, data["claims.json"]["claims"])
                work["statements"] = [confirmed.get(entry["id"], entry) for entry in work["statements"]]
                context += section("confirmed", number=str(len(confirmed)))
    if findings:
        context += section("earlier-findings")
    if missing:
        context += section("missing-texts", texts="\n".join(f"- {text}" for text in missing))

    learner = data["package.json"]["learner"]
    wishes = section("standing-wishes")
    if options.wishes:
        special = options.wishes.read_text(encoding="utf-8").strip()
        wishes += f"\nFor this package, the learner has also asked for the following:\n\n{special}\n"
    brief = section(
        "common",
        title=data["package.json"]["title"],
        reviewer=reviewer,
        role=ROLES[reviewer],
        learner=learner["note"],
        wishes=f"\n{wishes}",
        context=context,
    )
    (target / "brief.md").write_text(brief + task, encoding="utf-8", newline="\n")
    save_json(target / "report.json", form(reviewer, content_checksum(files), work, ratings, findings))
    return only


def with_new_criteria(earlier: list[dict], form: list[dict]) -> list[dict]:
    """The ratings of an earlier round. Pairs of criterion and artifact that did not exist then stay open."""
    rated = {(entry["artifact"], entry["criterion"]): entry for entry in earlier}
    return [rated.get((entry["artifact"], entry["criterion"]), entry) for entry in form]


def is_json(name: str) -> bool:
    return name.endswith(".json") and name not in RECORDS


def waiting(package: Path, content: str) -> list[str]:
    """Reviewers who have not approved the current content."""
    path = package / "reviews.json"
    if not path.exists():
        return list(REVIEWERS)
    done = {
        reviewer["id"]
        for reviewer in load_json(path)["reviewers"]
        if reviewer["content"] == content and reviewer["approved"]
    }
    return [reviewer for reviewer in REVIEWERS if reviewer not in done]


# ------------------------------------------------------------------------------------------------
# Command
# ------------------------------------------------------------------------------------------------


def read_options() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prepare the independent review of a Primer package.")
    parser.add_argument("folder", type=Path, help="package folder")
    parser.add_argument("workfolder", type=Path, help="folder for the review, outside the package")
    parser.add_argument("--texts", type=Path, metavar="DIR", help="texts of the sources")
    parser.add_argument("--results", type=Path, metavar="DIR", help="pictures and output of your checks")
    parser.add_argument("--wishes", type=Path, metavar="FILE", help="what the learner has asked for")
    parser.add_argument("--packages", type=Path, metavar="DIR", help="folder with all packages")
    parser.add_argument("--full", action="store_true", help="judge everything, even after a small change")
    parser.add_argument("--zip", action="store_true", help="also pack the folder of each reviewer")
    options = parser.parse_args()
    require_package(options.folder)
    for folder in filter(None, (options.texts, options.results, options.packages)):
        if not folder.is_dir():
            parser.error(f"{folder} is no folder")
    if options.wishes and not options.wishes.is_file():
        parser.error(f"{options.wishes} does not exist")
    if options.workfolder.resolve().is_relative_to(options.folder.resolve()):
        parser.error("the work folder has to lie outside the package")
    return options


def main() -> int:
    options = read_options()
    issues = validate(options.folder, DRAFT)
    missing = [issue.message for issue in issues if issue.code in LOCK_CODES]
    tree = read_tree(options)
    misplaced = list(problems_of_the_place(tree, options.folder.resolve().name)) if tree else []
    if len(missing) < len(issues) or misplaced:
        print("The review starts when these problems are solved:")
        for issue in [*issues, *misplaced]:
            print(f"  {issue}")
        return 1
    reviews = options.folder / "reviews.json"
    findings = load_json(reviews)["findings"] if reviews.exists() else []
    if silent := [
        entry["id"] for entry in findings if not entry["settled"] and not entry["resolution"].strip()
    ]:
        print(f"Answer these findings in reviews.json first (field resolution): {', '.join(silent)}")
        return 1

    files, _ = read_files(options.folder)
    content = content_checksum(files)
    reviewers = waiting(options.folder, content)
    if missing:
        reviewers = [name for name in reviewers if name != "method"]
    if not reviewers:
        print("All reviewers have approved the current content." if not missing else "Waiting for texts:")
        print("\n".join(f"  {text}" for text in missing))
        return 0

    round_ = options.workfolder.resolve() / f"round-{next_number(options.workfolder)}"
    for name, data in files.items():
        if name not in RECORDS:
            path = round_ / "content" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    changes_only = {}
    for reviewer in reviewers:
        only = prepare(options.folder, round_, reviewer, options, missing, tree)
        if only is not None:
            changes_only[reviewer] = only
        if options.zip:
            shutil.make_archive(str(round_ / reviewer), "zip", round_, reviewer)
        extent = "complete package" if only is None else "answers to the open findings"
        if only:
            extent = f"changes in {', '.join(only)}"
        print(f"{reviewer} ({extent}): {round_ / reviewer / 'brief.md'}")
    earlier = collected_rounds(options.workfolder)
    if earlier and (changed := list(reused_identifiers(earlier[-1] / "content", round_ / "content"))):
        print("These statements say something else than in the last round. Is it still the same statement?")
        print("If not, give the new one a number of its own, because these files cite it:")
        print("\n".join(f"  {entry}" for entry in changed))
    save_json(
        round_ / "round.json",
        {"content": content, "reviewers": reviewers, "changes_only": changes_only, "collected": False},
    )
    if missing:
        print("Important texts are missing, so the method reviewer waits. This round shows early what has")
        print("to be improved, and every reviewer looks at the package again when the texts are there.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
