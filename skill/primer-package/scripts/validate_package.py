"""Checks package folders: python validate_package.py [--no-seal] FOLDER [FOLDER ...]"""

import argparse
import sys
from pathlib import Path

from primer_format import validate


def main() -> int:
    parser = argparse.ArgumentParser(description="Check Primer packages against the format.")
    parser.add_argument("folders", nargs="+", type=Path, help="package folders")
    parser.add_argument("--no-seal", action="store_true", help="skip the checksums")
    options = parser.parse_args()

    failed = False
    for folder in options.folders:
        issues = validate(folder, with_seal=not options.no_seal)
        print(f"{folder}: {'valid' if not issues else f'{len(issues)} problems'}")
        for issue in issues:
            print(f"  {issue}")
        failed = failed or bool(issues)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
