"""Finds passages whose wording deserves a second look.

    python check_style.py FOLDER

The script reads every text that the learner sees, comments in the code included, and lists dashes
used as punctuation, negative contrasts ("not X but Y"), long sentences and American spelling. Each
hit is a suggestion. A sentence that has to state what something is not, such as a warning, may stay,
and so may a name such as World Health Organization or a program that runs on a computer.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from primer_format import load_json, require_package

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
        r"programs?|pediatric|tumor|anemia|hemoglobin|leukemia|diarrhea|"
        r"(?!(?:re|down|over|under)?siz|priz|seiz)\w{3,}iz(?:e|es|ed|ing|ations?))\b",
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


def visible(page: str) -> str:
    """The words of an HTML page that the learner sees. Every line keeps its number."""

    def empty(found: re.Match) -> str:
        return "\n" * found.group().count("\n")

    def sentences(found: re.Match) -> str:
        # Texts inside a script are strings with a space; code words such as "color" have none
        strings = re.compile(r"""(["'`])((?:(?!\1).)* (?:(?!\1).)*)\1""")
        lines = found.group().split("\n")
        return "\n".join(" ".join(text for _, text in strings.findall(line)) for line in lines)

    page = re.sub(r"<style.*?</style>", empty, page, flags=re.DOTALL)
    page = re.sub(r"<script.*?</script>", sentences, page, flags=re.DOTALL)
    page = re.sub(r"""<[^>]*?(?:aria-label|title|alt)="([^"]*)"[^>]*>""", r" \1 ", page)
    return re.sub(r"<[^>]*>", empty, page)


def comments(code: str) -> str:
    """The comments of an R script. Every line keeps its number."""
    return "\n".join(line if line.lstrip().startswith("#") else "" for line in code.split("\n"))


def passages(folder: Path) -> list[tuple[str, str, bool]]:
    """All texts of the package with a readable position. The last entry says whether it is prose."""

    def source(name: str) -> str:
        return (folder / name).read_text(encoding="utf-8")

    def numbered(name: str, content: str, prose: bool) -> list[tuple[str, str, bool]]:
        return [(f"{name}:{number}", line, prose) for number, line in enumerate(content.split("\n"), 1)]

    found = []
    for name in ("explainer.md", "case.md", "practice/practice.Rmd", "tutor.md"):
        found += numbered(name, readable(source(name)), True)
    for name in (
        "package.json",
        "quiz.json",
        "practice/tasks.json",
        "practice/data.json",
        "claims.json",
    ):
        for place, text in texts_in(load_json(folder / name)):
            found.append((f"{name}{place}", readable(text), True))
    found += numbered("toy/index.html", visible(source("toy/index.html")), False)
    for name in ("toy/toy.R", "practice/practice.Rmd", "practice/solutions.R", "practice/second_route.R"):
        found += numbered(name, comments(source(name)), False)
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description="Find wording that deserves a second look.")
    parser.add_argument("folder", type=Path, help="package folder")
    options = parser.parse_args()
    require_package(options.folder)

    hits = 0
    for place, text, prose in passages(options.folder):
        found = [(name, match.group()) for name, rule in PATTERNS.items() for match in rule.finditer(text)]
        if PLACEHOLDER.search(text):
            found.append(("placeholder", "TODO"))
        if prose:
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
