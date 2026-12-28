"""Creates the folder of a new package from the templates.

    python new_package.py PACKAGES_FOLDER ID
    python new_package.py PACKAGES_FOLDER "Title of the concept" [--id short-id]

The first form takes a primer from the skill tree, with its title. The second one is for a folder without
a tree. Every place that needs content is marked with TODO. The toy example works from the start and
shows how a page is built.
"""

import argparse
import datetime
import html
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

from primer_format import FORMAT_VERSION, SKILL_VERSION, is_valid_id
from tree import Tree

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "package"


def make_id(title: str) -> str:
    """`Slope Index of Inequality` becomes `slope-index-of-inequality`."""
    text = unicodedata.normalize("NFKD", title.replace("ß", "ss")).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60].strip("-")


def for_file(value: str, suffix: str) -> str:
    """Brings a text into a form that does not break the file."""
    if suffix == ".json":
        return json.dumps(value, ensure_ascii=False)[1:-1]
    if suffix == ".html":
        return html.escape(value)
    return value.replace('"', "'").replace("\\", "/")  # header of the practice, comments in R


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a new Primer package from the templates.")
    parser.add_argument("packages", type=Path, help="folder that holds the packages")
    parser.add_argument("concept", help="identifier in the skill tree, or title of the concept")
    parser.add_argument("--id", help="folder name, taken from the title if missing")
    options = parser.parse_args()
    if not options.concept.strip() or "\n" in options.concept:
        parser.error("the title has to be a single line")

    planned = Tree(options.packages).primers if (options.packages / "tree.json").exists() else {}
    identifier = options.id or (options.concept if options.concept in planned else make_id(options.concept))
    if not is_valid_id(identifier):
        parser.error(f"{identifier!r} is not a valid id: lower-case letters, digits, single hyphens")
    if planned and identifier not in planned:
        parser.error(f"{identifier} has no place in tree.json. references/tree.md says how to find one.")
    title = planned[identifier]["title"] if identifier in planned else options.concept
    folder = options.packages / identifier
    if folder.exists():
        parser.error(f"{folder} exists already")

    shutil.copytree(TEMPLATE, folder)
    values = {
        "{{ID}}": identifier,
        "{{TITLE}}": title,
        "{{DATE}}": datetime.date.today().isoformat(),
    }
    for path in filter(Path.is_file, folder.rglob("*")):
        text = path.read_text(encoding="utf-8")
        for placeholder, value in values.items():
            text = text.replace(placeholder, for_file(value, path.suffix))
        path.write_text(text, encoding="utf-8", newline="\n")
    print(f"Created {folder} (skill {SKILL_VERSION}, package format {FORMAT_VERSION})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
