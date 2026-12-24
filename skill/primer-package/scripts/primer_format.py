"""Rules of the Primer package format (version 1).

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
from dataclasses import dataclass, field
from pathlib import Path

FILES = [
    "package.json",
    "explainer.md",
    "toy/index.html",
    "toy/toy.R",
    "toy/reference.json",
    "case.md",
    "quiz.json",
    "sources.json",
    "claims.json",
    "tutor.md",
    "verification.json",
]
IGNORED_FILES = {"desktop.ini", "Thumbs.db", ".DS_Store"}
MAX_FILE_BYTES = 1024 * 1024
MAX_PACKAGE_BYTES = 5 * 1024 * 1024
BRIEFING_SECTIONS = ["## Misunderstandings", "## Other explanations", "## Toy example", "## Limits"]
VERIFICATION_STEPS = ["identity", "support", "numbers", "quiz", "structure"]
BLOCK_TYPES = {"formal", "example", "pitfall", "check"}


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


NUMBER = "number"  # int or float, but not bool
ANY_OBJECT = "object"
NUMBER_MAP = "number map"
TEXT_MAP = "text map"

SCHEMAS: dict[str, object] = {
    "package.json": {
        "format": str,
        "format_version": int,
        "id": str,
        "version": str,
        "title": str,
        "subtitle": str,
        "field": str,
        "language": str,
        "created": str,
        "learner": {"level": OneOf(("new", "rusty", "experienced")), "note": str},
        "minutes": {"explainer": int, "toy": int, "case": int, "quiz": int},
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
                    )
                ),
                "authors": [str],
                "year": int,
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
                    "status": OneOf(("confirmed",)),
                    "registry": OneOf(
                        ("Crossref", "OpenAlex", "DataCite", "PubMed", "Publisher page")
                    ),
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
                "decimals": Optional_(int),
                "unit": Optional_(str),
                "slips": Optional_([{"value": NUMBER, "feedback": str}]),
                "rubric": Optional_([{"id": str, "criterion": str, "points": int}]),
                "model_answer": Optional_(str),
            }
        ]
    },
    "verification.json": {
        "completed": str,
        "checked_by": OneOf(("separate_agent", "second_pass")),
        "steps": [
            {
                "id": OneOf(tuple(VERIFICATION_STEPS)),
                "result": OneOf(("passed", "passed_with_notes")),
                "details": str,
            }
        ],
        "open_points": [str],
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
                return f"{place} has the unknown field \"{name}\""
        for name, inner in schema.items():
            optional = isinstance(inner, Optional_)
            if name not in value:
                if optional:
                    continue
                return f"{place} lacks the field \"{name}\""
            inner = inner.schema if optional else inner
            problem = structure_problem(value[name], inner, f"{path}.{name}".lstrip("."))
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
    if schema is int:
        valid = isinstance(value, int) and not isinstance(value, bool) and value >= 0
        return None if valid else f"{place} should be a whole number"
    return None if isinstance(value, schema) else f"{place} should be of type {schema.__name__}"


def is_number(value: object) -> bool:
    """Whether a value is a finite number. Python treats True as 1, which is not wanted here."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


# ------------------------------------------------------------------------------------------------
# Text dialect
# ------------------------------------------------------------------------------------------------

CLAIM_LIST = re.compile(r"\{(C[1-9]\d*(?: C[1-9]\d*)*)\}")
CLAIM_ANYWHERE = re.compile(r"\{(C[1-9]\d*(?:[ ,;]+C[1-9]\d*)*)\}")
RAW_HTML = re.compile(
    r"<(?:[A-Za-z][A-Za-z0-9-]*(?:\s[^<>]*)?/?|/[A-Za-z][A-Za-z0-9-]*\s*|!--.*?--|![A-Za-z][^>]*|\?.*?\?)>",
    re.DOTALL,
)
SECTION_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.*?)[ \t]*$", re.MULTILINE)
HEADING_ID = re.compile(r"[ \t]*\{#([^}\s]+)\}$")
WORD = re.compile(r"[^\W_]+(?:[\u2019'\-.,][^\W_]+)*")
OPEN_MARK, CLOSE_MARK = "\u2e28", "\u2e29"


@dataclass
class Document:
    """Everything the rules need to know about a text."""

    sections: dict[str, str] = field(default_factory=dict)
    claims: list[str] = field(default_factory=list)
    images: list[str] = field(default_factory=list)
    problems: list[tuple[str, str]] = field(default_factory=list)
    words_main: int = 0
    words_formal: int = 0


def count_words(text: str) -> int:
    """Counts words without formulas, identifiers and link targets."""
    text = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
    text = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.DOTALL)
    text = re.sub(r"\$[^$\n]+\$", " ", text)
    text = re.sub(r"\{[^}\n]*\}", " ", text)
    text = re.sub(r"\]\([^)\n]*\)", " ", text)
    return len(WORD.findall(text))


def read_document(source: str) -> Document:
    """Reads `explainer.md` or `case.md`."""
    document = Document()
    for kind, text in split_blocks(source, document):
        if kind == "formal":
            document.words_formal += count_words(text)
        else:
            document.words_main += count_words(text)
        read_text(text, document, fragment=False)
    return document


def fragment_problems(source: str) -> list[tuple[str, str]]:
    """Checks the text of a quiz question, a hint or similar."""
    document = Document()
    read_text(source, document, fragment=True)
    return document.problems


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
        name, _, title = rest.partition(" ")
        if name not in BLOCK_TYPES:
            problem(f'"{name}" is not a block type. Use formal, example, pitfall or check.')
        elif name != "check" and not title.strip():
            problem(f'The block "{name}" needs a title.')
        kind = name if name in BLOCK_TYPES else "unknown"

    for line in source.splitlines(keepends=True):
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


def read_text(source: str, document: Document, *, fragment: bool) -> None:
    """Checks passages, links, images, headings and HTML of a text without blocks."""

    def problem(code: str, message: str) -> None:
        document.problems.append((code, message))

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
            end = skip_math(source, position)
            plain.append(" x " if end > position + 1 else "$")
            position = end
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
                    if fragment:
                        problem("passage", "This text cannot contain supported passages.")
                    spans.append((start, found.end()))
                    for claim in found[1].split(" "):
                        if claim not in document.claims:
                            document.claims.append(claim)
                position = found.end()
                continue
            if start is not None and source.startswith("(", position + 1):
                target = re.match(r"\(\s*<?([^\s)>]*)", source[position + 1 :])[1]
                if start > 0 and source[start - 1] == "!":
                    check_image(target, document, fragment)
                elif not target.startswith("https://"):
                    problem("link", f"Links must start with https://: {target[:80]}")
        elif character == "{":
            found = CLAIM_ANYWHERE.match(source, position)
            if found:
                problem(
                    "passage",
                    f"{found[0]} has to follow directly after a passage in square brackets.",
                )
        plain.append(character)
        position += 1

    text = "".join(plain)
    for found in RAW_HTML.finditer(text):
        problem("raw-html", f"HTML is not allowed: {found[0][:60]}")
    for found in HEADING.finditer(text):
        check_heading(len(found[1]), found[2], document, fragment)


def check_image(target: str, document: Document, fragment: bool) -> None:
    """Checks the path of an image."""
    if fragment:
        document.problems.append(("image", "This text cannot contain images."))
    if re.fullmatch(r"figures/[^./\\][^/\\]*\.(?:svg|png)", target):
        document.images.append(target)
    else:
        document.problems.append(
            ("image", f"Images must lie in figures/ as .svg or .png: {target[:80]}")
        )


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
        problem(
            f'Start with second-level headings; the application shows the title: "{title}"'
        )
    elif level == 2 and not found:
        problem(f'The heading "{title}" needs an identifier such as {{#binary}}.')
    elif level == 2:
        identifier = found[1]
        if not SECTION_ID.fullmatch(identifier):
            problem(
                f'Section identifiers use lower-case letters, digits and hyphens: "{identifier}"'
            )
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


def skip_math(source: str, start: int) -> int:
    """Returns the position after a formula, or after the dollar sign if it starts none."""
    if source.startswith("$$", start):
        end = source.find("$$", start + 2)
        return start + 2 if end < 0 else end + 2
    if source[start + 1 : start + 2].isspace() or start + 1 >= len(source):
        return start + 1
    previous = " "
    for position in range(start + 1, len(source)):
        character = source[position]
        if character == "\n" and re.match(r"[ \t]*\n", source[position + 1 :]):
            break
        if character == "$" and previous != "\\" and not previous.isspace():
            return position + 1
        previous = character
    return start + 1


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


def belongs_to_format(name: str) -> bool:
    """Whether a path belongs to the package format."""
    return (
        name in FILES
        or name == "seal.json"
        or re.fullmatch(r"figures/[^./\\][^/\\]*\.(?:svg|png)", name) is not None
    )


def read_files(folder: Path) -> tuple[dict[str, bytes], list[Issue]]:
    """Reads all files of the folder and reports files that do not belong there."""
    files: dict[str, bytes] = {}
    issues: list[Issue] = []
    total = 0
    for path in sorted(folder.rglob("*")):
        name = path.relative_to(folder).as_posix()
        if path.name in IGNORED_FILES or (path.is_dir() and name in {"toy", "figures"}):
            continue
        parent = name.rpartition("/")[0]
        if parent not in {"", "toy", "figures"}:
            continue  # the unexpected folder itself is reported
        if path.is_symlink() or not path.is_file() or not belongs_to_format(name):
            issues.append(
                Issue("unexpected-file", name, "This file is not part of the package format.")
            )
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


def load(folder: Path) -> tuple[Package | None, list[Issue]]:
    """Reads a package. It is None if a file cannot be read or a reference leads nowhere."""
    files, issues = read_files(folder)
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
            issues.append(
                Issue("encoding", name, "Save the file as UTF-8 without a byte order mark.")
            )
            continue
        if "\r" in text:
            issues.append(Issue("encoding", name, "Use LF line endings."))
            continue
        texts[name] = text
        if name in SCHEMAS:
            try:
                value = json.loads(text)
            except json.JSONDecodeError as error:
                issues.append(Issue("invalid-json", name, str(error)))
                continue
            problem = structure_problem(value, SCHEMAS[name])
            if problem:
                issues.append(Issue("invalid-json", name, problem[0].upper() + problem[1:] + "."))
                continue
            data[name] = value
    if issues:
        return None, issues

    package = Package(
        folder,
        files,
        texts,
        data,
        read_document(texts["explainer.md"]),
        read_document(texts["case.md"]),
    )
    issues = check_id(package) + check_references(package)
    return (None, issues) if issues else (package, [])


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
            unknown(
                "quiz.json", f'{identifier} refers to the unknown section "{question["review"]}".'
            )
    for question in questions:
        message = field_problem(question)
        if message:
            issues.append(Issue("question-fields", "quiz.json", f"{question['id']}: {message}"))
    return issues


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
    r"<(?:img|audio|video|source)\b[^>]*\ssrc\s*=\s*[\"']?(?:https?:)?//|"
    r"\burl\(\s*[\"']?(?:https?:)?//",
    re.IGNORECASE,
)
TOY_MODEL = re.compile(
    r"<script\b[^>]*\bid\s*=\s*[\"']toy-model[\"'][^>]*>(.*?)</script>", re.DOTALL
)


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


def validate(folder: Path | str, *, with_seal: bool = True) -> list[Issue]:
    """Checks a package folder against all rules."""
    package, issues = load(Path(folder))
    if package is None:
        return issues
    report = Report()
    check_manifest(package.data["package.json"], report)
    check_texts(package, report)
    check_sources(package.data["sources.json"]["sources"], report)
    check_claims(package, report)
    check_quiz(package, report)
    check_toy(package, report)
    check_briefing(package.texts["tutor.md"], report)
    check_verification(package.data["verification.json"], report)
    if with_seal:
        check_seal(package, report)
    return report.issues


def check_manifest(manifest: dict, report: Report) -> None:
    file = "package.json"
    report.require(
        manifest["format"] == "primer-package" and manifest["format_version"] == 1,
        "manifest-format",
        file,
        'format must be "primer-package" and format_version must be 1.',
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
    minutes = list(manifest["minutes"].values())
    report.require(
        40 <= sum(minutes) <= 80 and all(part > 0 for part in minutes),
        "minutes",
        file,
        f"The parts take {sum(minutes)} minutes; 40 to 80 are allowed.",
    )
    goals = manifest["goals"]
    report.require(
        3 <= len(goals) <= 5,
        "goals",
        file,
        f"There are {len(goals)} learning goals; three to five are allowed.",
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
    report.require(
        bool(manifest["scope"]["includes"]), "text-length", file, "scope.includes is empty."
    )
    for exclusion in manifest["scope"]["excludes"]:
        report.length(file, "excluded topic", exclusion["topic"], 120)
        report.length(file, "reason for exclusion", exclusion["reason"], 300)
    follow_ups = manifest["follow_ups"]
    report.require(
        2 <= len(follow_ups) <= 6,
        "follow-ups",
        file,
        f"There are {len(follow_ups)} follow-up topics; two to six are allowed.",
    )
    for follow_up in follow_ups:
        report.length(file, "follow-up title", follow_up["title"], 100)
        report.length(file, "follow-up reason", follow_up["why"], 300)


def check_texts(package: Package, report: Report) -> None:
    for file, document, low, high in [
        ("explainer.md", package.explainer, 900, 1800),
        ("case.md", package.case, 450, 1100),
    ]:
        for code, message in document.problems:
            report.add(code, file, message)
        for image in document.images:
            report.require(
                image in package.files, "image", file, f"The image {image} is missing."
            )
        report.require(
            low <= document.words_main <= high and document.words_formal <= 700,
            "word-count",
            file,
            f"{document.words_main} words outside and {document.words_formal} inside formal blocks; "
            f"allowed are {low} to {high} and at most 700.",
        )


def check_sources(sources: list[dict], report: Report) -> None:
    file = "sources.json"
    for source in sources:
        identifier = source["id"]
        report.require(
            bool(source["authors"]) and all(author.strip() for author in source["authors"]),
            "text-length",
            file,
            f"{identifier} has no authors.",
        )
        report.length(file, f"title of {identifier}", source["title"], 400)
        report.length(file, f"used_for of {identifier}", source["used_for"], 400)
        report.date(file, f"identity.checked of {identifier}", source["identity"]["checked"])
        doi, url = source.get("doi"), source.get("url")
        report.require(
            (doi is not None or url is not None)
            and (doi is None or DOI.fullmatch(doi) is not None)
            and (url is None or re.fullmatch(r"https://\S*", url) is not None),
            "source-address",
            file,
            f"{identifier} needs a DOI such as 10.1000/xyz or an address that starts with https://.",
        )
    read = {source["type"] for source in sources if source["read"] != "not_read"}
    for kinds, name in [
        ({"textbook", "handbook"}, "textbook or handbook"),
        ({"methods"}, "methods paper"),
        ({"teaching", "software"}, "teaching resource or software documentation"),
        ({"application", "policy"}, "application or policy document"),
    ]:
        report.require(
            bool(read & kinds), "source-mix", file, f"The package has no {name} that was read."
        )


def check_claims(package: Package, report: Report) -> None:
    file = "claims.json"
    claims = package.data["claims.json"]["claims"]
    reading = {
        source["id"]: source["read"] for source in package.data["sources.json"]["sources"]
    }
    used = set(package.explainer.claims) | set(package.case.claims)
    for question in package.data["quiz.json"]["questions"]:
        used.update(question["claims"])
    for claim in claims:
        identifier = claim["id"]
        report.length(file, f"text of {identifier}", claim["text"], 500)
        report.date(file, f"checked of {identifier}", claim["checked"])
        report.require(
            bool(claim["support"])
            and all(support["locator"].strip() for support in claim["support"]),
            "claim-support",
            file,
            f"{identifier} needs a source with an exact place.",
        )
        for support in claim["support"]:
            report.require(
                reading[support["source"]] != "not_read",
                "unread-source",
                file,
                f"{identifier} rests on {support['source']}, which was not read.",
            )
        report.require(
            claim["basis"] != "computed" or bool(claim.get("note", "").strip()),
            "computed-note",
            file,
            f"{identifier} is a calculated value and needs a note on the calculation.",
        )
        report.require(
            identifier in used, "unused-claim", file, f"{identifier} is not used in any part."
        )
    positions = [
        {support["source"] for support in claim["support"]}
        for claim in claims
        if claim["kind"] == "position"
    ]
    opposed = any(
        first.isdisjoint(second)
        for index, first in enumerate(positions)
        for second in positions[index + 1 :]
    )
    report.require(
        not positions or opposed,
        "position-pair",
        file,
        "A disputed position needs at least one other position that rests on different sources.",
    )


def check_quiz(package: Package, report: Report) -> None:
    file = "quiz.json"
    questions = package.data["quiz.json"]["questions"]
    core = [question for question in questions if question["set"] == "core"]
    refresh = [question for question in questions if question["set"] == "refresh"]
    kinds = {
        kind: sum(question["type"] == kind for question in core)
        for kind in ("choice", "number", "text")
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
        check_question(question, report)


def check_question(question: dict, report: Report) -> None:
    file = "quiz.json"
    identifier = question["id"]
    texts = [
        (f"{identifier} prompt", question["prompt"]),
        (f"{identifier} explanation", question["explanation"]),
        *((f"{identifier} hint", hint) for hint in question["hints"]),
    ]
    report.require(
        1 <= len(question["hints"]) <= 3, "hints", file, f"{identifier} needs one to three hints."
    )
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
            tolerance > 0
            and decimals <= 6
            and abs(rounded - answer) <= tolerance * (1 + 1e-9),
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
        texts.extend(
            (f"{identifier} criterion {entry['id']}", entry["criterion"]) for entry in rubric
        )
        texts.append((f"{identifier} model answer", question["model_answer"]))
    for name, text in texts:
        report.length(file, name, text, 1500)
        for code, message in fragment_problems(text):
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


def check_briefing(text: str, report: Report) -> None:
    headings = [line.rstrip() for line in text.splitlines() if line.startswith("## ")]
    words = count_words(text)
    names = ", ".join(section.removeprefix("## ") for section in BRIEFING_SECTIONS)
    report.require(
        headings == BRIEFING_SECTIONS and 300 <= words <= 900,
        "tutor-briefing",
        "tutor.md",
        f"The briefing needs the sections {names} in this order and 300 to 900 words; it has {words}.",
    )


def check_verification(verification: dict, report: Report) -> None:
    file = "verification.json"
    report.date(file, "completed", verification["completed"])
    steps = verification["steps"]
    report.require(
        [step["id"] for step in steps] == VERIFICATION_STEPS
        and all(step["details"].strip() for step in steps),
        "verification-steps",
        file,
        "The steps identity, support, numbers, quiz and structure are needed in this order, each "
        "with details.",
    )
    for point in verification["open_points"]:
        report.length(file, "open point", point, 600)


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


def check_seal(package: Package, report: Report) -> None:
    seal = package.data.get("seal.json")
    if seal is None:
        report.add("seal-missing", "seal.json", "The package is not sealed.")
        return
    actual, expected = checksums(package.files), seal["files"]
    for name in sorted(actual.keys() | expected.keys()):
        if name not in expected:
            report.add("seal-mismatch", "seal.json", f"{name} was added after sealing.")
        elif name not in actual:
            report.add("seal-mismatch", "seal.json", f"{name} was removed after sealing.")
        elif actual[name] != expected[name].lower():
            report.add("seal-mismatch", "seal.json", f"{name} was changed after sealing.")
