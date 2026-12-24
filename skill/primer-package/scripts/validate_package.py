"""Checks package folders: python validate_package.py [--draft] FOLDER [FOLDER ...]

With `--draft`, the independent review and the seal may still be missing.
"""

import argparse
import sys
from pathlib import Path

from primer_format import DRAFT, LOCK_CODES, SEALED, validate


def main() -> int:
    parser = argparse.ArgumentParser(description="Check Primer packages against the format.")
    parser.add_argument("folders", nargs="+", type=Path, help="package folders")
    parser.add_argument("--draft", action="store_true", help="skip the review and the seal")
    options = parser.parse_args()

    failed = False
    for folder in options.folders:
        issues = validate(folder, DRAFT if options.draft else SEALED)
        locked = bool(issues) and all(issue.code in LOCK_CODES for issue in issues)
        if locked:
            state = f"locked, {len(issues)} important sources are missing"
        else:
            state = f"{len(issues)} problems" if issues else "valid"
        print(f"{folder}: {state}")
        for issue in issues:
            print(f"  {issue}")
        failed = failed or (bool(issues) and not locked)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
