"""Seals a finished package: python seal_package.py FOLDER

The script validates the package and runs its calculations once more, because texts, numbers and code
change during the review. It refuses to seal a package that breaks a rule, waits for an important
source, lacks the independent review, or whose toy example or practice gives other results.

Needs Node, Rscript with the packages of the practice, and rmarkdown with Pandoc.
"""

import argparse
import datetime
import sys
from pathlib import Path

from check_practice import check_practice
from check_toy import check_calculations
from primer_format import REVIEWED, checksums, read_files, require_package, save_json, validate


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and seal a Primer package.")
    parser.add_argument("folder", type=Path, help="package folder")
    options = parser.parse_args()
    folder = options.folder
    require_package(folder)

    if issues := validate(folder, REVIEWED):
        print(f"Not sealed. {len(issues)} problems:")
        for issue in issues:
            print(f"  {issue}")
        return 1
    if problems := [*check_calculations(folder), *check_practice(folder, None)]:
        print("Not sealed. The calculations do not agree:")
        for problem in problems:
            print(f"  {problem}")
        return 1

    date = datetime.date.today().isoformat()
    files, _ = read_files(folder)
    seal = {"format": "primer-seal", "algorithm": "sha256", "sealed": date, "files": checksums(files)}
    save_json(folder / "seal.json", seal)
    if remaining := validate(folder):
        print("The seal does not match the files. This should not happen:")
        for issue in remaining:
            print(f"  {issue}")
        return 1
    print(f"Sealed {len(seal['files'])} files on {date}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
