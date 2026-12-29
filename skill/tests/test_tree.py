"""Tests of the skill tree: its rules, its suggestions, the place of a primer and the reading of a section."""

import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from helpers import EXAMPLE, ROOT, SKILL, run  # isort: skip

import new_package
import primer_format
import section_brief
import tree


def primer(name: str, *builds_on: str, **fields: object) -> dict:
    """A primer as it stands in the tree."""
    title = name.replace("-", " ").capitalize()
    return {"id": name, "title": title, "why": f"Says what {name} is.", "builds_on": [*builds_on], **fields}


def section(name: str, *primers: dict, **fields: object) -> dict:
    title = name.capitalize()
    return {"id": name, "title": title, "question": f"What about {name}?", **fields, "primers": [*primers]}


def term(name: str, home: str | None = None, **fields: object) -> dict:
    return {"term": name, "meaning": f"The meaning of {name}.", **({"home": home} if home else {}), **fields}


class SkillTree(unittest.TestCase):
    """A small tree in a folder of its own."""

    def setUp(self) -> None:
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.packages = Path(workspace.name) / "packages"
        self.packages.mkdir()
        self.work = Path(workspace.name) / "work"

    def write(
        self, *sections: dict, coming: tuple[str, ...] = (), terms: tuple = (), rules: tuple = ()
    ) -> None:
        """Writes tree and terms with one area."""
        area = {"id": "area", "title": "Area", "description": "What it is about.", "sections": [*sections]}
        primer_format.save_json(self.packages / "tree.json", {"next": [*coming], "areas": [area]})
        conventions = [{"sections": [*names], "rule": rule} for names, rule in rules]
        vocabulary = {"terms": [*terms], "conventions": conventions}
        primer_format.save_json(self.packages / "terms.json", vocabulary)

    def package(self, name: str, *, sealed: str | None = "2026-12-28", text: str = "") -> Path:
        """A package with another name. `text` is added to its explainer."""
        folder = Path(shutil.copytree(EXAMPLE, self.packages / name))
        manifest = primer_format.load_json(folder / "package.json")
        manifest.update(id=name, title=name.replace("-", " ").capitalize())
        primer_format.save_json(folder / "package.json", manifest)
        explainer = (
            (folder / "explainer.md").read_text(encoding="utf-8").replace("(primer:median)", "(primer:mean)")
        )
        (folder / "explainer.md").write_text(f"{explainer}\n{text}\n", encoding="utf-8")
        seal = primer_format.load_json(folder / "seal.json")
        if sealed:
            primer_format.save_json(folder / "seal.json", {**seal, "sealed": sealed})
        else:
            (folder / "seal.json").unlink()
        return folder

    def problems(self) -> list[str]:
        return list(tree.problems(tree.Tree(self.packages)))

    def suggestions(self) -> dict[str, list[str]]:
        return tree.suggestions(tree.Tree(self.packages))


class Rules(SkillTree):
    """What would lock somebody out, or lead nowhere."""

    def test_the_tree_of_the_repository_is_in_order(self) -> None:
        code, output = run(tree, ROOT / "packages")
        self.assertEqual(code, 0, output)
        self.assertIn("The concentration index (concentration-index)", output)
        self.assertIn("data: NHANES 2009-2010", output)
        self.assertIn("Next primers:", output)

    def test_a_small_tree_without_packages_is_in_order(self) -> None:
        self.write(section("one", primer("mean"), primer("variance", "mean")), coming=("mean", "variance"))
        self.assertEqual(self.problems(), [])
        code, output = run(tree, self.packages)
        self.assertEqual(code, 0)
        self.assertIn("planned        Variance (variance)\n                   builds on mean", output)
        self.assertIn("  2. Variance (variance)", output)

    def test_wrong_foundations_are_found(self) -> None:
        self.write(
            section("one", primer("a", "b"), primer("b", "c"), primer("c", "a"), primer("d", "nobody"))
        )
        found = "\n".join(self.problems())
        self.assertIn("Nobody could open these primers, because they wait for each other: a, b, c", found)
        self.assertEqual(found.count("wait for each other"), 1)
        self.assertIn("d builds on nobody, which is not in the tree", found)

        self.write(section("one", primer("a"), primer("b", "a"), primer("c", "b", "a", "b")))
        self.assertEqual(
            self.problems(),
            [
                "c names b 2 times",
                "c builds on a already through b. Only direct foundations belong there.",
            ],
        )

    def test_helpful_primers_are_known_and_come_first(self) -> None:
        self.write(
            section("one", primer("a"), primer("b", "a", after=["far"]), primer("c", after=["a", "b"])),
            section("two", primer("far")),
        )
        self.assertEqual(self.problems(), [])
        self.assertIn("best after a, b", run(tree, self.packages)[1])
        self.write(section("one", primer("b", after=["c"]), primer("c", "b", after=["b", "nobody"])))
        self.assertEqual(
            self.problems(),
            [
                "b comes best after c and stands before it",
                "c comes best after b, but it builds on it or is the same primer",
                "c comes best after nobody, which is not in the tree",
            ],
        )

    def test_a_section_has_one_overview_that_comes_first(self) -> None:
        self.write(section("one", primer("a", overview=True), primer("b")))
        self.assertEqual(self.problems(), [])
        self.assertIn("A (a, overview)", run(tree, self.packages)[1])
        self.write(
            section("one", primer("a"), primer("b", overview=True), primer("c", "b")),
            section("two", primer("d", overview=True), primer("e", overview=True)),
        )
        self.assertEqual(
            self.problems(),
            [
                "b is the overview of one and does not come first",
                "c builds on the overview b, which should lock nothing",
                "two has 2 overviews: d, e",
            ],
        )

    def test_foundations_come_first(self) -> None:
        self.write(
            section("one", primer("b", "a"), primer("a")),
            section("two", primer("c", "b")),
            coming=("c", "a", "a", "nobody"),
        )
        self.assertEqual(
            self.problems(),
            [
                "one: b builds on a and stands before it",
                "next names a 2 times",
                "next names nobody, which is not in the tree",
                "next: c builds on a and stands before it",
                "next: c builds on a and stands before it",
            ],
        )

    def test_entries_need_names_texts_and_primers(self) -> None:
        self.write(
            section("one", primer("mean", why=" "), primer("Mean 2"), primer("mean", title="x" * 81)),
            section("one", read="January"),
            section("three", primer("median", title="Mean")),
        )
        found = "\n".join(self.problems())
        for text in (
            '"Mean 2" is not a valid identifier',
            "mean: why needs 1 to 200 characters",
            "mean: title needs 1 to 80 characters",
            "mean stands there 2 times",
            "one stands there 2 times",
            "one has no primer",
            '"mean" is the title of 2 primers',
            "one: read needs a date such as 2027-01-31",
        ):
            with self.subTest(text):
                self.assertIn(text, found)
        primer_format.save_json(self.packages / "tree.json", {"areas": []})
        self.assertEqual(self.problems(), ['tree.json: the file lacks the field "next"'])

    def test_every_package_has_a_place_and_the_same_title(self) -> None:
        self.write(section("one", primer("mean", title="The mean")), coming=("mean",))
        self.package("mean")
        self.package("median")
        self.assertEqual(
            self.problems(),
            [
                'mean is called "The mean" in the tree and "Mean" in its package',
                "The package median has no place in the tree",
                "next names mean, which has a package",
                "terms.json has no term with its home in mean, so nobody notices a missing link to it",
            ],
        )

    def test_terms_have_one_name_one_symbol_and_a_home(self) -> None:
        self.write(
            section("one", primer("mean")),
            terms=(
                term("Mean", "mean#idea", symbol="M"),
                term("mean", "mean#nowhere", symbol="M"),
                term("mode", "nobody"),
                term("range", meaning="x" * 241),
            ),
            rules=((["one"], "Fine."), (["nowhere"], "")),
        )
        self.package("mean")
        self.assertEqual(
            self.problems(),
            [
                'The term "mean" has its home in mean#nowhere, which does not exist',
                'The term "mode" has its home in nobody, which is not in the tree',
                'The term "range": meaning needs 1 to 240 characters',
                'The term "mean" stands there 2 times',
                "M stands for several terms: Mean, mean",
                "A convention: rule needs 1 to 400 characters",
                "A convention names the section nowhere, which is not in the tree",
            ],
        )

    def test_links_lead_to_packages_and_their_sections(self) -> None:
        self.write(section("one", primer("mean"), primer("median")), terms=(term("mean", "mean"),))
        folder = self.package("mean", text="[a](primer:mean#idea) [b](primer:mean#gone) [c](primer:median)")
        quiz = (folder / "quiz.json").read_text(encoding="utf-8")
        (folder / "quiz.json").write_text(quiz.replace("mean", "[m](primer:nobody)", 1), encoding="utf-8")
        self.assertEqual(
            self.problems(),
            [
                "mean, explainer.md: the link leads to mean#gone, which does not exist",
                "mean, explainer.md: the link leads to median, which has no package",
                "mean, quiz.json: the link leads to nobody, which has no package",
            ],
        )
        code, output = run(tree, self.packages)
        self.assertEqual((code, output.split("\n")[0]), (1, "3 problems in the skill tree"))


class Suggestions(SkillTree):
    """Places that deserve a look."""

    def test_a_method_without_a_link_is_named(self) -> None:
        self.write(
            section("one", primer("mean"), primer("spread", "mean"), primer("range")),
            terms=(term("mean", "mean"), term("spread", "spread#idea"), term("C range", "range")),
        )
        self.package("mean", text="Spreads follow. A c range is something else, and so is a C range-check.")
        self.package("spread")
        path = self.package("range") / "explainer.md"
        path.write_text(path.read_text(encoding="utf-8").replace("(primer:mean)", "(https://a.b)"), "utf-8")
        self.assertEqual(
            self.suggestions()["Links"],
            [
                'mean, explainer.md: "spread" without a link to spread',
                'range, explainer.md: "mean" without a link to mean',
                'range, case.md: "mean" without a link to mean',
                'range, sheet.md: "mean" without a link to mean',
                'spread, case.md: "mean" without a link to mean',
                'spread, sheet.md: "mean" without a link to mean',
            ],
        )

    def test_a_missing_link_to_a_foundation_is_named(self) -> None:
        self.write(section("one", primer("base"), primer("mean", "base"), primer("top", "mean")))
        self.package("base")
        self.package("mean")
        self.package("top", sealed=None)
        self.assertEqual(self.suggestions()["Links"], ["mean, explainer.md: no link to its foundation base"])

    def test_words_that_the_primers_avoid(self) -> None:
        self.write(
            section("one", primer("mean")), terms=(term("fifth", avoid=["quintile"]), term("mean", "mean"))
        )
        self.package("mean", text="The poorest quintiles. `quintile` in code does not count.")
        self.assertEqual(
            self.suggestions()["Words"],
            ['mean, explainer.md: "quintile", the other primers say "fifth"'],
        )

    def test_gaps_and_loose_ends(self) -> None:
        self.write(
            section("one", primer("base"), primer("mean", "base"), primer("top", "missing")),
            section("two", primer("missing"), primer("median", also=["Weighted mean"])),
            coming=("base", "top"),
            terms=(term("mean", "mean"),),
        )
        self.package("mean")
        found = self.suggestions()
        self.assertEqual(
            found["Foundations that are only planned"],
            ["base (among the next ones), needed by mean", "missing, needed by top"],
        )
        self.assertNotIn("Follow-up topics without a place in the tree", found)
        self.write(section("one", primer("mean")), terms=(term("mean", "mean"),))
        self.assertEqual(
            self.suggestions()["Follow-up topics without a place in the tree"],
            ["Weighted mean, named by mean", "Median, named by mean"],
        )

    def test_the_size_and_the_reading_of_a_section(self) -> None:
        names = ("mean", "median", "mode")
        many = [primer(f"p{number}") for number in range(9)]
        self.write(section("one", *map(primer, names)), section("two", *many), section("three", primer("x")))
        for name, day in zip(names, ("2027-01-01", "2027-01-05", "2027-01-03"), strict=True):
            self.package(name, sealed=day)
        found = [
            "one: nobody has read its 3 released primers together yet",
            "two has 9 primers. Does it ask more than one question?",
            "three has 1 of at least 3 primers. Which one is missing?",
        ]
        self.assertEqual(self.suggestions()["Sections"], found)
        self.write(section("one", *map(primer, names), read="2027-01-04"))
        self.assertEqual(
            self.suggestions()["Sections"],
            ["one: nobody has read its 3 released primers together since 2027-01-04"],
        )
        self.write(section("one", *map(primer, names), read="2027-01-05"))
        self.assertNotIn("Sections", self.suggestions())


class Place(SkillTree):
    """What the author and the reviewers of a primer learn from the tree."""

    def setUp(self) -> None:
        super().setUp()
        self.write(
            section("one", primer("mean"), primer("spread", "mean"), primer("range")),
            section("two", primer("test", "spread"), primer("far-away")),
            terms=(
                term("mean", "mean", symbol="M", avoid=["average"]),
                term("test", "test"),
                term("distance", "far-away"),
                term("share"),
            ),
            rules=(([], "Holds everywhere."), (["one"], "Holds in one."), (["two"], "Holds in two.")),
        )
        self.package("mean")

    def test_the_place_names_everything_around_a_primer(self) -> None:
        code, output = run(tree, self.packages, "--place", "spread")
        self.assertEqual(code, 0)
        for text in (
            '# Place of "Spread" in the skill tree',
            "### Mean (`mean`), released",
            "- Calculate the mean",
            "`#idea` The idea",
            "Its explainer begins: ",
            "### Test (`test`), planned",
            "### Range (`range`), planned",
            "| mean | M | The meaning of mean. | `mean` | average |",
            "| share |  | The meaning of share. | each primer that uses it |  |",
            "- Holds everywhere.",
            "- Holds in one.",
        ):
            with self.subTest(text):
                self.assertIn(text, output)
        for text in ("far-away", "Holds in two."):
            self.assertNotIn(text, output)
        parts = [output.index(f"## {name}") for name in ("It builds on", "These primers build", "Beside it")]
        self.assertEqual(parts, sorted(parts))
        self.assertNotIn("Mean (`mean`)", output[parts[2] :], "each neighbour stands there once")

    def test_an_unknown_primer_has_no_place(self) -> None:
        with contextlib.redirect_stderr(io.StringIO()) as message, self.assertRaises(SystemExit):
            run(tree, self.packages, "--place", "nobody")
        self.assertIn("nobody is not in the tree", message.getvalue())

    def test_a_new_package_takes_its_title_from_the_tree(self) -> None:
        code, _ = run(new_package, self.packages, "far-away")
        self.assertEqual(code, 0)
        manifest = json.loads((self.packages / "far-away" / "package.json").read_text(encoding="utf-8"))
        self.assertEqual((manifest["id"], manifest["title"]), ("far-away", "Far away"))
        with contextlib.redirect_stderr(io.StringIO()) as message, self.assertRaises(SystemExit):
            run(new_package, self.packages, "Something new")
        self.assertIn("something-new has no place in tree.json", message.getvalue())


class Reading(SkillTree):
    """The folder for an agent who reads a whole section."""

    def test_the_folder_holds_the_released_primers_in_order(self) -> None:
        self.write(
            section("one", primer("mode"), primer("mean"), primer("median", "mean"), primer("draft")),
            terms=tuple(term(name, name) for name in ("mode", "mean", "median")),
            rules=((["one"], "Ranks start at the top."),),
        )
        for name in ("mode", "median", "mean"):
            self.package(name)
        self.package("draft", sealed=None)
        code, output = run(section_brief, self.packages, "one", self.work)
        folder = self.work / "one-1"
        self.assertEqual(code, 0, output)
        self.assertIn(str(folder / "brief.md"), output)
        self.assertEqual(
            sorted(path.name for path in (folder / "primers").iterdir()), ["1-mode", "2-mean", "3-median"]
        )
        files = {path.name for path in (folder / "primers" / "1-mode").iterdir()}
        self.assertEqual(files, {"goals.md", "explainer.md", "case.md", "quiz.md", "sheet.md"})
        texts = {path.name: path.read_text(encoding="utf-8") for path in folder.glob("*.md")}
        self.assertNotIn("{{", texts["brief.md"])
        self.assertIn("What about one?", texts["brief.md"])
        self.assertIn("Builds on: Mean (released)", texts["section.md"])
        self.assertIn("- Ranks start at the top.", texts["section.md"])
        self.assertEqual(texts["cheat-sheets.md"].count("**You need:**"), 3)
        self.assertIn("**From Mode to Mean:** TODO", texts["report.md"])
        self.assertIn("**From Mean to Median:** TODO", texts["report.md"])
        run(section_brief, self.packages, "one", self.work)
        self.assertTrue((self.work / "one-2").exists())

    def test_a_single_primer_is_no_course(self) -> None:
        self.write(section("one", primer("mean")), terms=(term("mean", "mean"),))
        self.package("mean")
        code, output = run(section_brief, self.packages, "one", self.work)
        self.assertEqual((code, "nothing to compare" in output), (1, True))
        with contextlib.redirect_stderr(io.StringIO()) as message, self.assertRaises(SystemExit):
            run(section_brief, self.packages, "two", self.work)
        self.assertIn("two is no section of the tree", message.getvalue())

    def test_the_guide_names_the_commands_that_exist(self) -> None:
        guide = (SKILL / "references" / "tree.md").read_text(encoding="utf-8")
        for script in ("tree.py packages --place ID", "section_brief.py packages SECTION WORKFOLDER"):
            self.assertIn(f"python {script}", guide)


if __name__ == "__main__":
    unittest.main()
