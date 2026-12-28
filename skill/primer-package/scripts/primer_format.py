"""Rules of the Primer package format (version 4).

The module reads a package folder and checks it against `references/package-format.md`. The
application contains the same rules in Rust. Both use the same problem codes, and the examples in
`fixtures/` of the repository keep them in agreement.

Only the Python standard library is needed.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import math
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from practice_format import (
    BLANK,
    OWN_DATA,
    REFUSED_PACKAGES,
    TASK,
    WORKED,
    Worksheet,
    code_problems,
    draws_a_plot,
    has_open_step,
    read_sections,
    read_worksheet,
    safety_problems,
)

FORMAT_VERSION = 5
SKILL_VERSION = "1.5.0"
FILES = [
    "package.json",
    "explainer.md",
    "toy/index.html",
    "toy/toy.R",
    "toy/reference.json",
    "case.md",
    "quiz.json",
    "practice/practice.Rmd",
    "practice/tasks.json",
    "practice/solutions.R",
    "practice/second_route.R",
    "practice/sheet_test.R",
    "practice/data.json",
    "sources.json",
    "claims.json",
    "sheet.md",
    "tutor.md",
    "verification.json",
]
FOLDERS = {"", "toy", "figures", "practice", "practice/data"}
IGNORED_FILES = {"desktop.ini", "Thumbs.db", ".DS_Store"}
MAX_FILE_BYTES = 1024 * 1024
MAX_PACKAGE_BYTES = 5 * 1024 * 1024
BRIEFING_SECTIONS = [
    "## Misunderstandings",
    "## Other explanations",
    "## Toy example",
    "## Real-world example",
    "## Quiz",
    "## R practice",
    "## Limits",
]

# Headings of the cheat sheet, each with the largest number of characters
SHEET_SECTIONS = {
    "Question": 200,
    "You need": 300,
    "You get": 300,
    "Another method": 400,
    "Formula": 900,
    "In R": 1920,  # 24 lines of 80 characters
    "Reading the result": 700,
    "Typical mistakes": 900,
    "In a paper": 700,
    "References": 30,
}
SHEET_LINES, SHEET_LINE_LENGTH = 24, 80
SHEET_TEST = ["before", "after"]
VERIFICATION_STEPS = ["identity", "support", "numbers", "quiz", "structure"]
BLOCK_TYPES = {"formal", "example", "pitfall", "check", "skip"}

# How each skip note begins, and its largest number of characters
SKIP_START, SKIP_LIMIT = "Skip this section if you ", 240

# Issues that only say that an important text is missing. Such a package is locked and otherwise fine.
LOCK_CODES = {"missing-full-text"}

REQUIRED_KINDS = [
    ({"textbook", "handbook"}, "textbook or handbook"),
    ({"methods"}, "methods paper"),
    ({"teaching", "software"}, "teaching resource or software documentation"),
    ({"application", "policy"}, "application or policy document"),
]

# Records about the package. They change after the reviewers have judged the content.
RECORDS = {"verification.json", "reviews.json", "seal.json"}


@dataclass(frozen=True)
class Criterion:
    """A criterion of the independent review. `references/review.md` explains the ratings."""

    reviewer: str
    artifacts: tuple[str, ...]
    required: int = 3


REVIEWERS = ("learner", "teaching", "method")
PARTS = ("explainer", "toy", "case", "quiz", "practice")
SHEET = ("sheet",)
WHOLE = ("package",)
ARTIFACTS = PARTS + SHEET + WHOLE
CRITERIA = {
    "clarity": Criterion("learner", PARTS + SHEET),
    "level": Criterion("learner", PARTS),
    "engagement": Criterion("learner", PARTS),
    "pace": Criterion("learner", WHOLE),
    "didactic_quality": Criterion("teaching", PARTS),
    "teaching_practice": Criterion("teaching", PARTS),
    "coherence": Criterion("teaching", PARTS + SHEET),
    "accessibility": Criterion("teaching", PARTS),
    "assessment": Criterion("teaching", ("quiz", "practice")),
    "alignment": Criterion("teaching", WHOLE),
    "focus": Criterion("teaching", WHOLE),
    "transfer": Criterion("teaching", WHOLE),
    "self_regulation": Criterion("teaching", WHOLE),
    "tutoring": Criterion("teaching", WHOLE),
    # The learner cannot notice errors, so facts and evidence have to be flawless. The whole package
    # stands for the texts outside the parts: briefing, prerequisites, follow-ups and open points.
    "correctness": Criterion("method", PARTS + SHEET + WHOLE, required=4),
    "evidence": Criterion("method", PARTS + SHEET, required=4),
    "method_rigour": Criterion("method", PARTS),
    "code_transparency": Criterion("method", ("toy", "practice", *SHEET)),
    "depth": Criterion("method", WHOLE),
    "responsibility": Criterion("method", WHOLE),
}


@dataclass(frozen=True)
class Issue:
    """A violation of the format."""

    code: str
    file: str
    message: str

    def __str__(self) -> str:
        return f"{self.file} [{self.code}] {self.message}"


# ------------------------------------------------------------------------------------------------
# Structure of the JSON files
# ------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Optional_:
    """A field that may be missing."""

    schema: object


@dataclass(frozen=True)
class OneOf:
    """A text from a fixed list."""

    values: tuple[str, ...]


@dataclass(frozen=True)
class Whole:
    """A whole number from 0 to a limit. The limits are those of the application."""

    limit: int = 2**32 - 1


NUMBER = "number"  # int or float, but not bool
ANY_OBJECT = "object"
NUMBER_MAP = "number map"
TEXT_MAP = "text map"

SCHEMAS: dict[str, object] = {
    "package.json": {
        "format": str,
        "format_version": Whole(),
        "id": str,
        "version": str,
        "title": str,
        "subtitle": str,
        "field": str,
        "language": str,
        "created": str,
        "learner": {"note": str},
        "minutes": {name: Whole() for name in PARTS},
        "goals": [{"id": str, "text": str}],
        "prerequisites": [{"term": str, "explanation": str}],
        "scope": {"includes": [str], "excludes": [{"topic": str, "reason": str}]},
        "follow_ups": [
            {
                "title": str,
                "why": str,
                "relation": OneOf(("next_step", "background", "alternative")),
            }
        ],
        "open_points": [str],
    },
    "claims.json": {
        "claims": [
            {
                "id": str,
                "text": str,
                "kind": OneOf(("definition", "fact", "number", "interpretation", "position")),
                "support": [{"source": str, "locator": str}],
                "basis": OneOf(("full_text", "abstract", "computed")),
                "note": Optional_(str),
                "checked": str,
            }
        ]
    },
    "sources.json": {
        "sources": [
            {
                "id": str,
                "type": OneOf(
                    (
                        "textbook",
                        "handbook",
                        "methods",
                        "teaching",
                        "application",
                        "policy",
                        "software",
                        "data",
                    )
                ),
                "key": bool,
                "authors": [str],
                "year": Whole(65535),
                "title": str,
                "container": Optional_(str),
                "volume": Optional_(str),
                "issue": Optional_(str),
                "pages": Optional_(str),
                "doi": Optional_(str),
                "url": Optional_(str),
                "open": bool,
                "read": OneOf(("full_text", "part", "abstract", "not_read")),
                "used_for": str,
                "identity": {
                    "status": OneOf(("open", "confirmed", "retracted")),
                    "registry": OneOf(("Crossref", "OpenAlex", "DataCite", "PubMed", "Publisher page")),
                    "checked": str,
                },
                "notice": Optional_(str),
            }
        ]
    },
    "quiz.json": {
        "questions": [
            {
                "id": str,
                "set": OneOf(("core", "refresh")),
                "type": OneOf(("choice", "number", "text")),
                "goal": str,
                "prompt": str,
                "hints": [str],
                "explanation": str,
                "review": str,
                "claims": [str],
                "options": Optional_([{"id": str, "text": str, "correct": bool, "feedback": str}]),
                "answer": Optional_(NUMBER),
                "tolerance": Optional_(NUMBER),
                "decimals": Optional_(Whole(255)),
                "unit": Optional_(str),
                "slips": Optional_([{"value": NUMBER, "feedback": str}]),
                "rubric": Optional_([{"id": str, "criterion": str, "points": Whole(255)}]),
                "model_answer": Optional_(str),
            }
        ]
    },
    "verification.json": {
        "completed": str,
        "steps": [
            {
                "id": OneOf(tuple(VERIFICATION_STEPS)),
                "result": OneOf(("open", "passed", "passed_with_notes")),
                "details": str,
            }
        ],
    },
    "practice/tasks.json": {
        "packages": [str],
        "tasks": [
            {
                "chunk": str,
                "title": str,
                "goal": str,
                "hints": [str],
                "checks": [
                    {
                        "label": str,
                        "value": str,
                        "needs": str,
                        "expected": NUMBER,
                        "tolerance": NUMBER,
                        "slips": Optional_([{"value": NUMBER, "feedback": str}]),
                    }
                ],
                "explanation": str,
                "claims": [str],
            }
        ],
    },
    "practice/data.json": {
        "files": [
            {
                "file": str,
                "title": str,
                "source": str,
                "licence": str,
                "retrieved": str,
                "rows": Whole(),
                "preparation": str,
                "variables": [{"name": str, "description": str}],
            }
        ]
    },
    "reviews.json": {
        "reviewers": [
            {
                "id": OneOf(REVIEWERS),
                "independent": bool,
                "completed": str,
                "content": str,
                "approach": str,
                "verdict": str,
                "approved": bool,
            }
        ],
        "ratings": [
            {
                "artifact": OneOf(ARTIFACTS),
                "criterion": OneOf(tuple(CRITERIA)),
                "rating": Whole(255),
                "reason": str,
            }
        ],
        "findings": [
            {
                "id": str,
                "reviewer": OneOf(REVIEWERS),
                "artifact": OneOf(ARTIFACTS),
                "criterion": OneOf(tuple(CRITERIA)),
                "severity": OneOf(("serious", "minor")),
                "finding": str,
                "resolution": str,
                "reply": Optional_(str),
                "settled": bool,
            }
        ],
    },
    "toy/reference.json": {
        "tolerance": NUMBER,
        "cases": [{"case": str, "state": ANY_OBJECT, "values": NUMBER_MAP}],
    },
    "seal.json": {"format": str, "algorithm": str, "sealed": str, "files": TEXT_MAP},
}


def structure_problem(value: object, schema: object, path: str = "") -> str | None:
    """Returns the first difference between a value and its schema, or None."""
    place = path or "the file"
    if isinstance(schema, dict):
        if not isinstance(value, dict):
            return f"{place} should be an object"
        for name in value:
            if name not in schema:
                return f'{place} has the unknown field "{name}"'
        for name, inner in schema.items():
            optional = isinstance(inner, Optional_)
            if name not in value:
                if optional:
                    continue
                return f'{place} lacks the field "{name}"'
            wanted = inner.schema if optional else inner
            problem = structure_problem(value[name], wanted, f"{path}.{name}".lstrip("."))
            if problem:
                return problem
        return None
    if isinstance(schema, list):
        if not isinstance(value, list):
            return f"{place} should be a list"
        for index, item in enumerate(value):
            problem = structure_problem(item, schema[0], f"{path}[{index}]")
            if problem:
                return problem
        return None
    if isinstance(schema, OneOf):
        return None if value in schema.values else f"{place} should be one of {', '.join(schema.values)}"
    if schema == NUMBER:
        return None if is_number(value) else f"{place} should be a number"
    if schema == ANY_OBJECT:
        return None if isinstance(value, dict) else f"{place} should be an object"
    if schema == NUMBER_MAP:
        valid = isinstance(value, dict) and all(is_number(number) for number in value.values())
        return None if valid else f"{place} should contain named numbers"
    if schema == TEXT_MAP:
        valid = isinstance(value, dict) and all(isinstance(text, str) for text in value.values())
        return None if valid else f"{place} should contain named texts"
    if isinstance(schema, Whole):
        valid = isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= schema.limit
        return None if valid else f"{place} should be a whole number up to {schema.limit}"
    return None if isinstance(value, schema) else f"{place} should be of type {schema.__name__}"


def is_number(value: object) -> bool:
    """Whether a value is a finite number. Python treats True as 1, which is not wanted here."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


# ------------------------------------------------------------------------------------------------
# Text dialect
# ------------------------------------------------------------------------------------------------

# Pandoc needs a dot before each identifier, so both forms are read.
CLAIM_LIST = re.compile(r"\{(\.?C[1-9]\d*(?: \.?C[1-9]\d*)*)\}")
CLAIM_ANYWHERE = re.compile(r"\{(\.?C[1-9]\d*(?:[ ,;]+\.?C[1-9]\d*)*)\}")
UNDOTTED = re.compile(r"\]\{(?:C\d|[^}\n]* C\d)")
OTHER_BLOCK = re.compile(r"^\s*:::+\s*(formal|example|pitfall)\b", re.MULTILINE)
RAW_HTML = re.compile(
    r"<(?:[A-Za-z][A-Za-z0-9-]*(?:\s[^<>]*)?/?|/[A-Za-z][A-Za-z0-9-]*\s*|!--.*?--|![A-Za-z][^>]*|\?.*?\?)>",
    re.DOTALL,
)
SECTION_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.*?)[ \t]*$", re.MULTILINE)
HEADING_ID = re.compile(r"[ \t]*\{#([^}\s]+)\}$")
WORD = re.compile(r"[^\W_]+(?:[\u2019'\-.,][^\W_]+)*")
OPEN_MARK, CLOSE_MARK = "\u2e28", "\u2e29"

# Forms that readers of Markdown understand in different ways. The dialect leaves them out.
MARK_TYPO = re.compile(r"\{[ \t]*\.?[cC][0-9][^{}\n]*\}")
TILDE_FENCE = re.compile(r" {0,3}~~~")
UNDERLINE = re.compile(r" {0,3}(?:=+|-+)[ \t]*")
REFERENCE = re.compile(r" {0,3}\[[^\]\n]+\]:")
NESTED_HEADING = re.compile(r"[ \t]*(?:(?:[-*+]|[0-9]{1,9}[.)])[ \t]+|>[ \t]*)+#{1,6}(?:[ \t]|$)")
AUTOLINK = re.compile(r"<([A-Za-z][A-Za-z0-9+.-]{1,31}:[^\s<>]*|[^\s<>@/]+@[^\s<>@/]+)>")
COMMAND = re.compile(r"\\[A-Za-z]+(?:\{[^{}]*\})?")
AMOUNT = re.compile(r"[0-9][0-9.,]*[ \n]+[^A-Za-z0-9]?[A-Za-z]{2,}")

# Another primer and a section of its explainer: primer:g-computation#model
PRIMER = re.compile(r"primer:([a-z0-9]+(?:-[a-z0-9]+)*)(?:#([a-z0-9]+(?:-[a-z0-9]+)*))?")
LINK_RULE = "Links must start with https:// or name a primer, as in primer:g-computation"


@dataclass
class Document:
    """Everything the rules need to know about a text."""

    sections: dict[str, str] = field(default_factory=dict)
    claims: list[str] = field(default_factory=list)
    images: list[str] = field(default_factory=list)
    primers: list[tuple[str, str | None]] = field(default_factory=list)  # links to other primers
    problems: list[tuple[str, str]] = field(default_factory=list)
    words_main: int = 0
    words_formal: int = 0
    skips: int = 0  # notes that tell the reader when to skip a section


def count_words(text: str) -> int:
    """Counts words without numbers, formulas, identifiers, links and descriptions of images."""
    text = re.sub(r"```.*?```", " ", text, flags=re.DOTALL).replace("\\$", " ")
    text = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.DOTALL)
    text = re.sub(r"\$[^$\n]+\$", " ", text)
    text = re.sub(r"!\[[^\]\n]*\]\([^)\n]*\)", " ", text)
    text = re.sub(r"\{[^}\n]*\}", " ", text)
    text = re.sub(r"\]\([^)\n]*\)", " ", text)
    return sum(any(sign.isalpha() for sign in word) for word in WORD.findall(text))


def read_document(*sources: str) -> Document:
    """Reads `explainer.md` or `case.md`, or all texts between the code cells of a practice."""
    document = Document()
    for source in sources:
        above = ""  # the text directly above a block; a block in between ends it
        for kind, text in split_blocks(source, document):
            if kind == "formal":
                document.words_formal += count_words(text)
            elif kind != "skip":  # a note on the way past a section is no part of the lesson
                document.words_main += count_words(text)
            if kind == "skip":
                check_skip(text.strip(), above, document)
            read_text(text, document, fragment=kind == "skip")
            above = "" if kind else text
    return document


def check_skip(text: str, above: str, document: Document) -> None:
    """Checks the note that tells the reader when to skip a section."""
    document.skips += 1
    lines = [line for line in above.split("\n") if line.strip()]
    if not (lines and lines[-1].startswith("## ")):
        message = "A skip note stands directly below the heading of its section."
        document.problems.append(("skip", message))
    if not text.startswith(SKIP_START) or "\n\n" in text or len(text) > SKIP_LIMIT:
        message = (
            f"A skip note is one paragraph of at most {SKIP_LIMIT} characters that starts with "
            f'"{SKIP_START}".'
        )
        document.problems.append(("skip", message))


def read_practice_text(sheet: Worksheet) -> Document:
    """Reads the texts of the practice, which Pandoc has to understand as well."""
    document = read_document(*sheet.texts)
    for text in sheet.texts:
        for found in UNDOTTED.finditer(text):
            message = f"In practice.Rmd, a dot precedes each identifier, as in {{.C3}}: {found[0]}"
            document.problems.append(("passage", message))
        for found in OTHER_BLOCK.finditer(text):
            message = f"practice.Rmd can only contain blocks of the types check and skip: {found[1]}"
            document.problems.append(("block", message))
    for image in document.images:
        message = f"practice.Rmd cannot contain images; its code draws the plots: {image}"
        document.problems.append(("image", message))
    return document


@dataclass
class Sheet:
    """`sheet.md`, split at its headings."""

    sections: list[tuple[str, str]] = field(default_factory=list)
    stray: bool = False  # text before the first heading
    text: Document = field(default_factory=Document)

    def section(self, name: str) -> str:
        """Text of a section, empty if it is missing."""
        return next((text for heading, text in self.sections if heading == name), "")

    @property
    def code(self) -> str | None:
        """The R lines, or None if the section holds anything but one block."""
        found = R_BLOCK.fullmatch(self.section("In R"))
        return found[1] if found and "```" not in found[1] else None

    @property
    def references(self) -> list[str]:
        """Identifiers of the sources to cite."""
        return self.section("References").split()


R_BLOCK = re.compile(r"```r\n(.*?)\n```", re.DOTALL)


def read_sheet(source: str) -> Sheet:
    """Reads the section for the cheat sheet. A line inside a code block is no heading."""
    sheet = Sheet()
    sections: list[tuple[str, list[str]]] = []
    in_fence = False
    for line in source.split("\n"):
        trimmed = line.strip()
        if trimmed.startswith("```"):
            in_fence = not in_fence
        if not in_fence and line.startswith("## "):
            sections.append((line[3:].strip(), []))
        elif sections:
            sections[-1][1].append(line)
        else:
            sheet.stray = sheet.stray or bool(trimmed)
        if not in_fence and trimmed.startswith(":::"):
            message = f'The cheat sheet contains no blocks such as "{trimmed}".'
            sheet.text.problems.append(("block", message))
    sheet.sections = [(name, "\n".join(lines).strip()) for name, lines in sections]
    for name, text in sheet.sections:
        if name not in ("In R", "References"):
            read_text(text, sheet.text, fragment=True, images=False, passages=True)
            sheet.text.words_main += count_words(text)
    return sheet


def read_fragment(source: str, *, images: bool = False) -> Document:
    """Reads a hint, an option, an explanation or similar. Only quiz questions contain images."""
    document = Document()
    read_text(source, document, fragment=True, images=images)
    return document


def split_blocks(source: str, document: Document) -> list[tuple[str, str]]:
    """Splits a text at its `:::` lines and returns pairs of block type and text."""
    segments: list[tuple[str, str]] = []
    kind, lines, answer = "", [], None
    in_fence = False

    def problem(message: str) -> None:
        document.problems.append(("block", message))

    def close() -> None:
        nonlocal kind, lines, answer
        if kind == "check" and not (answer and "".join(answer).strip()):
            problem("A check block needs an answer after a line with +++.")
        segments.append((kind, "".join(lines)))
        if answer is not None:
            segments.append((kind, "".join(answer)))
        kind, lines, answer = "", [], None

    def begin(rest: str) -> None:
        nonlocal kind
        name, *title = rest.split(maxsplit=1)
        if name not in BLOCK_TYPES:
            problem(f'"{name}" is not a block type. Use formal, example, pitfall, check or skip.')
        elif name not in ("check", "skip") and not title:
            problem(f'The block "{name}" needs a title.')
        kind = name if name in BLOCK_TYPES else "unknown"

    for line in re.findall(r"[^\n]*\n|[^\n]+", source):
        trimmed = line.strip()
        if trimmed.startswith("```"):
            in_fence = not in_fence
        if not in_fence and trimmed.startswith(":::"):
            rest = trimmed[3:].strip()
            if rest and kind:
                problem(f'Blocks cannot be nested. Close the open block before ":::{rest}".')
            if not rest and not kind:
                problem("A line with ::: closes a block that was never opened.")
                continue
            close()
            if rest:
                begin(rest)
            continue
        if not in_fence and trimmed == "+++" and kind == "check":
            if answer is not None:
                problem("A check block contains only one +++ line.")
            answer = []
            continue
        (lines if answer is None else answer).append(line)
    if kind:
        problem("A block is not closed. Add a line with ::: at its end.")
    close()
    return segments


def check_lines(source: str, document: Document) -> None:
    """Reports lines that readers of Markdown understand in different ways."""
    in_fence = after_text = False
    for line in source.split("\n"):
        trimmed = line.strip()
        if trimmed.startswith("```"):
            in_fence, after_text = not in_fence, False
            continue
        if in_fence:
            continue
        if TILDE_FENCE.match(line):
            document.problems.append(("block", "Write code between lines with three backticks."))
        if after_text and UNDERLINE.fullmatch(line):
            message = f'Leave an empty line above "{trimmed}", and write headings with ##.'
            document.problems.append(("heading", message))
        if NESTED_HEADING.match(line):
            message = f'A heading cannot stand in a list or a quotation: "{trimmed}"'
            document.problems.append(("heading", message))
        if REFERENCE.match(line):
            message = f"Write the address directly after the text, as in [text](https://…): {trimmed[:80]}"
            document.problems.append(("link", message))
        after_text = bool(trimmed)


def read_text(
    source: str, document: Document, *, fragment: bool, images: bool = True, passages: bool | None = None
) -> None:
    """Checks passages, links, images, formulas, headings and HTML of a text without blocks.

    A fragment has no headings. It has supported passages only if `passages` says so.
    """
    passages = not fragment if passages is None else passages

    def problem(code: str, message: str) -> None:
        document.problems.append((code, message))

    check_lines(source, document)
    if OPEN_MARK in source or CLOSE_MARK in source:
        problem("passage", "The characters \u2e28 and \u2e29 are reserved.")

    plain = []  # the text without code and formulas
    spans: list[tuple[int, int]] = []
    code: list[int] = []
    stack: list[int] = []
    position = 0
    line_start = True
    in_heading = in_table = False
    while position < len(source):
        if line_start:
            line = source[position:].split("\n", 1)[0].lstrip()
            if starts_new_element(line):
                stack.clear()
            in_heading, in_table = line.startswith("#"), line.startswith("|")
            line_start = False
        character = source[position]
        if character == "\\":
            plain.append("  ")
            position += 2
            continue
        if character == "`":
            end = skip_code(source, position)
            code.append(position)
            plain.append(" ")
            position = end
            continue
        if character == "$":
            end = formula_end(source, position)
            body = source[position:end].strip("$") if end else source[position:].split("\n", 1)[0][:20]
            if end is None or AMOUNT.match(COMMAND.sub(" ", body)):
                message = "A dollar sign that belongs to no formula needs a backslash, as in \\$5,000"
                problem("formula", f"{message}: {body[:40]}")
            plain.append(" x " if end else "$")
            position = end or position + 1
            continue
        if character == "\n":
            line_start = True
        elif character == "|" and in_table:
            stack.clear()
        elif character == "[":
            stack.append(position)
        elif character == "]":
            start = stack.pop() if stack else None
            found = CLAIM_LIST.match(source, position + 1)
            if found:
                if start is None:
                    problem(
                        "passage",
                        f"The passage that ends with {found[0]} has no opening bracket in the same "
                        "paragraph, list item or table cell.",
                    )
                else:
                    if in_heading:
                        problem("passage", "A heading cannot be a supported passage.")
                    if any(other > start for other, _ in spans):
                        problem("passage", f"The passage with {found[0]} contains another passage.")
                    if any(other > start for other in code):
                        problem("passage", f"The passage with {found[0]} contains code.")
                    if not passages:
                        problem("passage", "This text cannot contain supported passages.")
                    spans.append((start, found.end()))
                    for name in found[1].split(" "):
                        claim = name.removeprefix(".")
                        if claim not in document.claims:
                            document.claims.append(claim)
                position = found.end()
                continue
            if start is not None and source.startswith("(", position + 1):
                target = re.match(r"\(\s*<?([^\s)>]*)", source[position + 1 :])[1]
                if start > 0 and source[start - 1] == "!":
                    check_image(target, source[start + 1 : position], document, allowed=images)
                elif found := PRIMER.fullmatch(target):
                    document.primers.append((found[1], found[2]))
                elif not target.startswith("https://"):
                    problem("link", f"{LINK_RULE}: {target[:80]}")
        elif character == "{":
            if found := CLAIM_ANYWHERE.match(source, position):
                problem(
                    "passage",
                    f"{found[0]} has to follow directly after a passage in square brackets.",
                )
            elif found := MARK_TYPO.match(source, position):
                problem(
                    "passage",
                    f"{found[0]} names no statement. Write identifiers such as {{C3}} or {{C3 C7}}.",
                )
        plain.append(character)
        position += 1

    text = "".join(plain)
    for found in RAW_HTML.finditer(text):
        problem("raw-html", f"HTML is not allowed: {found[0][:60]}")
    for found in AUTOLINK.finditer(text):
        if not found[1].startswith("https://"):
            problem("link", f"{LINK_RULE}: {found[1][:80]}")
    for found in HEADING.finditer(text):
        check_heading(len(found[1]), found[2], document, fragment)


def check_image(target: str, description: str, document: Document, *, allowed: bool) -> None:
    """Checks the path and the description of an image."""
    if not allowed:
        document.problems.append(("image", "This text cannot contain images."))
    if not description.strip():
        message = "An image needs a description for people who cannot see it."
        document.problems.append(("image", message))
    if re.fullmatch(r"figures/[^./\\][^/\\]*\.(?:svg|png)", target):
        document.images.append(target)
    else:
        document.problems.append(("image", f"Images must lie in figures/ as .svg or .png: {target[:80]}"))


def check_heading(level: int, text: str, document: Document, fragment: bool) -> None:
    """Checks a heading and adds it to the sections."""

    def problem(message: str) -> None:
        document.problems.append(("heading", message))

    if fragment:
        problem("This text cannot contain headings.")
        return
    found = HEADING_ID.search(text)
    title = HEADING_ID.sub("", text)
    if level == 1:
        problem(f'Start with second-level headings; the application shows the title: "{title}"')
    elif level == 2 and not found:
        problem(f'The heading "{title}" needs an identifier such as {{#binary}}.')
    elif level == 2:
        identifier = found[1]
        if not SECTION_ID.fullmatch(identifier):
            problem(f'Section identifiers use lower-case letters, digits and hyphens: "{identifier}"')
        elif identifier in document.sections:
            problem(f'The section identifier "{identifier}" is used twice.')
        else:
            document.sections[identifier] = title


def starts_new_element(line: str) -> bool:
    """Whether a line ends the current paragraph, list item or table cell."""
    return (
        not line
        or line.startswith(("#", "|", ">", "- ", "* ", "+ "))
        or re.match(r"\d+[.)] ", line) is not None
    )


def skip_code(source: str, start: int) -> int:
    """Returns the position after a code span, or after the backticks if nothing closes it."""
    run = len(re.match(r"`+", source[start:])[0])
    for found in re.finditer(r"`+", source[start + run :]):
        if len(found[0]) == run:
            return start + run + found.end()
    return start + run


def formula_end(source: str, start: int) -> int | None:
    """Position after the formula that starts with the dollar sign at `start`, or None.

    The next dollar sign decides. It closes the formula unless a space stands before it or a digit
    after it. A letter or digit before the first sign speaks for an amount, as in US$5,000.
    """
    if source.startswith("$$", start):
        end = source.find("$$", start + 2)
        return None if end < 0 else end + 2
    following = source[start + 1 : start + 2]
    if (start > 0 and source[start - 1].isalnum()) or not following or following.isspace():
        return None
    previous = " "
    for position in range(start + 1, len(source)):
        character = source[position]
        if character == "\n" and re.match(r"[ \t]*\n", source[position + 1 :]):
            return None
        if character == "$" and previous != "\\":
            closes = not previous.isspace() and not re.match("[0-9]", source[position + 1 :])
            return position + 1 if closes else None
        previous = character
    return None


# ------------------------------------------------------------------------------------------------
# Reading a package
# ------------------------------------------------------------------------------------------------


@dataclass
class Package:
    """A package that was read completely and whose references fit together."""

    folder: Path
    files: dict[str, bytes]
    texts: dict[str, str]
    data: dict[str, dict]
    explainer: Document
    case: Document
    worksheet: Worksheet
    practice: Document
    sheet: Sheet

    @property
    def tasks(self) -> list[dict]:
        """Tasks of the practice."""
        return self.data["practice/tasks.json"]["tasks"]

    @property
    def taught_claims(self) -> set[str]:
        """Statements that the learner is supposed to take away."""
        return self.taught_elsewhere | set(self.sheet.text.claims)

    @property
    def taught_elsewhere(self) -> set[str]:
        """Statements that the parts teach. The cheat sheet only repeats them."""
        return {
            *self.explainer.claims,
            *self.practice.claims,
            *(claim for task in self.tasks for claim in task["claims"]),
            *(claim for question in self.data["quiz.json"]["questions"] for claim in question["claims"]),
        }


def belongs_to_format(name: str) -> bool:
    """Whether a path belongs to the package format."""
    return (
        name in FILES
        or name in {"reviews.json", "seal.json"}
        or re.fullmatch(r"figures/[^./\\][^/\\]*\.(?:svg|png)", name) is not None
        or is_data(name)
    )


def is_data(name: str) -> bool:
    """Whether a path leads to a data file of the practice."""
    return re.fullmatch(r"practice/data/[^./\\][^/\\]*\.csv", name) is not None


def read_files(folder: Path) -> tuple[dict[str, bytes], list[Issue]]:
    """Reads all files of the folder and reports files that do not belong there."""
    files: dict[str, bytes] = {}
    issues: list[Issue] = []
    total = 0
    for path in sorted(folder.rglob("*")):
        name = path.relative_to(folder).as_posix()
        if path.name in IGNORED_FILES or (path.is_dir() and name in FOLDERS):
            continue
        parent = name.rpartition("/")[0]
        if parent not in FOLDERS:
            continue  # the unexpected folder itself is reported
        if path.is_symlink() or not path.is_file() or not belongs_to_format(name):
            issues.append(Issue("unexpected-file", name, "This file is not part of the package format."))
            continue
        size = path.stat().st_size
        total += size
        if size > MAX_FILE_BYTES:
            issues.append(Issue("file-size", name, "This file is larger than 1 MB."))
            continue
        files[name] = path.read_bytes()
    if total > MAX_PACKAGE_BYTES:
        issues.append(Issue("file-size", "", "The package is larger than 5 MB."))
    return files, issues


def read_json(text: str) -> object:
    """Reads JSON as strictly as the application: no field stands twice, and all text is valid."""

    def unique(pairs: list[tuple[str, object]]) -> dict:
        fields = dict(pairs)
        if len(fields) < len(pairs):
            names = [name for name, _ in pairs]
            twice = next(name for name in names if names.count(name) > 1)
            raise ValueError(f'The field "{twice}" stands twice in the same object.')
        return fields

    value = json.loads(text, object_pairs_hook=unique)
    json.dumps(value, ensure_ascii=False).encode("utf-8")  # fails for half of a character pair
    return value


def load_json(path: Path) -> dict:
    """Reads a JSON file for a script. A problem ends the script and names file and reason."""
    try:
        value = read_json(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        sys.exit(f"{path} does not exist.")
    except ValueError as error:
        sys.exit(f"{path} cannot be read: {error}")
    if not isinstance(value, dict):
        sys.exit(f"{path} should contain an object.")
    return value


def save_json(path: Path, value: object) -> None:
    """Writes a JSON file in the form that the package uses."""
    text = json.dumps(value, indent=2, ensure_ascii=False) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")


def require_package(folder: Path) -> None:
    """Ends the script if the folder is no package."""
    if not (folder / "package.json").is_file():
        sys.exit(f"{folder} is no package folder: package.json is missing.")


def load(folder: Path) -> tuple[Package | None, list[Issue]]:
    """Reads a package. It is None if a file cannot be read or a reference leads nowhere."""
    files, issues = read_files(folder)
    version_issue = check_version(files)
    if version_issue:
        return None, [version_issue]
    reported = {issue.file for issue in issues}
    for name in FILES:
        if name not in files and name not in reported:
            issues.append(Issue("missing-file", name, "This file is missing."))

    texts: dict[str, str] = {}
    data: dict[str, dict] = {}
    for name, content in files.items():
        if name.startswith("figures/"):
            continue
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            issues.append(Issue("encoding", name, "The file is not UTF-8."))
            continue
        if text.startswith("\ufeff"):
            issues.append(Issue("encoding", name, "Save the file as UTF-8 without a byte order mark."))
            continue
        if "\r" in text:
            issues.append(Issue("encoding", name, "Use LF line endings."))
            continue
        texts[name] = text
        if name in SCHEMAS:
            try:
                value = read_json(text)
            except ValueError as error:
                issues.append(Issue("invalid-json", name, str(error)))
                continue
            problem = structure_problem(value, SCHEMAS[name])
            if problem:
                issues.append(Issue("invalid-json", name, problem[0].upper() + problem[1:] + "."))
                continue
            data[name] = value
    if issues:
        return None, issues

    worksheet = read_worksheet(texts["practice/practice.Rmd"])
    package = Package(
        folder,
        files,
        texts,
        data,
        read_document(texts["explainer.md"]),
        read_document(texts["case.md"]),
        worksheet,
        read_practice_text(worksheet),
        read_sheet(texts["sheet.md"]),
    )
    issues = check_id(package) + check_references(package)
    return (None, issues) if issues else (package, [])


def check_version(files: dict[str, bytes]) -> Issue | None:
    """Packages of another version have other files and fields, so one message has to be enough."""
    try:
        version = json.loads(files["package.json"].decode("utf-8"))["format_version"]
    except (KeyError, TypeError, ValueError):
        return None
    if version == FORMAT_VERSION or not isinstance(version, int) or version < 0:
        return None
    message = (
        "This package needs a newer version of Primer."
        if version > FORMAT_VERSION
        else "This package was made for an older version of Primer. Ask Claude to bring it up to date."
    )
    return Issue("manifest-format", "package.json", message)


def is_valid_id(identifier: str) -> bool:
    """Whether a text can be the identifier of a package."""
    return len(identifier) <= 60 and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", identifier) is not None


def check_id(package: Package) -> list[Issue]:
    """The identifier names files and folders, so it is checked before anything uses it."""
    identifier = package.data["package.json"]["id"]
    name = package.folder.resolve().name
    if is_valid_id(identifier) and identifier == name:
        return []
    return [
        Issue(
            "manifest-id",
            "package.json",
            f'The id "{identifier}" must be lower case with hyphens and equal the folder name "{name}".',
        )
    ]


def check_references(package: Package) -> list[Issue]:
    """Checks identifiers and everything that refers to them."""
    issues: list[Issue] = []

    def known(entries: list[dict], prefix: str, file: str) -> set[str]:
        ids: set[str] = set()
        for entry in entries:
            identifier = entry["id"]
            if not re.fullmatch(prefix + r"[1-9][0-9]*", identifier):
                issues.append(
                    Issue(
                        "duplicate-id",
                        file,
                        f'"{identifier}" should have the form {prefix}1, {prefix}2 and so on.',
                    )
                )
            elif identifier in ids:
                issues.append(Issue("duplicate-id", file, f"{identifier} is used twice."))
            ids.add(identifier)
        return ids

    def unknown(file: str, message: str) -> None:
        issues.append(Issue("unknown-reference", file, message))

    claims = package.data["claims.json"]["claims"]
    questions = package.data["quiz.json"]["questions"]
    goal_ids = known(package.data["package.json"]["goals"], "G", "package.json")
    source_ids = known(package.data["sources.json"]["sources"], "S", "sources.json")
    claim_ids = known(claims, "C", "claims.json")
    known(questions, "Q", "quiz.json")

    for claim in claims:
        for support in claim["support"]:
            if support["source"] not in source_ids:
                unknown(
                    "claims.json",
                    f"{claim['id']} refers to the unknown source {support['source']}.",
                )
    documents = {"explainer": package.explainer, "case": package.case}
    for name, document in documents.items():
        for claim in document.claims:
            if claim not in claim_ids:
                unknown(f"{name}.md", f"The text refers to the unknown statement {claim}.")
    for question in questions:
        identifier = question["id"]
        if question["goal"] not in goal_ids:
            unknown("quiz.json", f"{identifier} refers to the unknown goal {question['goal']}.")
        for claim in question["claims"]:
            if claim not in claim_ids:
                unknown("quiz.json", f"{identifier} refers to the unknown statement {claim}.")
        part, _, section = question["review"].partition("#")
        if part not in documents or section not in documents[part].sections:
            unknown("quiz.json", f'{identifier} refers to the unknown section "{question["review"]}".')
    for found in CLAIM_ANYWHERE.finditer(package.texts["tutor.md"]):
        for claim in re.findall(r"C\d+", found[1]):
            if claim not in claim_ids:
                unknown("tutor.md", f"The text refers to the unknown statement {claim}.")
    for claim in package.sheet.text.claims:
        if claim not in claim_ids:
            unknown("sheet.md", f"The text refers to the unknown statement {claim}.")
    for source in package.sheet.references:
        if source not in source_ids:
            unknown("sheet.md", f"The references name the unknown source {source}.")
    check_practice_references(package, goal_ids, source_ids, claim_ids, unknown)
    for question in questions:
        message = field_problem(question)
        if message:
            issues.append(Issue("question-fields", "quiz.json", f"{question['id']}: {message}"))
    return issues


def check_practice_references(package: Package, goals: set, sources: set, claims: set, unknown) -> None:
    """Checks what the parts of the practice refer to. Tasks and cells belong together."""
    file = "practice/tasks.json"
    for claim in package.practice.claims:
        if claim not in claims:
            unknown("practice/practice.Rmd", f"The text refers to the unknown statement {claim}.")
    cells = [step.label for step in package.worksheet.steps if step.kind == TASK]
    tasks = [task["chunk"] for task in package.tasks]
    if cells != tasks:
        unknown(
            file,
            f"The tasks ({', '.join(tasks)}) have to match the tasks in practice.Rmd ({', '.join(cells)}).",
        )
    for task in package.tasks:
        if task["goal"] not in goals:
            unknown(file, f"{task['chunk']} refers to the unknown goal {task['goal']}.")
        for claim in task["claims"]:
            if claim not in claims:
                unknown(file, f"{task['chunk']} refers to the unknown statement {claim}.")
    for entry in package.data["practice/data.json"]["files"]:
        if entry["source"] not in sources:
            unknown(
                "practice/data.json",
                f"{entry['file']} refers to the unknown source {entry['source']}.",
            )


def field_problem(question: dict) -> str | None:
    """Makes sure that a question has exactly the fields of its type."""
    extra = {
        "options",
        "answer",
        "tolerance",
        "decimals",
        "unit",
        "slips",
        "rubric",
        "model_answer",
    } & question.keys()
    needed, allowed = {
        "choice": ({"options"}, {"options"}),
        "number": (
            {"answer", "tolerance", "decimals"},
            {"answer", "tolerance", "decimals", "unit", "slips"},
        ),
        "text": ({"rubric", "model_answer"}, {"rubric", "model_answer"}),
    }[question["type"]]
    if needed <= extra <= allowed:
        return None
    return f"A {question['type']} question needs the fields {', '.join(sorted(needed))}."


# ------------------------------------------------------------------------------------------------
# Rules for authors
# ------------------------------------------------------------------------------------------------

DOI = re.compile(r"10\.\d{4,9}/\S+")
VERSION = re.compile(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)")
TOY_NETWORK = re.compile(
    r"<script\b[^>]*\ssrc\s*=|<(?:link|iframe|object|embed|base)\b|@import\b|\bfetch\s*\(|"
    r"\bXMLHttpRequest\b|\bWebSocket\b|\bEventSource\b|\bimportScripts\b|\bimport\s*\(|\bsendBeacon\b|"
    r"RTCPeerConnection\b|\bWebTransport\b|"
    r"<(?:img|audio|video|source)\b[^>]*\ssrc\s*=\s*[\"']?(?:https?:)?//|"
    r"\burl\(\s*[\"']?(?:https?:)?//",
    re.IGNORECASE,
)
TOY_MODEL = re.compile(r"<script\b[^>]*\bid\s*=\s*[\"']toy-model[\"'][^>]*>(.*?)</script>", re.DOTALL)


class Report:
    """Collects issues."""

    def __init__(self) -> None:
        self.issues: list[Issue] = []

    def add(self, code: str, file: str, message: str) -> None:
        self.issues.append(Issue(code, file, message))

    def require(self, condition: bool, code: str, file: str, message: str) -> None:
        if not condition:
            self.add(code, file, message)

    def length(self, file: str, name: str, text: str, limit: int) -> None:
        length = len(text.strip())
        if length == 0:
            self.add("text-length", file, f"{name} is empty.")
        elif length > limit:
            self.add("text-length", file, f"{name} has {length} characters; the limit is {limit}.")

    def date(self, file: str, name: str, text: str) -> None:
        try:
            valid = re.fullmatch(r"\d{4}-\d{2}-\d{2}", text) is not None
            datetime.date.fromisoformat(text)
        except ValueError:
            valid = False
        self.require(valid, "date", file, f'{name} is not a valid date: "{text}"')


DRAFT, REVIEWED, SEALED = "draft", "reviewed", "sealed"


def validate(folder: Path | str, stage: str = SEALED) -> list[Issue]:
    """Checks a package folder against all rules.

    A draft needs no review and no seal. A reviewed package needs the review, a sealed one both. A
    package that waits for an important source counts as a draft at every stage.
    """
    package, issues = load(Path(folder))
    if package is None:
        return issues
    report = Report()
    check_manifest(package.data["package.json"], report)
    check_unfinished(package, report)
    check_texts(package, report)
    check_sources(package.data["sources.json"]["sources"], report)
    check_claims(package, report)
    check_quiz(package, report)
    check_toy(package, report)
    check_practice(package, report)
    check_sheet(package, report)
    check_briefing(package.texts["tutor.md"], report)
    check_verification(package.data["verification.json"], report)
    locked = check_missing_sources(package, report)
    if stage != DRAFT and not locked:
        check_reviews(package, report)
    if stage == SEALED and not locked:
        check_seal(package, report)
    return report.issues


def check_manifest(manifest: dict, report: Report) -> None:
    file = "package.json"
    report.require(
        manifest["format"] == "primer-package" and manifest["format_version"] == FORMAT_VERSION,
        "manifest-format",
        file,
        f'format must be "primer-package" and format_version must be {FORMAT_VERSION}.',
    )
    report.require(
        VERSION.fullmatch(manifest["version"]) is not None,
        "manifest-version",
        file,
        f'"{manifest["version"]}" is not a version such as 1.0.0.',
    )
    report.length(file, "title", manifest["title"], 80)
    report.length(file, "subtitle", manifest["subtitle"], 160)
    report.length(file, "field", manifest["field"], 80)
    report.length(file, "language", manifest["language"], 20)
    report.length(file, "learner.note", manifest["learner"]["note"], 300)
    report.date(file, "created", manifest["created"])
    practice = manifest["minutes"]["practice"]
    minutes = [value for part, value in manifest["minutes"].items() if part != "practice"]
    report.require(
        40 <= sum(minutes) <= 120 and all(part > 0 for part in minutes),
        "minutes",
        file,
        f"The parts from the explainer to the quiz take {sum(minutes)} minutes; 40 to 120 are allowed.",
    )
    report.require(
        15 <= practice <= 75,
        "minutes",
        file,
        f"The practice takes {practice} minutes; 15 to 75 are allowed.",
    )
    goals = manifest["goals"]
    report.require(
        3 <= len(goals) <= 5,
        "goals",
        file,
        f"Number of learning goals: {len(goals)}. Three to five are allowed.",
    )
    for goal in goals:
        report.length(file, f"goal {goal['id']}", goal["text"], 240)
    report.require(
        len(manifest["prerequisites"]) <= 6,
        "prerequisites",
        file,
        "At most six prerequisites are allowed.",
    )
    for prerequisite in manifest["prerequisites"]:
        report.length(file, "prerequisite term", prerequisite["term"], 80)
        report.length(file, "prerequisite explanation", prerequisite["explanation"], 400)
    report.require(bool(manifest["scope"]["includes"]), "text-length", file, "scope.includes is empty.")
    for exclusion in manifest["scope"]["excludes"]:
        report.length(file, "excluded topic", exclusion["topic"], 120)
        report.length(file, "reason for exclusion", exclusion["reason"], 300)
    follow_ups = manifest["follow_ups"]
    report.require(
        2 <= len(follow_ups) <= 6,
        "follow-ups",
        file,
        f"Number of follow-up topics: {len(follow_ups)}. Two to six are allowed.",
    )
    for follow_up in follow_ups:
        report.length(file, "follow-up title", follow_up["title"], 100)
        report.length(file, "follow-up reason", follow_up["why"], 300)
    for point in manifest["open_points"]:
        report.length(file, "open point", point, 600)


def check_unfinished(package: Package, report: Report) -> None:
    """The templates mark every place that needs content with TODO."""
    for name, text in package.texts.items():
        if name not in ("reviews.json", "seal.json") and (found := re.search(r"\bTODO\b[^\n]*", text)):
            report.add("unfinished", name, f"The file still contains a mark: {found[0][:80]}")


def check_texts(package: Package, report: Report) -> None:
    for file, document, low, high in [
        ("explainer.md", package.explainer, 900, 3000),
        ("case.md", package.case, 450, 1300),
    ]:
        for code, message in document.problems:
            report.add(code, file, message)
        for image in document.images:
            report.require(image in package.files, "image", file, f"The image {image} is missing.")
        report.require(
            low <= document.words_main <= high and document.words_formal <= 900,
            "word-count",
            file,
            f"{document.words_main} words outside and {document.words_formal} inside formal blocks; "
            f"allowed are {low} to {high} and at most 900.",
        )
    report.require(
        is_motivated(package.texts.get("explainer.md", "")),
        "motivation",
        "explainer.md",
        'The first or second section needs the identifier "motivation". It says why the topic matters '
        "and rests on at least one statement.",
    )
    report.require(
        package.explainer.skips >= 2,
        "skip",
        "explainer.md",
        f"Sections with a skip note: {package.explainer.skips}. At least two are needed, so that a "
        "learner who knows a part can pass it.",
    )


def is_motivated(explainer: str) -> bool:
    """Whether one of the first two sections says why the topic matters, and names a statement."""
    sections = re.split(r"^## ", explainer, flags=re.MULTILINE)[1:3]
    found = next((text for text in sections if "{#motivation}" in text.split("\n", 1)[0]), "")
    return CLAIM_ANYWHERE.search(found) is not None


def is_author(name: str) -> bool:
    """Whether an entry names somebody. The application itself shortens long lists with "et al."."""
    return bool(name.strip()) and not name.strip().lower().startswith("et al")


def check_sources(sources: list[dict], report: Report) -> None:
    file = "sources.json"
    for source in sources:
        identifier = source["id"]
        report.require(
            bool(source["authors"]) and all(map(is_author, source["authors"])),
            "text-length",
            file,
            f"{identifier} needs all authors by name.",
        )
        report.length(file, f"title of {identifier}", source["title"], 400)
        report.length(file, f"used_for of {identifier}", source["used_for"], 400)
        status = source["identity"]["status"]
        if status == "confirmed":
            report.date(file, f"identity.checked of {identifier}", source["identity"]["checked"])
        else:
            state = "was retracted" if status == "retracted" else "has not been confirmed yet"
            report.add("source-identity", file, f"{identifier} {state}.")
        doi, url = source.get("doi"), source.get("url")
        report.require(
            (doi is not None or url is not None)
            and (doi is None or DOI.fullmatch(doi) is not None)
            and (url is None or re.fullmatch(r"https://\S*", url) is not None),
            "source-address",
            file,
            f"{identifier} needs a DOI such as 10.1000/xyz or an address that starts with https://.",
        )


def reached_the_text(source: dict) -> bool:
    """Whether the text itself was read, at least where the package relies on it."""
    return source["read"] in ("full_text", "part")


def missing_sources(package: Package) -> list[tuple[dict, list[str]]]:
    """Important sources that have not been read in full text, each with the reasons."""
    taught = package.taught_claims
    missing = []
    for source in package.data["sources.json"]["sources"]:
        if reached_the_text(source):
            continue
        statements = [
            f"This statement rests on its abstract so far: {claim['text']}"
            for claim in package.data["claims.json"]["claims"]
            if claim["basis"] == "abstract"
            and any(support["source"] == source["id"] for support in claim["support"])
            and (claim["kind"] in ("definition", "position") or claim["id"] in taught)
        ]
        if source["key"] or statements:
            missing.append((source, [source["used_for"], *statements]))
    return missing


def check_missing_sources(package: Package, report: Report) -> bool:
    """Reports important sources that are missing and returns whether there are any."""
    file = "sources.json"
    sources = package.data["sources.json"]["sources"]
    read = {source["type"] for source in sources if source["read"] != "not_read"}
    for kinds, name in REQUIRED_KINDS:
        report.require(bool(read & kinds), "source-mix", file, f"The package has no {name} that was read.")
    missing = missing_sources(package)
    for source, reasons in missing:
        message = f"{source['id']} is needed in full text. {' '.join(reasons)}"
        report.add("missing-full-text", file, message)
    return bool(missing)


def check_claims(package: Package, report: Report) -> None:
    file = "claims.json"
    claims = package.data["claims.json"]["claims"]
    sources = {source["id"]: source for source in package.data["sources.json"]["sources"]}
    used = package.taught_elsewhere | set(package.case.claims)
    answers = {claim for question in package.data["quiz.json"]["questions"] for claim in question["claims"]}
    for claim in claims:
        identifier = claim["id"]
        report.length(file, f"text of {identifier}", claim["text"], 500)
        report.date(file, f"checked of {identifier}", claim["checked"])
        report.require(
            bool(claim["support"]) and all(support["locator"].strip() for support in claim["support"]),
            "claim-support",
            file,
            f"{identifier} needs a source with an exact place.",
        )
        for support in claim["support"]:
            report.require(
                sources[support["source"]]["read"] != "not_read",
                "unread-source",
                file,
                f"{identifier} rests on {support['source']}, which was not read.",
            )
        report.require(
            claim["basis"] == "abstract"
            or any(reached_the_text(sources[support["source"]]) for support in claim["support"]),
            "unread-source",
            file,
            f"{identifier} does not rest on an abstract according to its basis, but none of its sources "
            "was read in full text.",
        )
        report.require(
            claim["basis"] != "computed" or bool(claim.get("note", "").strip()),
            "computed-note",
            file,
            f"{identifier} is a calculated value and needs a note on the calculation.",
        )
        report.require(identifier in used, "unused-claim", file, f"{identifier} is not used in any part.")
        report.require(
            not (claim["kind"] in ("definition", "position") or identifier in answers)
            or any(sources[support["source"]]["key"] for support in claim["support"]),
            "source-key",
            file,
            f"{identifier} is a definition, a position or part of an answer key, so at least one of its "
            "sources has to be marked as important (key).",
        )
    positions = [
        {support["source"] for support in claim["support"]} for claim in claims if claim["kind"] == "position"
    ]
    opposed = any(
        first.isdisjoint(second) for index, first in enumerate(positions) for second in positions[index + 1 :]
    )
    report.require(
        not positions or opposed,
        "position-pair",
        file,
        "A disputed position needs at least one other position that rests on different sources.",
    )


NUMBER_IN_TEXT = re.compile(r"[0-9]+(?:\.[0-9]+)?")


def gives_away(text: str, value: float, digits: int) -> str | None:
    """A number in a text that shows the value with at least this many digits."""
    for found in NUMBER_IN_TEXT.findall(text.replace(",", "")):
        decimals = len(found.partition(".")[2])
        rounded = math.floor(abs(value) * 10**decimals + 0.5)
        shown = found.replace(".", "").lstrip("0")
        if len(shown) >= digits and shown == str(rounded):
            return found
    return None


def check_answers(package: Package, report: Report) -> None:
    """The learner and the tutor can read every statement, so none may contain a result to be found."""
    claims = {claim["id"]: claim["text"] for claim in package.data["claims.json"]["claims"]}
    results = [
        (question["id"], question["answer"], question["claims"])
        for question in package.data["quiz.json"]["questions"]
        if "answer" in question
    ]
    results += [
        (f"{task['chunk']}, {check['label']}", check["expected"], task["claims"])
        for task in package.tasks
        for check in task["checks"]
    ]
    for place, value, named in results:
        for identifier, text in claims.items():
            found = gives_away(text, value, 2 if identifier in named else 3)
            if found and (identifier in named or "," in place):
                message = f"{identifier} contains {found}, the answer to {place}. Leave the number out."
                report.add("claim-answer", "claims.json", message)


def check_quiz(package: Package, report: Report) -> None:
    file = "quiz.json"
    questions = package.data["quiz.json"]["questions"]
    core = [question for question in questions if question["set"] == "core"]
    refresh = [question for question in questions if question["set"] == "refresh"]
    kinds = {
        kind: sum(question["type"] == kind for question in core) for kind in ("choice", "number", "text")
    }
    report.require(
        8 <= len(core) <= 12
        and 4 <= len(refresh) <= 6
        and kinds["choice"] >= 3
        and kinds["number"] >= 2
        and kinds["text"] >= 2,
        "question-mix",
        file,
        f"Found {len(core)} core questions ({kinds['choice']} choice, {kinds['number']} number, "
        f"{kinds['text']} text) and {len(refresh)} for refreshers. Needed: 8 to 12 (at least 3, 2, 2) "
        "and 4 to 6.",
    )
    for goal in package.data["package.json"]["goals"]:
        in_core = sum(question["goal"] == goal["id"] for question in core)
        in_refresh = sum(question["goal"] == goal["id"] for question in refresh)
        report.require(
            in_core >= 2 and in_refresh >= 1,
            "goal-coverage",
            file,
            f"{goal['id']} needs at least two core questions and one for refreshers.",
        )
    for question in questions:
        prompt = f"{question['id']} prompt"
        document = read_fragment(question["prompt"], images=True)
        report.length(file, prompt, question["prompt"], 1500)
        for code, message in document.problems:
            report.add(code, file, f"{prompt}: {message}")
        for image in document.images:
            report.require(image in package.files, "image", file, f"{prompt}: The image {image} is missing.")
        check_question(question, report)
    check_answers(package, report)


def check_question(question: dict, report: Report) -> None:
    file = "quiz.json"
    identifier = question["id"]
    texts = [
        (f"{identifier} explanation", question["explanation"]),
        *((f"{identifier} hint", hint) for hint in question["hints"]),
    ]
    report.require(1 <= len(question["hints"]) <= 3, "hints", file, f"{identifier} needs one to three hints.")
    report.require(
        bool(question["claims"]),
        "claim-support",
        file,
        f"{identifier} names no statement that supports its answer key.",
    )
    if "options" in question:
        options = question["options"]
        report.require(
            3 <= len(options) <= 5
            and [option["id"] for option in options] == list("abcdefghij"[: len(options)])
            and sum(option["correct"] for option in options) == 1,
            "choice-options",
            file,
            f"{identifier} needs three to five options with the ids a, b, c and so on, exactly one "
            "of them correct.",
        )
        for option in options:
            texts.append((f"{identifier} option {option['id']}", option["text"]))
            texts.append((f"{identifier} feedback {option['id']}", option["feedback"]))
    if "answer" in question:
        answer, tolerance = question["answer"], question["tolerance"]
        decimals = question["decimals"]
        factor = 10.0**decimals if decimals <= 6 else 1.0
        # Rounds halves away from zero, as people do.
        rounded = math.copysign(math.floor(abs(answer) * factor + 0.5) / factor, answer)
        report.require(
            tolerance > 0 and decimals <= 6 and abs(rounded - answer) <= tolerance * (1 + 1e-9),
            "number-answer",
            file,
            f"{identifier}: the tolerance has to accept the answer rounded to {decimals} decimals.",
        )
        for slip in question.get("slips", []):
            report.require(
                abs(slip["value"] - answer) > tolerance,
                "number-answer",
                file,
                f"{identifier}: the typical error {slip['value']} would be marked as correct.",
            )
            texts.append((f"{identifier} feedback on {slip['value']}", slip["feedback"]))
    if "rubric" in question:
        rubric = question["rubric"]
        report.require(
            2 <= len(rubric) <= 4
            and [entry["id"] for entry in rubric] == [f"r{n + 1}" for n in range(len(rubric))]
            and all(entry["points"] in (1, 2) for entry in rubric),
            "rubric",
            file,
            f"{identifier} needs two to four criteria with the ids r1, r2 and so on, each worth 1 "
            "or 2 points.",
        )
        texts.extend((f"{identifier} criterion {entry['id']}", entry["criterion"]) for entry in rubric)
        texts.append((f"{identifier} model answer", question["model_answer"]))
    for name, text in texts:
        report.length(file, name, text, 1500)
        for code, message in read_fragment(text).problems:
            report.add(code, file, f"{name}: {message}")


def check_toy(package: Package, report: Report) -> None:
    page = package.texts["toy/index.html"]
    found = TOY_NETWORK.search(page)
    if found:
        report.add(
            "toy-network",
            "toy/index.html",
            f'The page must not load anything: "{found[0].strip()}"',
        )
    model = TOY_MODEL.search(page)
    report.require(
        model is not None and "globalThis.toyModel" in model[1] and "primer-toy" in page,
        "toy-model",
        "toy/index.html",
        "The page needs a script with the id toy-model that sets globalThis.toyModel, and it has to "
        'report its state with the source "primer-toy".',
    )
    script = package.texts["toy/toy.R"]
    report.require(
        "library(data.table)" in script and "results" in script,
        "toy-model",
        "toy/toy.R",
        "The script has to load data.table and create the table results.",
    )
    reference = package.data["toy/reference.json"]
    cases = reference["cases"]
    report.require(
        reference["tolerance"] > 0
        and any(case["case"] == "default" for case in cases)
        and all(case["values"] for case in cases)
        and all(case["values"].keys() == cases[0]["values"].keys() for case in cases),
        "reference-cases",
        "toy/reference.json",
        "A tolerance above zero and a case named default are needed, and all cases must have the "
        "same values.",
    )


R_PACKAGE = re.compile(r"[A-Za-z][A-Za-z0-9.]*")
OWN_FILE = re.compile(r'^my_file <- "[^"\n]*"$', re.MULTILINE)


def check_practice(package: Package, report: Report) -> None:
    document, tasks_file = "practice/practice.Rmd", "practice/tasks.json"
    sheet, text = package.worksheet, package.practice
    for problem in sheet.problems:
        report.add("practice-chunk", document, problem)
    for code, message in text.problems:
        report.add(code, document, message)
    if sheet.title:  # a missing title is a problem of the header
        report.length(document, "title", sheet.title, 120)
    report.require(
        350 <= text.words_main <= 2000,
        "word-count",
        document,
        f"{text.words_main} words outside the code; allowed are 350 to 2000.",
    )

    steps = sheet.steps
    count = {kind: sum(step.kind == kind for step in steps) for kind in (WORKED, TASK, OWN_DATA)}
    report.require(
        count[WORKED] >= 3 and 2 <= count[TASK] <= 5 and count[OWN_DATA] == 1 and steps[-1].kind == OWN_DATA,
        "practice-mix",
        document,
        f"Found {count[WORKED]} worked steps, {count[TASK]} tasks and {count[OWN_DATA]} steps for own "
        "data. Needed: at least 3, 2 to 5, and one at the end.",
    )
    report.require(
        any(step.kind == TASK and has_open_step(step.code) for step in steps),
        "practice-mix",
        document,
        f"One task leaves a whole step to the learner: a line with nothing but {BLANK} stands for code "
        "without a template.",
    )

    packages = package.data[tasks_file]["packages"]
    report.require(
        "data.table" in packages and all(R_PACKAGE.fullmatch(name) for name in packages),
        "practice-task",
        tasks_file,
        "packages lists names of packages on CRAN, data.table among them.",
    )
    files = [entry["file"] for entry in package.data["practice/data.json"]["files"]]
    solutions = read_sections(package.texts["practice/solutions.R"])
    second_route = package.texts["practice/second_route.R"]
    scripts = [
        *((document, step.label, step.code, None if step.kind == OWN_DATA else files) for step in steps),
        *(("practice/solutions.R", label, solution, files) for label, solution in solutions),
        ("practice/second_route.R", "script", second_route, files),
        ("practice/sheet_test.R", "script", package.texts["practice/sheet_test.R"], files),
    ]
    if package.sheet.code:  # a missing block is a problem of the cheat sheet
        scripts.append(("sheet.md", "In R", package.sheet.code, files))
    for name in packages:
        report.require(
            name not in REFUSED_PACKAGES,
            "practice-code",
            tasks_file,
            f"The package {name} reaches beyond R.",
        )
    for file, place, code, allowed in scripts:
        for problem in code_problems(code, packages, allowed):
            report.add("practice-code", file, f"{place}: {problem}")
    for problem in safety_problems(package.texts["toy/toy.R"], packages, []):
        report.add("practice-code", "toy/toy.R", problem)
    for task in package.tasks:
        for check in task["checks"]:
            for problem in safety_problems(check["value"], packages, []):
                report.add("practice-code", tasks_file, f"{task['chunk']}, {check['label']}: {problem}")

    for step in steps:
        report.require(
            (BLANK in step.code) == (step.kind == TASK),
            "practice-task",
            document,
            f"{step.label}: tasks contain blanks (____), all other steps are complete.",
        )
        report.require(
            bool(step.alt.strip()) or not draws_a_plot(step.code),
            "practice-chunk",
            document,
            f"{step.label}: a plot needs a description (fig.alt) for people who cannot see it.",
        )
        report.require(
            step.kind != OWN_DATA or OWN_FILE.search(step.code) is not None,
            "practice-chunk",
            document,
            f'{step.label}: the step for own data needs the line my_file <- "path".',
        )
    for task in package.tasks:
        check_task(task, report)
    report.require(
        [label for label, _ in solutions] == [task["chunk"] for task in package.tasks]
        and all(code and BLANK not in code for _, code in solutions),
        "practice-solution",
        "practice/solutions.R",
        'One complete solution is needed under "## ---- label ----" for each task, in the order of the '
        "tasks.",
    )
    report.require(
        "library(data.table)" in second_route and "results" in second_route,
        "practice-solution",
        "practice/second_route.R",
        "The script has to load data.table and create the table results.",
    )
    check_data(package, report)


def check_task(task: dict, report: Report) -> None:
    file = "practice/tasks.json"
    name = task["chunk"]
    report.length(file, f"title of {name}", task["title"], 80)
    report.require(1 <= len(task["hints"]) <= 3, "hints", file, f"{name} needs one to three hints.")
    report.require(1 <= len(task["checks"]) <= 4, "practice-check", file, f"{name} needs one to four checks.")
    texts = [
        (f"explanation of {name}", task["explanation"]),
        *((f"hint of {name}", hint) for hint in task["hints"]),
    ]
    for check in task["checks"]:
        place = f"{name}, {check['label']}"
        expected, tolerance = check["expected"], check["tolerance"]
        report.length(file, f"label of a check of {name}", check["label"], 60)
        report.length(file, f"needs of {place}", check["needs"], 200)
        report.length(file, f"value of {place}", check["value"], 300)
        report.require(
            "\n" not in check["value"] and tolerance > 0,
            "practice-check",
            file,
            f"{place}: the expression has to fit in one line, and the tolerance has to be above zero.",
        )
        for slip in check.get("slips", []):
            report.require(
                abs(slip["value"] - expected) > 2 * tolerance,
                "practice-check",
                file,
                f"{place}: the typical error {slip['value']} is too close to the expected value.",
            )
            texts.append((f"feedback of {name} on {slip['value']}", slip["feedback"]))
    for place, text in texts:
        report.length(file, place, text, 1500)
        for code, message in read_fragment(text).problems:
            report.add(code, file, f"{place}: {message}")


def check_data(package: Package, report: Report) -> None:
    file = "practice/data.json"
    entries = package.data[file]["files"]
    present = {name.removeprefix("practice/") for name in package.files if is_data(name)}
    named = [entry["file"] for entry in entries]
    report.require(
        bool(named) and set(named) == present and len(set(named)) == len(named),
        "practice-data",
        file,
        "Every file in practice/data/ needs exactly one entry, and at least one file is needed.",
    )
    sources = {source["id"]: source for source in package.data["sources.json"]["sources"]}
    for entry in entries:
        name = entry["file"]
        report.length(file, f"title of {name}", entry["title"], 200)
        report.length(file, f"licence of {name}", entry["licence"], 300)
        report.length(file, f"preparation of {name}", entry["preparation"], 1500)
        report.date(file, f"retrieved of {name}", entry["retrieved"])
        for variable in entry["variables"]:
            report.length(file, f"description of {variable['name']}", variable["description"], 300)
        source = sources[entry["source"]]
        report.require(
            source["type"] == "data" and source["open"] and source["read"] != "not_read",
            "practice-data",
            file,
            f"{name} needs an open source of the type data whose documentation was read.",
        )
        content = package.files.get(f"practice/{name}")
        if content is None:
            continue
        header, *lines = content.decode("utf-8").split("\n")
        columns = [column.strip('"') for column in header.split(",")]
        rows = sum(line != "" for line in lines)
        report.require(
            columns == [variable["name"] for variable in entry["variables"]] and rows == entry["rows"],
            "practice-data",
            file,
            f"{name} has {rows} rows and the columns {', '.join(columns)}. The entry has to state the same.",
        )


def check_sheet(package: Package, report: Report) -> None:
    file, sheet = "sheet.md", package.sheet
    names = [name for name, _ in sheet.sections]
    report.require(
        names == list(SHEET_SECTIONS) and not sheet.stray,
        "sheet",
        file,
        f"The cheat sheet needs the headings {', '.join(SHEET_SECTIONS)} in this order and no text before "
        "them.",
    )
    for name, text in sheet.sections:
        if limit := SHEET_SECTIONS.get(name):
            report.length(file, name, text, limit)
    for code, message in sheet.text.problems:
        report.add(code, file, message)
    report.require(
        120 <= sheet.text.words_main <= 450,
        "word-count",
        file,
        f"{sheet.text.words_main} words outside code and references; allowed are 120 to 450.",
    )
    elsewhere = package.taught_elsewhere | set(package.case.claims)
    unknown = [claim for claim in sheet.text.claims if claim not in elsewhere]
    report.require(
        bool(sheet.text.claims) and not unknown,
        "sheet",
        file,
        "The cheat sheet needs at least one supported passage, and it repeats what another part teaches."
        + (f" Only here: {', '.join(unknown)}." if unknown else ""),
    )

    lines = (sheet.code or "").split("\n")
    report.require(
        sheet.code is not None
        and len(lines) <= SHEET_LINES
        and all(len(line) <= SHEET_LINE_LENGTH for line in lines),
        "sheet",
        file,
        f"In R holds one code block with the language r, at most {SHEET_LINES} lines of "
        f"{SHEET_LINE_LENGTH} characters.",
    )
    entries = [line for line in sheet.section("Typical mistakes").split("\n") if line.startswith("- ")]
    report.require(
        2 <= len(entries) <= 5, "sheet", file, "Typical mistakes is a list with two to five entries."
    )
    sources = {source["id"]: source for source in package.data["sources.json"]["sources"]}
    references = sheet.references
    report.require(
        1 <= len(references) <= 4
        and len(set(references)) == len(references)
        and all(sources[name]["read"] != "not_read" for name in references),
        "sheet",
        file,
        "References names one to four different sources that were read.",
    )
    test = package.texts["practice/sheet_test.R"]
    sections = read_sections(test)
    report.require(
        [label for label, _ in sections] == SHEET_TEST
        and "data.table(" in sections[1][1]
        and "results" in sections[1][1],
        "sheet",
        "practice/sheet_test.R",
        'The script needs the sections "## ---- before ----" and "## ---- after ----". The second one '
        "creates the table results.",
    )


# Longest text of a reviewer, in characters
REVIEW_TEXT = 5000


def check_reviews(package: Package, report: Report) -> None:
    file = "reviews.json"
    reviews = package.data.get(file)
    if reviews is None:
        report.add("review-reviewer", file, "The independent review is missing.")
        return
    report.require(
        tuple(reviewer["id"] for reviewer in reviews["reviewers"]) == REVIEWERS,
        "review-reviewer",
        file,
        "Three reviewers are needed in this order: learner, teaching, method.",
    )
    content = content_checksum(package.files)
    for reviewer in reviews["reviewers"]:
        name = reviewer["id"]
        report.date(file, "completed", reviewer["completed"])
        report.length(file, f"approach ({name})", reviewer["approach"], REVIEW_TEXT)
        report.length(file, f"verdict ({name})", reviewer["verdict"], REVIEW_TEXT)
        report.require(
            reviewer["independent"] and reviewer["approved"],
            "review-reviewer",
            file,
            f'The reviewer "{name}" has to be independent and to approve the package.',
        )
        report.require(
            reviewer["content"] == content,
            "review-outdated",
            file,
            f'The content has changed since the reviewer "{name}" judged it. Its checksum is {content}.',
        )
    for artifact in ARTIFACTS:
        for name, criterion in CRITERIA.items():
            ratings = [
                rating
                for rating in reviews["ratings"]
                if rating["artifact"] == artifact and rating["criterion"] == name
            ]
            expected = int(artifact in criterion.artifacts)
            report.require(
                len(ratings) == expected,
                "review-rating",
                file,
                f"Found {len(ratings)} ratings of {name} for {artifact}, but {expected} are needed.",
            )
            for rating in ratings:
                report.length(file, "reason of a rating", rating["reason"], REVIEW_TEXT)
                report.require(
                    criterion.required <= rating["rating"] <= 4,
                    "review-rating",
                    file,
                    f"{name} of {artifact} is rated {rating['rating']}; a release needs at least "
                    f"{criterion.required} of 4.",
                )
    for number, finding in enumerate(reviews["findings"], start=1):
        identifier = finding["id"]
        criterion = CRITERIA[finding["criterion"]]
        report.length(file, f"text of {identifier}", finding["finding"], REVIEW_TEXT)
        report.require(
            identifier == f"F{number}"
            and criterion.reviewer == finding["reviewer"]
            and (finding["settled"] or finding["severity"] == "minor"),
            "review-finding",
            file,
            f"{identifier}: findings are numbered F1, F2 and so on and name a criterion of their reviewer. "
            "For a release, the reviewer has settled every serious finding.",
        )


def check_briefing(text: str, report: Report) -> None:
    headings = [line.rstrip() for line in text.split("\n") if line.startswith("## ")]
    words = count_words(text)
    names = ", ".join(section.removeprefix("## ") for section in BRIEFING_SECTIONS)
    report.require(
        headings == BRIEFING_SECTIONS and 350 <= words <= 1800,
        "tutor-briefing",
        "tutor.md",
        f"The briefing needs the sections {names} in this order and 350 to 1800 words; it has {words}.",
    )
    for found in MARK_TYPO.finditer(text):
        report.require(
            CLAIM_ANYWHERE.fullmatch(found[0]) is not None,
            "passage",
            "tutor.md",
            f"{found[0]} names no statement. Write identifiers such as {{C3}} or {{C3 C7}}.",
        )


def check_verification(verification: dict, report: Report) -> None:
    file = "verification.json"
    report.date(file, "completed", verification["completed"])
    steps = verification["steps"]
    report.require(
        [step["id"] for step in steps] == VERIFICATION_STEPS
        and all(step["result"] != "open" and step["details"].strip() for step in steps),
        "verification-steps",
        file,
        "The steps identity, support, numbers, quiz and structure are needed in this order, each "
        "passed and with details.",
    )


# ------------------------------------------------------------------------------------------------
# Seal
# ------------------------------------------------------------------------------------------------


def checksums(files: dict[str, bytes]) -> dict[str, str]:
    """Checksum of every file except the seal itself."""
    return {
        name: hashlib.sha256(content).hexdigest()
        for name, content in sorted(files.items())
        if name != "seal.json"
    }


def content_checksum(files: dict[str, bytes]) -> str:
    """One checksum for everything that the reviewers judge.

    It is the checksum of the output that `sha256sum` gives for these files in the order of their
    names.
    """
    lines = [f"{checksum}  {name}\n" for name, checksum in checksums(files).items() if name not in RECORDS]
    return hashlib.sha256("".join(lines).encode("utf-8")).hexdigest()


def check_seal(package: Package, report: Report) -> None:
    seal = package.data.get("seal.json")
    if seal is None:
        report.add("seal-missing", "seal.json", "The package is not sealed.")
        return
    report.date("seal.json", "sealed", seal["sealed"])
    actual, expected = checksums(package.files), seal["files"]
    for name in sorted(actual.keys() | expected.keys()):
        if name not in expected:
            report.add("seal-mismatch", "seal.json", f"{name} was added after sealing.")
        elif name not in actual:
            report.add("seal-mismatch", "seal.json", f"{name} was removed after sealing.")
        elif actual[name] != expected[name].lower():
            report.add("seal-mismatch", "seal.json", f"{name} was changed after sealing.")
