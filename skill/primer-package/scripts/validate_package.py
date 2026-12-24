"""Checks package folders: python validate_package.py [--draft] FOLDER [FOLDER ...]

With `--draft`, the independent review and the seal may still be missing.

Exit code: 0 every package is valid or only waits for an important text, 1 there are problems.
"""

import argparse
import sys
from pathlib import Path

from primer_format import DRAFT, LOCK_CODES, SEALED, load_json, require_package, validate

# Usual numbers in a package for one hour. Fewer leave gaps, more overload learner and reviewers.
USUAL = {"sources": range(8, 21), "claims": range(25, 61)}


def extent(folder: Path) -> str:
    """How many sources and statements the package has, with a remark if that is unusual."""
    parts = []
    for name, usual in USUAL.items():
        count = len(load_json(folder / f"{name}.json").get(name, []))
        remark = "" if count in usual else f" (usual are {usual.start} to {usual.stop - 1})"
        parts.append(f"{count} {'statements' if name == 'claims' else name}{remark}")
    return ", ".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser(description="Check Primer packages against the format.")
    parser.add_argument("folders", nargs="+", type=Path, help="package folders")
    parser.add_argument("--draft", action="store_true", help="skip the review and the seal")
    options = parser.parse_args()

    failed = False
    for folder in options.folders:
        require_package(folder)
        issues = validate(folder, DRAFT if options.draft else SEALED)
        locked = bool(issues) and all(issue.code in LOCK_CODES for issue in issues)
        if locked:
            state = f"closed, {len(issues)} important texts are missing"
        else:
            state = f"{len(issues)} problems" if issues else "valid"
        print(f"{folder}: {state}")
        for issue in issues:
            print(f"  {issue}")
        if locked or not issues:
            print(f"  {extent(folder)}")
        failed = failed or (bool(issues) and not locked)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
