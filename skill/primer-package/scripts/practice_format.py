"""Reader and code rules for the R practice of a Primer package.

`primer_format.py` uses this module for the validation, `check_practice.py` for running the code.
The application contains the same rules in Rust (`app/crates/primer-core/src/practice/`).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

BLANK = "____"
WORKED, TASK, OWN_DATA = "worked", "task", "own_data"

LINE_LIMIT = 100
LINES_WITHOUT_COMMENT = 8
BASE_PACKAGES = {"base", "datasets", "grDevices", "graphics", "methods", "stats", "utils"}

LABEL = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
TITLE = re.compile(r'title:\s*(?:"([^"]+)"|([^"\s].*?))\s*')
INLINE_CODE = re.compile(r"`r [^`\n]+`")
SECTION = re.compile(r"## ---- ([a-z0-9-]+) -+")

PLOT = re.compile(
    r"(?:^|[^\w.])(?:plot|barplot|hist|boxplot|curve|matplot|pie|pairs|image|contour|persp|coplot|"
    r"dotchart|stripchart|mosaicplot|ggplot|qplot)\s*\("
)

# The patterns for code work on a text in which every string is replaced by its number.
NAME = re.compile(r"[^\W\d_][\w.]*|\.[^\W\d][\w.]*")
LIBRARY = re.compile(r"(?:^|[^\w.])(library|require)\b(?:\s*\(\s*(?:\"(\d+)\"|([A-Za-z][\w.]*)))?")
NAMESPACE = re.compile(r"([A-Za-z][\w.]*)\s*:::?")
READER = re.compile(
    r"(?:^|[^\w.])(fread|read[._]\w+|readLines|scan)\s*\("
    r"(?:\s*(?:(?:file|input|con)\s*=\s*)?(?:\"(\d+)\"|(my_file)\b))?"
)
FILE_ARGUMENT = re.compile(r"(?<![\w.])(?:file|input|con)\s*=(?!=)")
PROGRAM_ARGUMENT = re.compile(r"(?<![\w.])cmd\s*=(?!=)")
RAW_STRING = re.compile(r"(?:^|[^\w.])[rR][\"']-*[(\[{]")


def read_refused() -> tuple[dict[str, str], frozenset[str]]:
    """Names that no code of a package may use, each with the reason, and packages.

    The list catches mistakes and simple tricks. It does not make foreign code safe, so the
    application also blocks these functions while it runs the code.
    """
    names, packages = {}, set()
    group = ""
    for line in (Path(__file__).parent / "refused.txt").read_text(encoding="utf-8").splitlines():
        if line.endswith(":"):
            group = line.removesuffix(":")
        elif group.startswith("packages"):
            packages.update(line.split())
        else:
            names.update(dict.fromkeys(line.split(), group.removeprefix("names that ")))
    return names, frozenset(packages)


REFUSED_NAMES, REFUSED_PACKAGES = read_refused()


# ------------------------------------------------------------------------------------------------
# Document
# ------------------------------------------------------------------------------------------------


@dataclass
class Step:
    """Code cell of the document."""

    label: str
    kind: str
    code: str
    width: float = 7.0
    height: float = 4.3
    alt: str = ""


@dataclass
class Worksheet:
    """Text and code cells of `practice.Rmd`."""

    title: str = ""
    blocks: list[str | Step] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)

    @property
    def steps(self) -> list[Step]:
        """All code cells in order."""
        return [block for block in self.blocks if isinstance(block, Step)]

    @property
    def texts(self) -> list[str]:
        """All texts in order."""
        return [block for block in self.blocks if isinstance(block, str)]


def chunk_header(line: str) -> str | None:
    """Text between `{r` and `}` of a chunk header."""
    line = line.rstrip()
    if not (line.startswith("```{r") and line.endswith("}")):
        return None
    rest = line[len("```{r") : -1]
    return rest if not rest or rest[0] in " ," else None


def read_worksheet(source: str) -> Worksheet:
    """Reads the document and collects violations of the rules for chunks."""
    sheet = Worksheet()
    lines = source.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    position = 0
    if lines and lines[0].rstrip() == "---":
        position = 1
        while position < len(lines) and lines[position].rstrip() != "---":
            found = TITLE.fullmatch(lines[position])
            if found:
                sheet.title = found[1] or found[2]
            position += 1
        position += 1
    if not sheet.title:
        sheet.problems.append(
            "The document has to start with a header between two --- lines that names the title."
        )

    text: list[str] = []
    in_fence = False

    def finish_text() -> None:
        content = "".join(text)
        text.clear()
        if content.strip():
            sheet.blocks.append(content)

    while position < len(lines):
        line = lines[position]
        position += 1
        fence = line.lstrip().startswith("```")
        if fence and not in_fence and line.lstrip().startswith("```{"):
            header = chunk_header(line)
            if header is None:
                sheet.problems.append(f"This is no chunk of the form ```{{r label}}: {line.strip()}")
                in_fence = True
                continue
            code = []
            closed = False
            while position < len(lines):
                line = lines[position]
                position += 1
                if line.rstrip() == "```":
                    closed = True
                    break
                code.append(line)
            if not closed:
                sheet.problems.append(f'The chunk "{header.strip()}" is not closed.')
            finish_text()
            add_step(sheet, header, "\n".join(code).rstrip())
            continue
        if fence:
            in_fence = not in_fence
        elif not in_fence:
            found = INLINE_CODE.search(line)
            if found:
                sheet.problems.append(f"The application cannot run code inside a text: {found[0]}")
        text.append(line + "\n")
    finish_text()
    return sheet


def add_step(sheet: Worksheet, header: str, code: str) -> None:
    """Adds a code cell and checks its options."""
    label, *options = split_options(header)
    if not LABEL.fullmatch(label):
        sheet.problems.append(
            f"A chunk needs a label in lower-case letters, digits and hyphens: {{r{header}}}"
        )
    if any(step.label == label for step in sheet.steps):
        sheet.problems.append(f'The label "{label}" is used twice.')
    step = Step(label, WORKED, code)
    runs = True
    for option in options:
        name, _, value = (part.strip() for part in option.partition("="))
        if (name, value) == ("exercise", "TRUE") and step.kind == WORKED:
            step.kind = TASK
        elif (name, value) == ("own_data", "TRUE") and step.kind == WORKED:
            step.kind = OWN_DATA
        elif (name, value) == ("eval", "FALSE"):
            runs = False
        elif name in ("fig.width", "fig.height") and is_size(value):
            setattr(step, name.removeprefix("fig."), float(value))
        elif name == "fig.alt" and len(value) >= 2 and value[0] == value[-1] == '"':
            step.alt = value[1:-1]
        else:
            sheet.problems.append(f'The chunk "{label}" has the unsuitable option {option}.')
    if runs != (step.kind == WORKED):
        sheet.problems.append(
            f'The chunk "{label}": tasks and the step for own data need eval=FALSE, worked steps must '
            "not have it."
        )
    if not code.strip():
        sheet.problems.append(f'The chunk "{label}" is empty.')
    sheet.blocks.append(step)


def is_size(value: str) -> bool:
    """Whether a text is a size between 2 and 12 inches."""
    return re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value) is not None and 2 <= float(value) <= 12


def split_options(header: str) -> list[str]:
    """Splits options at commas outside quotation marks."""
    parts = [""]
    quoted = False
    for character in header.strip():
        if character == "," and not quoted:
            parts.append("")
            continue
        quoted ^= character == '"'
        parts[-1] += character
    return [part.strip() for part in parts]


def read_sections(script: str) -> list[tuple[str, str]]:
    """Splits a script at its `## ---- label ----` lines, as knitr does."""
    sections: list[tuple[str, list[str]]] = []
    for line in script.split("\n"):
        found = SECTION.fullmatch(line.rstrip())
        if found:
            sections.append((found[1], []))
        elif sections:
            sections[-1][1].append(line)
    return [(label, "\n".join(lines).strip()) for label, lines in sections]


# ------------------------------------------------------------------------------------------------
# Code
# ------------------------------------------------------------------------------------------------


def has_open_step(code: str) -> bool:
    """Whether a task leaves a whole step to the learner: a line with nothing but the blank."""
    return any(line.strip() == BLANK for line in code.split("\n"))


def draws_a_plot(code: str) -> bool:
    """Whether the code calls a function that starts a plot."""
    return PLOT.search(split_code(code)[0]) is not None


def code_problems(code: str, packages: list[str], files: list[str] | None) -> list[str]:
    """Lists violations of the rules for code. Without `files`, the learner names the file."""
    problems = safety_problems(code, packages, files)
    if not code.lstrip().startswith("#"):
        problems.append("The code has to begin with a comment.")
    long = next((line for line in code.split("\n") if len(line) > LINE_LIMIT), None)
    if long is not None:
        problems.append(f"A line is longer than {LINE_LIMIT} characters: {long.lstrip()[:40]}…")
    if longest_stretch(code) > LINES_WITHOUT_COMMENT:
        problems.append(
            f"More than {LINES_WITHOUT_COMMENT} lines of code follow each other without a comment."
        )
    return problems


def safety_problems(code: str, packages: list[str], files: list[str] | None) -> list[str]:
    """Lists everything that reaches beyond the practice or hides what the code does."""
    skeleton, strings = split_code(code)
    problems = []

    def problem(message: str) -> None:
        if message not in problems:
            problems.append(message)

    for found in NAME.finditer(skeleton):
        before, after = skeleton[: found.start()].rstrip(), skeleton[found.end() :].lstrip()
        # `x$load` is a column, and `load = 1` names an argument
        element = before.endswith(("$", "@"))
        argument = after.startswith("=") and not after.startswith("==")
        if found[0] in REFUSED_NAMES and not element and not argument:
            problem(f"{found[0]} belongs to the functions that {REFUSED_NAMES[found[0]]}.")
    for text in strings:
        if text in REFUSED_NAMES:
            problem(f'"{text}" is the name of a function that the practice does not use.')
        if "://" in text:
            problem(f"The code contains an address: {text[:60]}")
    if RAW_STRING.search(code):
        problem('Raw strings such as r"(…)" are hard to check. Use ordinary quotation marks.')
    if PROGRAM_ARGUMENT.search(skeleton):
        problem("cmd = … starts a program.")

    named = [found[1] for found in NAMESPACE.finditer(skeleton)]
    for found in LIBRARY.finditer(skeleton):
        name = strings[int(found[2])] if found[2] else found[3]
        if name:
            named.append(name)
        else:
            problem(f"{found[1]} needs the name of a package.")
    for name in named:
        if name in REFUSED_PACKAGES:
            problem(f"The package {name} reaches beyond R.")
        elif name not in packages and name not in BASE_PACKAGES:
            problem(f"The package {name} is missing in the list of packages.")

    readers = list(READER.finditer(skeleton))
    for found in readers:
        path = strings[int(found[2])] if found[2] else None
        known = files is None or path in files
        if not (found[3] and files is None) and (path is None or not known):
            place = f'"{path}"' if path is not None else "a file that is not named directly"
            problem(f"{found[1]}() reads {place}. Name a file from data.json in quotation marks.")
    if len(FILE_ARGUMENT.findall(skeleton)) > sum("=" in found[0] for found in readers):
        problem("file = … may only name the data file of a function that reads data.")
    return problems


def longest_stretch(code: str) -> int:
    """Largest number of lines of code in a row without a comment. Empty lines do not count."""
    skeleton, _ = split_code(code)
    longest = current = 0
    for line, bare in zip(code.split("\n"), skeleton.split("\n"), strict=True):
        if line.strip():
            # The skeleton keeps the sign of a comment and drops its text.
            current = 0 if "#" in bare else current + 1
            longest = max(longest, current)
    return longest


def split_code(code: str) -> tuple[str, list[str]]:
    """Separates code and strings.

    In the first result, comments have no text, and each string is replaced by its number, as in
    fread("0"). The number of lines stays the same.
    """
    out: list[str] = []
    strings: list[str] = []
    position = 0
    while position < len(code):
        character = code[position]
        position += 1
        if character == "#":
            end = code.find("\n", position)
            position = len(code) if end < 0 else end
            out.append("#")
        elif character in "\"'":
            text = []
            escaped = False
            while position < len(code):
                inner = code[position]
                position += 1
                if inner == character and not escaped:
                    break
                escaped = inner == "\\" and not escaped
                text.append(inner)
            strings.append("".join(text))
            out.append(f'"{len(strings) - 1}"' + "\n" * strings[-1].count("\n"))
        elif character != "`":  # a name in backticks is still a name
            out.append(character)
    return "".join(out), strings
