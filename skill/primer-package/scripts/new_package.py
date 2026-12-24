"""Creates the folder of a new package from the templates.

    python new_package.py PACKAGES_FOLDER "Title of the concept" [--id short-id]

Every place that needs content is marked with TODO. The toy example works from the start and shows
how a page is built.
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
    parser.add_argument("title", help="title of the concept")
    parser.add_argument("--id", help="folder name, taken from the title if missing")
    options = parser.parse_args()
    if not options.title.strip() or "\n" in options.title:
        parser.error("the title has to be a single line")

    identifier = options.id or make_id(options.title)
    if not is_valid_id(identifier):
        parser.error(f"{identifier!r} is not a valid id: lower-case letters, digits, single hyphens")
    folder = options.packages / identifier
    if folder.exists():
        parser.error(f"{folder} exists already")

    shutil.copytree(TEMPLATE, folder)
    values = {
        "{{ID}}": identifier,
        "{{TITLE}}": options.title,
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
