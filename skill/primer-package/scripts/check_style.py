"""Finds passages whose wording deserves a second look.

    python check_style.py FOLDER
    python check_style.py FOLDER --texts WORK/texts    also look for passages copied from a source

The script reads every text that the learner sees, comments in the code included, and lists dashes
used as punctuation, negative contrasts ("not X but Y"), long sentences and American spelling. It also
lists places in the quiz and the practice that point to another part, because the learner may start
with either of them, and standard errors or limits that a script contains as finished numbers, because
the learner is supposed to calculate them. Typical errors with too few digits are listed as well: the
app would not recognise them, and the learner would not read the feedback. A motivation that is much
shorter or longer than 150 to 300 words is listed, too.

Each hit is a suggestion. A sentence that has to state what something is not, such as a warning, may
stay, and so may a name such as World Health Organization or a program that runs on a computer.

With `--texts`, the script compares the package with the texts of the sources and lists every passage
that shares several words in a row with one of them. Packages are public and written in own words, so
each of these passages is rewritten, unless it is a name, a title or a formula. The folder may contain
text files, web pages, articles as XML, and PDF files if pdftotext is installed.
"""

from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import sys
from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path

from primer_format import load_json, require_package

LONGEST_SENTENCE = 35  # words
MOTIVATION = (130, 330)  # words, with some room around the recommended 150 to 300
SHARED_WORDS = 8  # so many words in a row, the same as in a source, are reported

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
OTHER_PART = re.compile(
    r"\b(?:the|this) (?:explainer|toy example|real-world example|cheat sheet)\b", re.IGNORECASE
)
OUTSIDE_THE_QUIZ = re.compile(  # in addition, for questions
    r"\b(?:the|this) (?:package|practice|section on)\b|\bas (?:above|in the (?:text|practice|figure))\b",
    re.IGNORECASE,
)
FINISHED_NUMBER = re.compile(  # 1.96 is a factor for intervals and may stay
    r"\b(?:se|std_error|standard_errors?|lower|upper)\w* *(?:=|<-) *(?:c\()? *-?(?!1\.96)[0-9]*\.[0-9]+",
    re.IGNORECASE,
)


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
    for name in ("explainer.md", "case.md", "practice/practice.Rmd", "sheet.md", "tutor.md"):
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
    scripts = ("practice.Rmd", "solutions.R", "second_route.R", "sheet_test.R")
    for name in ("toy/toy.R", *(f"practice/{script}" for script in scripts)):
        found += numbered(name, comments(source(name)), False)
    return found


def dependent_places(folder: Path) -> Iterator[tuple[str, str]]:
    """Places in quiz and practice that point to another part. Somebody who starts there has to
    understand them without it."""
    practice = (folder / "practice" / "practice.Rmd").read_text(encoding="utf-8")
    for number, line in enumerate(practice.split("\n"), 1):
        yield from ((f"practice/practice.Rmd:{number}", hit.group()) for hit in OTHER_PART.finditer(line))
    fields = ("prompt", "hints", "options", "rubric")
    for question in load_json(folder / "quiz.json")["questions"]:
        shown = {name: question[name] for name in fields if name in question}
        for place, text in texts_in(shown, f"quiz.json.{question['id']}"):
            for rule in (OTHER_PART, OUTSIDE_THE_QUIZ):
                yield from ((place, found.group()) for found in rule.finditer(text))


def finished_numbers(folder: Path) -> Iterator[tuple[str, str]]:
    """Lines of the practice that contain a standard error or a limit as a number."""
    for name in ("practice/practice.Rmd", "practice/solutions.R"):
        lines = (folder / name).read_text(encoding="utf-8").split("\n")
        for number, line in enumerate(lines, 1):
            if FINISHED_NUMBER.search(line.split("#")[0]):
                yield f"{name}:{number}", line


def lost_slips(folder: Path) -> Iterator[tuple[str, str]]:
    """Typical wrong results that the app would not recognise, because rounding moves them further than
    the tolerance: the learner rounds in the quiz, and the author when noting the result of a task."""
    for question in load_json(folder / "quiz.json")["questions"]:
        for slip in question.get("slips", []):
            entered = round(slip["value"], question["decimals"])
            if abs(entered - slip["value"]) > question["tolerance"] * (1 + 1e-9):  # as in the app
                yield f"quiz.json.{question['id']}", f"{slip['value']} is entered as {entered:g}"
    for task in load_json(folder / "practice" / "tasks.json")["tasks"]:
        for check in task["checks"]:
            for slip in check.get("slips", []):
                if isinstance(slip["value"], int):
                    continue  # exact
                digits = -Decimal(repr(slip["value"])).as_tuple().exponent
                if 0.5 * 10**-digits > check["tolerance"]:
                    yield (
                        f"practice/tasks.json.{task['chunk']}",
                        f"{slip['value']}, is this the exact result?",
                    )


def length_of_the_motivation(folder: Path) -> Iterator[tuple[str, str]]:
    """The section that says why the topic matters, if it is a mere remark or an essay of its own."""
    explainer = (folder / "explainer.md").read_text(encoding="utf-8")
    found = re.search(r"^## [^\n]*\{#motivation\}\n(.*?)(?=^## |\Z)", explainer, re.MULTILINE | re.DOTALL)
    words = len(readable(found.group(1)).split()) if found else 0
    if found and not MOTIVATION[0] <= words <= MOTIVATION[1]:
        yield "explainer.md", f"{words} words"


def words_of(text: str) -> list[str]:
    """The words of a text without case, punctuation and the notation of the package."""
    return re.findall(r"[^\W_]+", text.casefold())


def source_text(path: Path) -> str | None:
    """The plain text of a source, or nothing if the file is of another kind."""
    kind = path.suffix.lower()
    if kind == ".pdf":
        if not shutil.which("pdftotext"):
            sys.exit(f"pdftotext is needed to read {path.name}. Install poppler, or save the text as .txt.")
        command = ["pdftotext", str(path), "-"]
        content = subprocess.run(command, capture_output=True, check=True).stdout.decode("utf-8", "replace")
    elif kind in (".txt", ".md", ".html", ".htm", ".xml"):
        content = path.read_bytes().decode("utf-8", "replace")
    else:
        return None
    if kind in (".html", ".htm", ".xml"):
        content = html.unescape(re.sub(r"<[^>]*>", " ", content))
    return re.sub(r"(?<=\w)[-\u00ad]\n(?=\w)", "", content)  # words divided at the end of a line


def read_sources(folder: Path) -> dict[str, set[tuple[str, ...]]]:
    """For each text, all sequences of SHARED_WORDS words."""
    sources = {}
    for path in sorted(path for path in folder.rglob("*") if path.is_file()):
        if content := source_text(path):
            words = words_of(content)
            sequences = zip(*(words[start:] for start in range(SHARED_WORDS)), strict=False)
            sources[path.relative_to(folder).as_posix()] = set(sequences)
    return sources


def shared_passages(text: str, sequences: set[tuple[str, ...]]) -> Iterator[list[str]]:
    """The longest sequences of words that a text shares with a source."""
    words = words_of(text)
    start = None
    for index in range(len(words) - SHARED_WORDS + 2):
        same = tuple(words[index : index + SHARED_WORDS]) in sequences
        if same and start is None:
            start = index
        elif not same and start is not None:
            yield words[start : index + SHARED_WORDS - 1]
            start = None


def main() -> int:
    parser = argparse.ArgumentParser(description="Find wording that deserves a second look.")
    parser.add_argument("folder", type=Path, help="package folder")
    parser.add_argument("--texts", type=Path, metavar="DIR", help="texts of the sources, to find copies")
    options = parser.parse_args()
    require_package(options.folder)
    if options.texts and not options.texts.is_dir():
        parser.error(f"{options.texts} is no folder")
    sources = read_sources(options.texts) if options.texts else {}

    hits = 0
    for place, text, prose in passages(options.folder):
        found = [(name, match.group()) for name, rule in PATTERNS.items() for match in rule.finditer(text)]
        if PLACEHOLDER.search(text):
            found.append(("placeholder", "TODO"))
        if prose:
            for sentence in re.split(r"(?<=[.!?])\s+", text):
                if len(sentence.split()) > LONGEST_SENTENCE:
                    found.append((f"{len(sentence.split())} words", sentence[:70] + "…"))
        for name, sequences in sources.items():
            for shared in shared_passages(text, sequences):
                found.append((f"{len(shared)} words in a row as in {name}", " ".join(shared)))
        for name, words in found:
            print(f"{place}  {name}: {words.strip()}")
            hits += 1
    for name, places in {
        "points to another part": dependent_places(options.folder),
        "finished number": finished_numbers(options.folder),
        "slip with too few digits": lost_slips(options.folder),
        "length of the motivation": length_of_the_motivation(options.folder),
    }.items():
        for place, words in places:
            print(f"{place}  {name}: {words.strip()}")
            hits += 1
    print(f"{hits} suggestions")
    if options.texts:
        print(f"Compared with {len(sources)} texts: {', '.join(sources) or 'none found'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
