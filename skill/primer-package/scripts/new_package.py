"""Creates the folder of a new package from the templates.

    python new_package.py PACKAGES_FOLDER "Title of the concept" [--id short-id]

Every place that needs content is marked with TODO. The toy example works from the start and shows
how a page is built.
"""

import argparse
import datetime
import re
import shutil
import sys
import unicodedata
from pathlib import Path

from primer_format import is_valid_id

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "package"


def make_id(title: str) -> str:
    """`Slope Index of Inequality` becomes `slope-index-of-inequality`."""
    text = unicodedata.normalize("NFKD", title.replace("ß", "ss")).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60].strip("-")


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a new Primer package from the templates.")
    parser.add_argument("packages", type=Path, help="folder that holds the packages")
    parser.add_argument("title", help="title of the concept")
    parser.add_argument("--id", help="folder name, taken from the title if missing")
    options = parser.parse_args()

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
            text = text.replace(placeholder, value)
        path.write_text(text, encoding="utf-8", newline="\n")
    print(f"Created {folder}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
