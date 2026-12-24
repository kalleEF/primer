"""Seals a finished package: python seal_package.py FOLDER

The script validates the package first and refuses to seal it if a rule is broken.
"""

import argparse
import datetime
import json
import sys
from pathlib import Path

from primer_format import checksums, read_files, validate


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and seal a Primer package.")
    parser.add_argument("folder", type=Path, help="package folder")
    parser.add_argument("--date", default=datetime.date.today().isoformat(), help="date of the seal")
    options = parser.parse_args()

    issues = validate(options.folder, with_seal=False)
    if issues:
        print(f"Not sealed. {len(issues)} problems:")
        for issue in issues:
            print(f"  {issue}")
        return 1

    files, _ = read_files(options.folder)
    seal = {
        "format": "primer-seal",
        "algorithm": "sha256",
        "sealed": options.date,
        "files": checksums(files),
    }
    text = json.dumps(seal, indent=2, ensure_ascii=False) + "\n"
    (options.folder / "seal.json").write_text(text, encoding="utf-8", newline="\n")

    remaining = validate(options.folder)
    if remaining:
        print("The seal does not match the files. This should not happen:")
        for issue in remaining:
            print(f"  {issue}")
        return 1
    print(f"Sealed {len(seal['files'])} files on {options.date}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
