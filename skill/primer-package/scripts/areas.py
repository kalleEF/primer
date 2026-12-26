"""Checks the areas and prints the roadmap.

    python areas.py PACKAGES_FOLDER

`areas.json` in this folder orders all topics by area. The application makes the roadmap and the cheat
sheets from it, so every package needs a topic there. The last section of `references/package-format.md`
explains the fields.

Exit code: 0 the file is in order, 1 there are problems.
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from collections.abc import Iterator
from pathlib import Path

from primer_format import is_valid_id, load_json, structure_problem

SCHEMA = {
    "next": [str],
    "areas": [
        {
            "id": str,
            "title": str,
            "description": str,
            "topics": [{"id": str, "title": str, "why": str, "core": bool}],
        }
    ],
}
LIMITS = {"title": 80, "description": 160, "why": 200}


def package_ids(folder: Path) -> list[str]:
    """Identifiers of all packages in the folder."""
    return sorted(path.parent.name for path in folder.glob("*/package.json"))


def problems(content: dict, packages: list[str]) -> Iterator[str]:
    """Everything that is wrong in `areas.json`."""
    if problem := structure_problem(content, SCHEMA):
        yield problem
        return
    areas = content["areas"]
    topics = [topic for area in areas for topic in area["topics"]]
    for entry in [*areas, *topics]:
        if not is_valid_id(entry["id"]):
            yield f'"{entry["id"]}" is not a valid id'
        for name, limit in LIMITS.items():
            if name in entry and not 0 < len(entry[name].strip()) <= limit:
                yield f"{entry['id']}: {name} needs 1 to {limit} characters"
    for entries in (areas, topics):
        counts = Counter(entry["id"] for entry in entries)
        yield from (f"{name} stands there {count} times" for name, count in counts.items() if count > 1)
    for area in areas:
        if not any(topic["core"] for topic in area["topics"]):
            yield f"{area['id']} has no core topic"
    known = {topic["id"] for topic in topics}
    yield from (f"The package {name} belongs to no area" for name in packages if name not in known)
    yield from (f"next names the unknown topic {name}" for name in content["next"] if name not in known)
    yield from (f"next names {name}, which has a package" for name in content["next"] if name in packages)


def state(folder: Path) -> str:
    """What the learner can do with a topic."""
    if not (folder / "package.json").exists():
        return "planned"
    return "ready" if (folder / "seal.json").exists() else "in preparation"


def data_of(folder: Path) -> list[str]:
    """Titles of the data files in the practice. They show from which countries the examples come."""
    path = folder / "practice" / "data.json"
    return [file["title"] for file in load_json(path)["files"]] if path.exists() else []


def main() -> int:
    parser = argparse.ArgumentParser(description="Check the areas and print the roadmap.")
    parser.add_argument("packages", type=Path, help="folder that holds the packages and areas.json")
    options = parser.parse_args()
    content = load_json(options.packages / "areas.json")
    if found := list(problems(content, package_ids(options.packages))):
        print(f"areas.json: {len(found)} problems")
        for problem in found:
            print(f"  {problem}")
        return 1

    titles = {}
    for area in content["areas"]:
        print(f"\n{area['title']} ({area['id']})")
        for topic in area["topics"]:
            titles[topic["id"]] = topic["title"]
            kind = "core" if topic["core"] else "beyond the core"
            folder = options.packages / topic["id"]
            print(f"  {topic['title']} ({topic['id']}): {state(folder)}, {kind}")
            for title in data_of(folder):
                print(f"      data: {title}")
    print("\nNext topics:")
    for number, name in enumerate(content["next"], start=1):
        print(f"  {number}. {titles[name]} ({name})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
