"""Reader and code rules for the R practice of a Primer package.

`primer_format.py` uses this module for the validation, `check_practice.py` for running the code.
The application contains the same rules in Rust (`app/crates/primer-core/src/practice/`).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

BLANK = "____"
WORKED, TASK, OWN_DATA = "worked", "task", "own_data"

LINE_LIMIT = 100
LINES_WITHOUT_COMMENT = 8
BASE_PACKAGES = {"base", "datasets", "grDevices", "graphics", "methods", "stats", "tools", "utils"}

LABEL = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
TITLE = re.compile(r'title:\s*(?:"([^"]+)"|([^"\s].*?))\s*')
INLINE_CODE = re.compile(r"`r [^`\n]+`")
SECTION = re.compile(r"## ---- ([a-z0-9-]+) -+")

# Functions that reach beyond the folder of the practice or hide what the code does
FORBIDDEN = re.compile(
    r"(?:^|[^\w.])((?:install|remove|update)\.packages|download\.file|url|socketConnection|browseURL|"
    r"system2?|shell|shell\.exec|setwd|unlink|file\.(?:remove|rename|copy|create)|dir\.create|"
    r"source|sys\.source|eval|parse|load|readRDS|dyn\.load|library\.dynam|quit|q|Sys\.setenv|sink|"
    r"save\.image)\s*\("
)
LIBRARY = re.compile(r"(?:^|[^\w.])(?:library|require)\(\s*([A-Za-z][\w.]*)")
NAMESPACE = re.compile(r"([A-Za-z][\w.]*):::?")
FILE = re.compile(
    r"(?:^|[^\w.])(?:fread|read\.\w+|readLines|scan|file)\(\s*(?:file\s*=\s*)?\"([^\"]*)\""
)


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
    try:
        return 2 <= float(value) <= 12
    except ValueError:
        return False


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


def code_problems(code: str, packages: list[str], files: list[str] | None) -> list[str]:
    """Lists violations of the rules for code. Without `files`, the learner names the file."""
    problems = []
    skeleton = reduce_code(code, keep_strings=False)
    for found in FORBIDDEN.finditer(skeleton):
        problems.append(
            f"{found[1]}() reaches beyond the folder of the practice or hides what the code does."
        )
    for name in dict.fromkeys(LIBRARY.findall(skeleton) + NAMESPACE.findall(skeleton)):
        if name not in packages and name not in BASE_PACKAGES:
            problems.append(f"The package {name} is missing in the list of packages.")
    if files is not None:
        for path in FILE.findall(reduce_code(code, keep_strings=True)):
            if path not in files:
                problems.append(f'The code reads "{path}", which data.json does not list.')

    if not code.lstrip().startswith("#"):
        problems.append("The code has to begin with a comment.")
    long = next((line for line in code.split("\n") if len(line) > LINE_LIMIT), None)
    if long is not None:
        problems.append(f"A line is longer than {LINE_LIMIT} characters: {long.lstrip()[:40]}…")
    if longest_stretch(code, skeleton) > LINES_WITHOUT_COMMENT:
        problems.append(
            f"More than {LINES_WITHOUT_COMMENT} lines of code follow each other without a comment."
        )
    return problems


def longest_stretch(code: str, skeleton: str) -> int:
    """Largest number of lines of code in a row without a comment. Empty lines do not count."""
    longest = current = 0
    for line, bare in zip(code.split("\n"), skeleton.split("\n"), strict=True):
        if line.strip():
            # The skeleton keeps the sign of a comment and drops its text.
            current = 0 if "#" in bare else current + 1
            longest = max(longest, current)
    return longest


def reduce_code(code: str, *, keep_strings: bool) -> str:
    """The code without the text of comments and, on request, of strings. Lines stay the same."""
    out = []
    position = 0
    while position < len(code):
        character = code[position]
        position += 1
        if character == "#":
            end = code.find("\n", position)
            position = len(code) if end < 0 else end
            out.append("#")
        elif character in "\"'":
            out.append('"')
            escaped = False
            while position < len(code):
                inner = code[position]
                position += 1
                if inner == character and not escaped:
                    break
                escaped = inner == "\\" and not escaped
                if keep_strings or inner == "\n":
                    out.append(inner)
            out.append('"')
        elif character != "`":  # a name in backticks is still a name
            out.append(character)
    return "".join(out)
