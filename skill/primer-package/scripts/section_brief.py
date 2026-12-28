"""Prepares the reading of a whole section of the skill tree.

    python section_brief.py PACKAGES_FOLDER SECTION WORKFOLDER

Every package is reviewed on its own. Whether the primers of a section form one course shows only when
somebody reads them together. The script creates WORKFOLDER/SECTION-N with a brief, the texts of the
released primers in the order of the tree, their cheat sheets side by side, the shared terms, and a
prepared report. `references/tree.md` says when a section is due and what follows from the report.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Iterator
from itertools import pairwise
from pathlib import Path

from primer_format import read_sheet
from quiz_sheet import sheet as quiz
from tree import RELEASED, Tree, problems, shared_language

BRIEF = Path(__file__).resolve().parents[1] / "assets" / "review" / "section.md"
COLUMNS = ("Question", "You need", "You get", "Another method")
REPORT = """# Report on the section "{title}"

## What I did

TODO: which primers you have read, and the five situations of step 5 with your choice for each

## From one primer to the next

{steps}

## Findings

| No. | Weight | Primer and place | What is wrong | Why it matters | What would solve it |
| :-- | :-- | :-- | :-- | :-- | :-- |
| 1 | TODO serious or minor | TODO | TODO | TODO | TODO |

## Verdict

TODO: do these primers form one course? Three to five sentences.
"""


def contents(tree: Tree, section: dict, names: list[str]) -> Iterator[str]:
    """The section with its primers in order, the shared terms and the conventions."""
    yield f"# {section['title']}\n"
    yield f"{section['question']}\n"
    for primer in section["primers"]:
        name = primer["id"]
        yield f"## {primer['title']} (`{name}`), {tree.state(name)}\n"
        yield f"{primer['why']}\n"
        foundations = [
            f"{tree.primers[entry]['title']} ({tree.state(entry)})" for entry in primer["builds_on"]
        ]
        yield f"Builds on: {', '.join(foundations) or 'basic knowledge only'}\n"
        if name in names:
            yield from (f"- {goal['text']}" for goal in tree.packages[name].manifest["goals"])
            yield ""
    around = {entry for name in names for entry in (name, *tree.below(name), *tree.neighbours(name))}
    yield from shared_language(tree, around, [section["id"]])


def side_by_side(tree: Tree, names: list[str]) -> Iterator[str]:
    """The first fields of all cheat sheets, as the application compares them."""
    yield "# Which method for which question?\n"
    for name in names:
        sheet = read_sheet(tree.packages[name].text("sheet.md"))
        yield f"## {tree.primers[name]['title']}\n"
        yield from (f"**{column}:** {sheet.section(column)}\n" for column in COLUMNS)


def primer_folder(tree: Tree, name: str, target: Path) -> None:
    """The texts of one primer, without the records of its author."""
    package = tree.packages[name]
    target.mkdir(parents=True)
    goals = [f"{goal['id']}: {goal['text']}" for goal in package.manifest["goals"]]
    known = [f"{entry['term']}: {entry['explanation']}" for entry in package.manifest["prerequisites"]]
    texts = {
        "goals.md": "\n".join(["# Goals\n", *goals, "\n# Prerequisites\n", *known]) + "\n",
        "quiz.md": quiz(package.folder, key=True),
        **{file: package.text(file) for file in ("explainer.md", "case.md", "sheet.md")},
    }
    for file, text in texts.items():
        (target / file).write_text(text, encoding="utf-8", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare the reading of a whole section.")
    parser.add_argument("packages", type=Path, help="folder that holds the packages and tree.json")
    parser.add_argument("section", help="identifier of the section")
    parser.add_argument("workfolder", type=Path, help="folder for the reading, outside the packages")
    options = parser.parse_args()
    tree = Tree(options.packages)
    if found := list(problems(tree)):
        print("Solve these problems of the skill tree first:")
        print("\n".join(f"  {problem}" for problem in found))
        return 1
    section = next((entry for entry in tree.sections if entry["id"] == options.section), None)
    if section is None:
        parser.error(f"{options.section} is no section of the tree")
    names = [primer["id"] for primer in section["primers"] if tree.state(primer["id"]) == RELEASED]
    if len(names) < 2:
        print(f"{options.section} has {len(names)} released primers. There is nothing to compare yet.")
        return 1

    earlier = len(list(options.workfolder.glob(f"{options.section}-*")))
    target = options.workfolder.resolve() / f"{options.section}-{earlier + 1}"
    for position, name in enumerate(names, start=1):
        primer_folder(tree, name, target / "primers" / f"{position}-{name}")
    titles = [tree.primers[name]["title"] for name in names]
    steps = [f"**From {first} to {second}:** TODO" for first, second in pairwise(titles)]
    brief = BRIEF.read_text(encoding="utf-8")
    for key in ("title", "question"):
        brief = brief.replace(f"{{{{{key.upper()}}}}}", section[key])
    files = {
        "brief.md": brief,
        "section.md": "\n".join(contents(tree, section, names)),
        "cheat-sheets.md": "\n".join(side_by_side(tree, names)),
        "report.md": REPORT.format(title=section["title"], steps="\n\n".join(steps)),
    }
    for file, text in files.items():
        (target / file).write_text(text, encoding="utf-8", newline="\n")
    print(f"Start one independent agent with this message:\n\nRead {target / 'brief.md'} and carry it out")
    print(
        "completely. Work only in this folder, and open no web page. Your result is the finished report.md."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
