"""Finds passages whose wording deserves a second look.

    python check_style.py FOLDER

The script reads every text that the learner sees and lists dashes used as punctuation, negative
contrasts ("not X but Y"), long sentences and American spelling. Each hit is a suggestion. A
sentence that has to state what something is not, such as a warning, may stay.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

LONGEST_SENTENCE = 35  # words

PATTERNS = {
    "dash as punctuation": re.compile(r"—| – "),
    "negative contrast": re.compile(
        r"\bnot (?:just|only|merely|simply)\b"
        r"|\b(?:is|are|was|were|does|do)(?:n't| not)\b[^.;:]{1,70}[,;] (?:but|it|they)\b"
        r"|\bnot [^.;:,]{1,50},? but\b|\brather than\b|\binstead of\b",
        re.IGNORECASE,
    ),
    "American spelling": re.compile(
        r"\b(?:color|behavior|center|favor|labor|neighbor|fiber|liter|meter|defense|judgment|"
        r"model(?:ed|ing)|label(?:ed|ing)|travel(?:ed|ing)|cancel(?:ed|ing)|analyz\w+|gray|"
        r"utiliz\w+|summariz\w+|generaliz\w+|standardiz\w+|normaliz\w+)\b",
        re.IGNORECASE,
    ),
}
PLACEHOLDER = re.compile(r"\bTODO\b")


def readable(text: str) -> str:
    """Drops code, formulas, links and the notation for supported passages."""
    text = re.sub(r"```.*?```", lambda found: "\n" * found.group().count("\n"), text, flags=re.DOTALL)
    text = re.sub(r"`[^`]*`", "", text)
    text = re.sub(r"\$\$.*?\$\$", lambda found: "\n" * found.group().count("\n"), text, flags=re.DOTALL)
    text = re.sub(r"\$[^$\n]*\$", "X", text)
    text = re.sub(r"\]\([^)]*\)", "]", text)
    text = re.sub(r"\{#[^}]*\}|\]\{[^}]*\}", "", text)
    return text.replace("[", "").replace("]", "").replace("**", "").replace("*", "")


def texts_in(value: object, path: str = "") -> list[tuple[str, str]]:
    """Collects all strings of a JSON file with their position."""
    if isinstance(value, str):
        return [(path, value)]
    if isinstance(value, dict):
        return [hit for key, part in value.items() for hit in texts_in(part, f"{path}.{key}")]
    if isinstance(value, list):
        return [
            hit
            for index, part in enumerate(value)
            for hit in texts_in(part, f"{path}[{part.get('id', index) if isinstance(part, dict) else index}]")
        ]
    return []


def passages(folder: Path) -> list[tuple[str, str]]:
    """All texts of the package with a readable position."""
    found = []
    for name in ("explainer.md", "case.md", "tutor.md"):
        content = readable((folder / name).read_text(encoding="utf-8"))
        found += [(f"{name}:{number}", line) for number, line in enumerate(content.split("\n"), 1)]
    for name in ("package.json", "quiz.json", "claims.json", "verification.json"):
        content = json.loads((folder / name).read_text(encoding="utf-8"))
        found += [(f"{name}{place}", readable(text)) for place, text in texts_in(content)]
    page = (folder / "toy" / "index.html").read_text(encoding="utf-8")
    found += [(f"toy/index.html:{number}", line) for number, line in enumerate(page.split("\n"), 1)]
    script = (folder / "toy" / "toy.R").read_text(encoding="utf-8")
    found += [(f"toy/toy.R:{number}", line) for number, line in enumerate(script.split("\n"), 1)]
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description="Find wording that deserves a second look.")
    parser.add_argument("folder", type=Path, help="package folder")
    options = parser.parse_args()

    hits = 0
    for place, text in passages(options.folder):
        found = [(name, match.group()) for name, rule in PATTERNS.items() for match in rule.finditer(text)]
        if PLACEHOLDER.search(text):
            found.append(("placeholder", "TODO"))
        if not place.startswith("toy/"):
            for sentence in re.split(r"(?<=[.!?])\s+", text):
                if len(sentence.split()) > LONGEST_SENTENCE:
                    found.append((f"{len(sentence.split())} words", sentence[:70] + "…"))
        for name, words in found:
            print(f"{place}  {name}: {words.strip()}")
            hits += 1
    print(f"{hits} suggestions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
