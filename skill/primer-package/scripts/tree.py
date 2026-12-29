"""Checks the skill tree and prints it.

    python tree.py PACKAGES_FOLDER
    python tree.py PACKAGES_FOLDER --place ID    what surrounds one primer, for its author

`tree.json` in this folder orders all primers by area and section and says what each one builds on.
`terms.json` holds the words, symbols and conventions that the primers share. `references/tree.md`
explains how both grow, and the last sections of `references/package-format.md` define their fields.

A problem has to be solved, because the application or a learner would stumble over it. A suggestion is
a place that deserves a look: a method without a link, a word that the other primers do not use, a
section that nobody has read as a whole.

Exit code: 0 the tree is in order, 1 there are problems.
"""

from __future__ import annotations

import argparse
import re
import sys
import textwrap
from collections import Counter, defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

from check_style import readable
from primer_format import (
    PRIMER,
    Document,
    Optional_,
    is_valid_id,
    load_json,
    read_text,
    structure_problem,
)

TREE = {
    "next": [str],
    "areas": [
        {
            "id": str,
            "title": str,
            "description": str,
            "sections": [
                {
                    "id": str,
                    "title": str,
                    "question": str,
                    "read": Optional_(str),
                    "primers": [
                        {
                            "id": str,
                            "title": str,
                            "why": str,
                            "builds_on": [str],
                            "after": Optional_([str]),
                            "overview": Optional_(bool),
                            "also": Optional_([str]),
                        }
                    ],
                }
            ],
        }
    ],
}
TERMS = {
    "terms": [
        {
            "term": str,
            "symbol": Optional_(str),
            "meaning": str,
            "home": Optional_(str),
            "avoid": Optional_([str]),
        }
    ],
    "conventions": [{"sections": [str], "rule": str}],
}
LIMITS = {"title": 80, "description": 160, "question": 120, "why": 200, "meaning": 240, "rule": 400}
SECTION = (3, 8)  # primers in a section that asks one question of a good size
TOGETHER = 3  # so many released primers make a section that somebody has to read as a whole
OPENING = 280  # characters that show how a part begins
RELEASED, PREPARING, PLANNED = "released", "in preparation", "planned"
PROSE = ("explainer.md", "case.md", "sheet.md")


# ------------------------------------------------------------------------------------------------
# Tree, terms and packages
# ------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Package:
    """What the tree needs to know about a package."""

    folder: Path

    @property
    def state(self) -> str:
        """What a learner can do with it."""
        if not (self.folder / "package.json").exists():
            return PLANNED
        return RELEASED if (self.folder / "seal.json").exists() else PREPARING

    @cached_property
    def manifest(self) -> dict:
        return load_json(self.folder / "package.json")

    @cached_property
    def texts(self) -> dict[str, str]:
        """Everything that a learner reads, by file."""
        paths = [path for path in self.folder.rglob("*") if path.suffix in (".md", ".Rmd", ".json")]
        records = ("reviews.json", "verification.json", "seal.json")
        return {
            path.relative_to(self.folder).as_posix(): path.read_text(encoding="utf-8")
            for path in sorted(paths)
            if path.name not in records
        }

    def text(self, name: str) -> str:
        """One file. In a package that is still being written, some may be missing."""
        return self.texts.get(name, "")

    @cached_property
    def sections(self) -> dict[str, str]:
        """Sections of the explainer: identifier and heading."""
        document = Document()
        read_text(self.text("explainer.md"), document, fragment=False)
        return document.sections

    def links(self, name: str) -> set[str]:
        """Primers to which a file links."""
        return {target for target, _ in PRIMER.findall(self.text(name))}

    @property
    def data(self) -> list[str]:
        """Titles of the data in the practice. They show from which countries the examples come."""
        path = self.folder / "practice" / "data.json"
        return [file["title"] for file in load_json(path)["files"]] if path.exists() else []


class Tree:
    """The skill tree with its terms and the packages beside it."""

    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self.content = load_json(folder / "tree.json")
        path = folder / "terms.json"
        self.vocabulary = load_json(path) if path.exists() else {"terms": [], "conventions": []}
        self.packages = {path.parent.name: Package(path.parent) for path in folder.glob("*/package.json")}

    @property
    def areas(self) -> list[dict]:
        return self.content["areas"]

    @property
    def sections(self) -> list[dict]:
        return [section for area in self.areas for section in area["sections"]]

    @cached_property
    def primers(self) -> dict[str, dict]:
        """All primers by identifier, in the order of the tree."""
        return {primer["id"]: primer for section in self.sections for primer in section["primers"]}

    @cached_property
    def homes(self) -> set[str]:
        """Primers that explain at least one shared term."""
        return {term.get("home", "").partition("#")[0] for term in self.vocabulary["terms"]}

    def state(self, name: str) -> str:
        return self.packages[name].state if name in self.packages else PLANNED

    def place(self, name: str) -> tuple[dict, dict]:
        """Area and section of a primer."""
        return next(
            (area, section)
            for area in self.areas
            for section in area["sections"]
            if any(primer["id"] == name for primer in section["primers"])
        )

    def below(self, name: str) -> set[str]:
        """Everything on which a primer builds, directly or through others."""
        found: set[str] = set()
        waiting = list(self.primers[name]["builds_on"]) if name in self.primers else []
        while waiting:
            entry = waiting.pop()
            if entry not in found and entry in self.primers:
                found.add(entry)
                waiting += self.primers[entry]["builds_on"]
        return found

    def successors(self, name: str) -> list[str]:
        """Primers that build directly on this one."""
        return [primer["id"] for primer in self.primers.values() if name in primer["builds_on"]]

    def siblings(self, name: str) -> list[str]:
        """The other primers of the same section."""
        return [primer["id"] for primer in self.place(name)[1]["primers"] if primer["id"] != name]

    def neighbours(self, name: str) -> list[str]:
        """Foundations, primers that help, those that build on this one, and the rest of the section."""
        if name not in self.primers:
            return []
        primer = self.primers[name]
        lists = (primer["builds_on"], primer.get("after", []), self.successors(name), self.siblings(name))
        return list(dict.fromkeys(entry for entries in lists for entry in entries))


# ------------------------------------------------------------------------------------------------
# Problems
# ------------------------------------------------------------------------------------------------


def problems(tree: Tree) -> Iterator[str]:
    """Everything that is wrong in the two files, and links that lead nowhere."""
    for name, content, schema in (
        ("tree.json", tree.content, TREE),
        ("terms.json", tree.vocabulary, TERMS),
    ):
        if problem := structure_problem(content, schema):
            yield f"{name}: {problem}"
            return
    yield from wrong_entries(tree)
    yield from wrong_foundations(tree)
    yield from wrong_helpers(tree)
    yield from wrong_overviews(tree)
    yield from wrong_order(tree)
    yield from wrong_terms(tree)
    yield from wrong_links(tree)


def too_long(entry: dict, name: str) -> Iterator[str]:
    """Texts that are missing or longer than the pages have room for."""
    for text, limit in LIMITS.items():
        if text in entry and not 0 < len(entry[text].strip()) <= limit:
            yield f"{name}: {text} needs 1 to {limit} characters"


def titles_of(primer: dict) -> list[str]:
    """Its title, and other titles under which packages recommend it."""
    return [primer["title"], *primer.get("also", [])]


def repeated(names: list[str]) -> Iterator[tuple[str, int]]:
    yield from ((name, count) for name, count in Counter(names).items() if count > 1)


def wrong_entries(tree: Tree) -> Iterator[str]:
    primers = [primer for section in tree.sections for primer in section["primers"]]
    for entries in (tree.areas, tree.sections, primers):
        for entry in entries:
            if not is_valid_id(entry["id"]):
                yield f'"{entry["id"]}" is not a valid identifier'
            yield from too_long(entry, entry["id"])
        yield from (
            f"{name} stands there {count} times"
            for name, count in repeated([entry["id"] for entry in entries])
        )
    yield from (f"{area['id']} has no section" for area in tree.areas if not area["sections"])
    yield from (f"{section['id']} has no primer" for section in tree.sections if not section["primers"])
    titles = [title.casefold() for primer in primers for title in titles_of(primer)]
    yield from (f'"{title}" is the title of {count} primers' for title, count in repeated(titles))
    for section in tree.sections:
        if "read" in section and not re.fullmatch(r"\d{4}-\d\d-\d\d", section["read"]):
            yield f"{section['id']}: read needs a date such as 2027-01-31"
    for name, package in sorted(tree.packages.items()):
        if name not in tree.primers:
            yield f"The package {name} has no place in the tree"
        elif package.manifest["title"] != tree.primers[name]["title"]:
            yield (
                f'{name} is called "{tree.primers[name]["title"]}" in the tree '
                f'and "{package.manifest["title"]}" in its package'
            )


def circle(tree: Tree, start: str) -> list[str] | None:
    """A way from a primer through its foundations back to itself."""
    ways = [[start]]
    seen = set()
    while ways:
        way = ways.pop()
        for name in tree.primers[way[-1]]["builds_on"]:
            if name == start:
                return way
            if name in tree.primers and name not in seen:
                seen.add(name)
                ways.append([*way, name])
    return None


def wrong_foundations(tree: Tree) -> Iterator[str]:
    in_circles: set[str] = set()
    for name, primer in tree.primers.items():
        yield from (f"{name} names {entry} {count} times" for entry, count in repeated(primer["builds_on"]))
        for entry in primer["builds_on"]:
            if entry not in tree.primers:
                yield f"{name} builds on {entry}, which is not in the tree"
        if name not in in_circles and (way := circle(tree, name)):
            in_circles.update(way)
            yield f"Nobody could open these primers, because they wait for each other: {', '.join(way)}"
    if in_circles:
        return
    for name, primer in tree.primers.items():
        for entry in primer["builds_on"]:
            through = [
                other for other in primer["builds_on"] if other != entry and entry in tree.below(other)
            ]
            if through:
                yield (
                    f"{name} builds on {entry} already through {through[0]}. "
                    "Only direct foundations belong there."
                )


def wrong_helpers(tree: Tree) -> Iterator[str]:
    """Primers that help are no foundations, and they stand before the one that names them."""
    for name, primer in tree.primers.items():
        siblings = [entry["id"] for entry in tree.place(name)[1]["primers"]]
        for entry in primer.get("after", []):
            if entry not in tree.primers:
                yield f"{name} comes best after {entry}, which is not in the tree"
            elif entry == name or entry in tree.below(name):
                yield f"{name} comes best after {entry}, but it builds on it or is the same primer"
            elif entry in siblings and siblings.index(entry) > siblings.index(name):
                yield f"{name} comes best after {entry} and stands before it"


def wrong_overviews(tree: Tree) -> Iterator[str]:
    """A section has at most one overview. It comes first and locks nothing."""
    for section in tree.sections:
        names = [primer["id"] for primer in section["primers"] if primer.get("overview")]
        if len(names) > 1:
            yield f"{section['id']} has {len(names)} overviews: {', '.join(names)}"
        elif names and names[0] != section["primers"][0]["id"]:
            yield f"{names[0]} is the overview of {section['id']} and does not come first"
        for name in names:
            if waiting := tree.successors(name):
                yield f"{', '.join(waiting)} builds on the overview {name}, which should lock nothing"


def wrong_order(tree: Tree) -> Iterator[str]:
    """Foundations stand before the primers that need them, in a section and among the next ones."""
    known = tree.primers
    for section in tree.sections:
        yield from foundations_first([primer["id"] for primer in section["primers"]], tree, section["id"])
    coming = tree.content["next"]
    yield from (f"next names {name} {count} times" for name, count in repeated(coming))
    yield from (f"next names {name}, which is not in the tree" for name in coming if name not in known)
    yield from (f"next names {name}, which has a package" for name in coming if name in tree.packages)
    yield from foundations_first([name for name in coming if name in known], tree, "next")


def foundations_first(names: list[str], tree: Tree, where: str) -> Iterator[str]:
    for position, name in enumerate(names):
        for later in names[position + 1 :]:
            if later in tree.below(name):
                yield f"{where}: {name} builds on {later} and stands before it"


def wrong_terms(tree: Tree) -> Iterator[str]:
    terms = tree.vocabulary["terms"]
    for entry in terms:
        yield from too_long(entry, f'The term "{entry["term"]}"')
        name, _, section = entry.get("home", "").partition("#")
        if name and name not in tree.primers:
            yield f'The term "{entry["term"]}" has its home in {name}, which is not in the tree'
        elif section and name in tree.packages and section not in tree.packages[name].sections:
            yield f'The term "{entry["term"]}" has its home in {name}#{section}, which does not exist'
    names = [entry["term"].casefold() for entry in terms]
    yield from (f'The term "{name}" stands there {count} times' for name, count in repeated(names))
    users = defaultdict(list)
    for entry in terms:
        users[entry.get("symbol", "")].append(entry["term"])
    for symbol, sharing in users.items():
        if symbol and len(sharing) > 1:
            yield f"{symbol} stands for several terms: {', '.join(sharing)}"
    for name, package in sorted(tree.packages.items()):
        if name in tree.primers and name not in tree.homes and package.state == RELEASED:
            yield f"terms.json has no term with its home in {name}, so nobody notices a missing link to it"
    sections = {section["id"] for section in tree.sections}
    for entry in tree.vocabulary["conventions"]:
        yield from too_long(entry, "A convention")
        yield from (
            f"A convention names the section {name}, which is not in the tree"
            for name in entry["sections"]
            if name not in sections
        )


def wrong_links(tree: Tree) -> Iterator[str]:
    """Links in the packages to primers or sections that do not exist."""
    for name, package in sorted(tree.packages.items()):
        for file, text in package.texts.items():
            for target, section in sorted(set(PRIMER.findall(text))):
                if target not in tree.packages:
                    yield f"{name}, {file}: the link leads to {target}, which has no package"
                elif section and section not in tree.packages[target].sections:
                    yield f"{name}, {file}: the link leads to {target}#{section}, which does not exist"


# ------------------------------------------------------------------------------------------------
# Suggestions
# ------------------------------------------------------------------------------------------------


def suggestions(tree: Tree) -> dict[str, list[str]]:
    """Places that deserve a look, by kind."""
    kinds = {
        "Links": missing_links(tree),
        "Words": other_words(tree),
        "Foundations that are only planned": gaps(tree),
        "Follow-up topics without a place in the tree": loose_ends(tree),
        "Sections": shapes(tree),
    }
    return {kind: found for kind, entries in kinds.items() if (found := list(entries))}


def mentions(text: str, words: str) -> bool:
    """Whether a text contains a term. Capitals matter if the term has some."""
    flags = re.IGNORECASE if words == words.casefold() else re.NOFLAG
    pattern = r"\s+".join(re.escape(word) for word in words.split())
    return re.search(rf"(?<![\w-]){pattern}(?:s|es)?(?![\w-])", text, flags) is not None


def missing_links(tree: Tree) -> Iterator[str]:
    """Released primers that a text names or builds on without a link."""
    for name, package in sorted(tree.packages.items()):
        for entry in tree.primers.get(name, {"builds_on": []})["builds_on"]:
            if tree.state(entry) == RELEASED and entry not in package.links("explainer.md"):
                yield f"{name}, explainer.md: no link to its foundation {entry}"
        for file in PROSE:
            text, linked = readable(package.text(file)), package.links(file)
            found = defaultdict(list)
            for term in tree.vocabulary["terms"]:
                home = term.get("home", "").partition("#")[0]
                elsewhere = home != name and tree.state(home) == RELEASED and home not in linked
                if elsewhere and mentions(text, term["term"]):
                    found[home].append(term["term"])
            for home, terms in found.items():
                words = " and ".join(f'"{term}"' for term in terms)
                yield f"{name}, {file}: {words} without a link to {home}"


def other_words(tree: Tree) -> Iterator[str]:
    """Words that the primers have agreed to avoid."""
    for name, package in sorted(tree.packages.items()):
        for file in PROSE:
            text = readable(package.text(file))
            for term in tree.vocabulary["terms"]:
                for word in term.get("avoid", []):
                    if mentions(text, word):
                        yield f'{name}, {file}: "{word}", the other primers say "{term["term"]}"'


def gaps(tree: Tree) -> Iterator[str]:
    """What a learner cannot learn here yet, although a primer builds on it."""
    needed = defaultdict(list)
    for name in tree.primers:
        if tree.state(name) == RELEASED or name in tree.content["next"]:
            for entry in tree.primers[name]["builds_on"]:
                if tree.state(entry) == PLANNED:
                    needed[entry].append(name)
    for entry, names in needed.items():
        coming = " (among the next ones)" if entry in tree.content["next"] else ""
        yield f"{entry}{coming}, needed by {', '.join(names)}"


def loose_ends(tree: Tree) -> Iterator[str]:
    """Topics that a package recommends and that the application cannot connect, because no primer has
    this title."""
    titles = {title.casefold() for primer in tree.primers.values() for title in titles_of(primer)}
    named = defaultdict(list)
    for name, package in sorted(tree.packages.items()):
        for topic in package.manifest["follow_ups"]:
            if topic["title"].casefold() not in titles:
                named[topic["title"]].append(name)
    yield from (f"{title}, named by {', '.join(names)}" for title, names in named.items())


def shapes(tree: Tree) -> Iterator[str]:
    """Sections that are too small or too large, or that nobody has read as a whole."""
    for section in tree.sections:
        names = [primer["id"] for primer in section["primers"]]
        if len(names) < SECTION[0]:
            yield f"{section['id']} has {len(names)} of at least {SECTION[0]} primers. Which one is missing?"
        if len(names) > SECTION[1]:
            yield f"{section['id']} has {len(names)} primers. Does it ask more than one question?"
        sealed = [
            load_json(tree.folder / name / "seal.json")["sealed"]
            for name in names
            if tree.state(name) == RELEASED
        ]
        read = section.get("read", "")
        if len(sealed) >= TOGETHER and max(sealed) > read:
            since = f"since {read}" if read else "yet"
            yield f"{section['id']}: nobody has read its {len(sealed)} released primers together {since}"


# ------------------------------------------------------------------------------------------------
# Output
# ------------------------------------------------------------------------------------------------


def print_tree(tree: Tree) -> None:
    for area in tree.areas:
        print(f"\n{area['title']} ({area['id']})")
        for section in area["sections"]:
            print(f"\n  {section['title']} ({section['id']}): {section['question']}")
            for primer in section["primers"]:
                name = primer["id"]
                kind = ", overview" if primer.get("overview") else ""
                print(f"    {tree.state(name):<15}{primer['title']} ({name}{kind})")
                if primer["builds_on"]:
                    print(f"{'':19}builds on {', '.join(primer['builds_on'])}")
                if primer.get("after"):
                    print(f"{'':19}best after {', '.join(primer['after'])}")
                for title in tree.packages[name].data if name in tree.packages else []:
                    print(f"{'':19}data: {title}")
    print("\nNext primers:")
    for number, name in enumerate(tree.content["next"], start=1):
        print(f"  {number}. {tree.primers[name]['title']} ({name})")


def opening(text: str) -> str:
    """How a part begins. It shows which example or study is taken."""
    text = re.sub(r"^:::skip$.*?^:::$|^#.*?$", "", text, flags=re.MULTILINE | re.DOTALL)
    first = next(filter(None, map(str.strip, readable(text).split("\n\n"))), "")
    return textwrap.shorten(first, OPENING, placeholder=" …")


def entry_of(tree: Tree, name: str) -> Iterator[str]:
    """What the author of another primer has to know about this one."""
    primer, state = tree.primers[name], tree.state(name)
    yield f"### {primer['title']} (`{name}`), {state}\n"
    yield f"{primer['why']}\n"
    if name not in tree.packages:
        return
    package = tree.packages[name]
    yield "Its goals:\n"
    yield from (f"- {goal['text']}" for goal in package.manifest["goals"])
    yield ""
    sections = "; ".join(f"`#{section}` {heading}" for section, heading in package.sections.items())
    yield f"Sections of its explainer, for links: {sections}\n"
    yield f"Its explainer begins: {opening(package.text('explainer.md'))}\n"
    yield f"Its real-world example begins: {opening(package.text('case.md'))}\n"
    yield f"Data of its practice: {'; '.join(package.data)}\n"


def place(tree: Tree, name: str) -> Iterator[str]:
    """Where a primer stands, and everything that it has to agree with."""
    area, section = tree.place(name)
    primer = tree.primers[name]
    yield f'# Place of "{primer["title"]}" in the skill tree\n'
    yield f"Area: {area['title']}. {area['description']}\n"
    yield f"Section: {section['title']}. {section['question']}\n"
    yield f"This primer: {primer['why']}\n"

    groups = {
        "It builds on": primer["builds_on"],
        "It comes best after": primer.get("after", []),
        "These primers build on it": tree.successors(name),
        "Beside it in the section": tree.siblings(name),
    }
    told: set[str] = set()
    for heading, names in groups.items():
        yield f"## {heading}\n"
        new = [entry for entry in names if entry not in told]
        for entry in new:
            yield from entry_of(tree, entry)
        if not new:
            yield "Nothing else.\n" if names else "Nothing.\n"
        told.update(names)
    yield from shared_language(tree, {name, *tree.below(name), *tree.neighbours(name)}, [section["id"]])


def shared_language(tree: Tree, names: set[str], sections: list[str]) -> Iterator[str]:
    """Terms with their home in one of the primers, and the conventions of the sections."""
    terms = [
        term
        for term in tree.vocabulary["terms"]
        if "home" not in term or term["home"].partition("#")[0] in names
    ]
    if terms:
        yield "## Shared terms\n"
        yield "| Term | Symbol | Meaning | Explained in | Not |"
        yield "| :-- | :-- | :-- | :-- | :-- |"
        for term in terms:
            words = ", ".join(term.get("avoid", []))
            home = f"`{term['home']}`" if "home" in term else "each primer that uses it"
            yield f"| {term['term']} | {term.get('symbol', '')} | {term['meaning']} | {home} | {words} |"
        yield ""
    rules = [
        entry["rule"]
        for entry in tree.vocabulary["conventions"]
        if not entry["sections"] or set(entry["sections"]) & set(sections)
    ]
    if rules:
        yield "## Conventions\n"
        yield from (f"- {rule}" for rule in rules)
        yield ""


def main() -> int:
    parser = argparse.ArgumentParser(description="Check the skill tree and print it.")
    parser.add_argument("packages", type=Path, help="folder that holds the packages and tree.json")
    parser.add_argument("--place", metavar="ID", help="print what surrounds this primer")
    options = parser.parse_args()
    if not (options.packages / "tree.json").exists():
        parser.error(f"{options.packages} contains no tree.json")
    tree = Tree(options.packages)
    if found := list(problems(tree)):
        print(f"{len(found)} problems in the skill tree")
        print("\n".join(f"  {problem}" for problem in found))
        return 1
    if options.place:
        if options.place not in tree.primers:
            parser.error(f"{options.place} is not in the tree")
        print("\n".join(place(tree, options.place)))
        return 0
    print_tree(tree)
    for kind, entries in suggestions(tree).items():
        print(f"\n{kind}:")
        print("\n".join(f"  {entry}" for entry in entries))
    return 0


if __name__ == "__main__":
    sys.exit(main())
