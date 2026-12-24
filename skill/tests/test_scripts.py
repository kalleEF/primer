"""Tests of the helper scripts: references, toy example, practice, templates, review and seal."""

import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skill" / "primer-package"
EXAMPLE = ROOT / "fixtures" / "valid" / "arithmetic-mean"
sys.path.insert(0, str(SKILL / "scripts"))

import check_practice  # noqa: E402
import check_refs  # noqa: E402
import check_style  # noqa: E402
import check_toy  # noqa: E402
import collect_reviews  # noqa: E402
import new_package  # noqa: E402
import primer_format  # noqa: E402
import quiz_sheet  # noqa: E402
import review_brief  # noqa: E402
import seal_package  # noqa: E402


def run(script, *arguments: object) -> tuple[int, str]:
    """Runs a script with arguments and returns its exit code and output."""
    output = io.StringIO()
    with (
        mock.patch.object(sys, "argv", [script.__name__, *map(str, arguments)]),
        contextlib.redirect_stdout(output),
    ):
        code = script.main()
    return code, output.getvalue()


def source(**changes: object) -> dict:
    """A source as it appears in `sources.json`."""
    entry = {
        "id": "S1",
        "authors": ["van Doorslaer E", "Koolman X"],
        "year": 2004,
        "title": "Explaining the differences in income-related health inequalities",
        "container": "Health Economics",
        "volume": "13",
        "issue": "7",
        "pages": "609-628",
        "doi": "10.1000/test",
    }
    return {**entry, **changes}


CROSSREF_ITEM = {
    "DOI": "10.1000/test",
    "title": ["Explaining the differences in income‐related health inequalities"],
    "author": [{"family": "van Doorslaer", "given": "Eddy"}, {"family": "Koolman", "given": "Xander"}],
    "issued": {"date-parts": [[2004, 1]]},
    "container-title": ["Health Economics"],
    "volume": "13",
    "issue": "7",
    "page": "609-628",
}


class FakeWeb:
    """Answers from a table of address parts instead of the network."""

    def __init__(self, answers: dict[str, object]) -> None:
        self.answers = answers

    def fetch(self, url: str) -> bytes | None:
        for part, answer in self.answers.items():
            if part in url:
                if isinstance(answer, Exception):
                    raise answer
                return answer if isinstance(answer, bytes) else json.dumps(answer).encode()
        return None

    def json(self, url: str) -> dict | None:
        content = self.fetch(url)
        return None if content is None else json.loads(content)


class References(unittest.TestCase):
    """Comparison of sources with registry records."""

    def check(self, entry: dict, **answers: object) -> tuple[bool, str, list[str], list[str]]:
        table = {"api.crossref.org": {"message": CROSSREF_ITEM}, **answers}
        return check_refs.check_source(entry, FakeWeb(table))

    def test_a_correct_source_is_confirmed(self) -> None:
        self.assertEqual(self.check(source()), (True, "Crossref", [], []))

    def test_small_differences_in_form_are_accepted(self) -> None:
        title = "Explaining the Differences in Income-Related Health Inequalities"
        self.assertTrue(self.check(source(title=title, pages="609-28"))[0])

    def test_wrong_details_are_reported(self) -> None:
        for changes, words in [
            ({"title": "A different paper about something else"}, "title"),
            ({"authors": ["Miller A", "Koolman X"]}, "first author"),
            ({"authors": ["van Doorslaer E"]}, "2 authors"),
            ({"year": 2009}, "year"),
            ({"volume": "31"}, "volume"),
            ({"pages": "1-5"}, "pages"),
        ]:
            with self.subTest(words):
                confirmed, _, found, _ = self.check(source(**changes))
                self.assertFalse(confirmed)
                self.assertIn(words, " ".join(found))

    def test_a_neighbouring_year_is_a_remark(self) -> None:
        confirmed, _, found, _ = self.check(source(year=2005))
        self.assertTrue(confirmed)
        self.assertTrue(found[0].startswith("note, year"))

    def test_an_invented_doi_is_reported(self) -> None:
        confirmed, _, found, _ = check_refs.check_source(source(), FakeWeb({}))
        self.assertFalse(confirmed)
        self.assertEqual(found, ["no registry knows this DOI"])

    def test_an_unreachable_registry_is_replaced(self) -> None:
        work = {
            "title": CROSSREF_ITEM["title"][0],
            "publication_year": 2004,
            "authorships": [
                {"author": {"display_name": "Eddy van Doorslaer"}},
                {"author": {"display_name": "Xander Koolman"}},
            ],
        }
        web = FakeWeb({"api.crossref.org": check_refs.Unreachable("down"), "api.openalex.org": work})
        confirmed, registry, _, _ = check_refs.check_source(source(), web)
        self.assertEqual((confirmed, registry), (True, "OpenAlex"))

    def test_pubmed_gives_a_second_opinion(self) -> None:
        incomplete = {"message": {**CROSSREF_ITEM, "author": CROSSREF_ITEM["author"][:1]}}
        summary = {
            "result": {
                "7": {
                    "title": CROSSREF_ITEM["title"][0],
                    "authors": [
                        {"name": "van Doorslaer E", "authtype": "Author"},
                        {"name": "Koolman X", "authtype": "Author"},
                    ],
                    "pubdate": "2004 Jul",
                    "volume": "13",
                    "issue": "7",
                    "pages": "609-28",
                }
            }
        }
        web = FakeWeb(
            {
                "api.crossref.org": incomplete,
                "esearch.fcgi": {"esearchresult": {"idlist": ["7"]}},
                "esummary.fcgi": summary,
                "efetch.fcgi": b"<none/>",
            }
        )
        confirmed, registry, found, _ = check_refs.check_source(source(), web)
        self.assertEqual((confirmed, registry), (True, "PubMed"))
        self.assertIn("Crossref differs", found[0])

    def test_notices_are_collected_once(self) -> None:
        item = {**CROSSREF_ITEM, "updated-by": [{"type": "correction", "DOI": "10.1000/fix"}]}
        article = (
            b"<a><CommentsCorrections RefType='ErratumIn'><RefSource>Health Econ. 2005. doi: 10.1000/fix."
            b"</RefSource></CommentsCorrections></a>"
        )
        web = FakeWeb(
            {
                "api.crossref.org": {"message": item},
                "esearch.fcgi": {"esearchresult": {"idlist": ["7"]}},
                "efetch.fcgi": article,
            }
        )
        self.assertEqual(check_refs.check_source(source(), web)[3], ["correction: doi 10.1000/fix"])

    def test_a_retracted_source_stays_open(self) -> None:
        item = {**CROSSREF_ITEM, "updated-by": [{"type": "retraction", "DOI": "10.1000/gone"}]}
        with tempfile.TemporaryDirectory() as workspace, contextlib.redirect_stdout(io.StringIO()):
            path = Path(workspace) / "sources.json"
            path.write_text(json.dumps({"sources": [source()]}), encoding="utf-8")
            web = FakeWeb({"api.crossref.org": {"message": item}})
            self.assertEqual(check_refs.check_file(path, web, write=True), 1)
            self.assertNotIn("identity", json.loads(path.read_text(encoding="utf-8"))["sources"][0])

    def test_open_versions_are_listed_for_unread_sources(self) -> None:
        locations = [
            {"is_oa": False, "landing_page_url": "https://doi.org/10.1000/test"},
            {
                "is_oa": True,
                "pdf_url": "https://repository.test/paper.pdf",
                "version": "acceptedVersion",
                "source": {"display_name": "Test Repository"},
            },
        ]
        web = FakeWeb(
            {"select=locations": {"locations": locations}, "api.crossref.org": {"message": CROSSREF_ITEM}}
        )
        expected = "https://repository.test/paper.pdf (Test Repository, accepted version)"
        self.assertEqual(check_refs.open_versions("10.1000/test", web), [expected])
        output = io.StringIO()
        with tempfile.TemporaryDirectory() as workspace, contextlib.redirect_stdout(output):
            path = Path(workspace) / "sources.json"
            path.write_text(json.dumps({"sources": [source(read="abstract")]}), encoding="utf-8")
            check_refs.check_file(path, web, write=False)
        self.assertIn(f"open version: {expected}", output.getvalue())


@unittest.skipUnless(shutil.which("node"), "Node is not installed")
class ToyModel(unittest.TestCase):
    """The page model is calculated outside a browser."""

    def setUp(self) -> None:
        self.page = (EXAMPLE / "toy" / "index.html").read_text(encoding="utf-8")
        self.reference = json.loads((EXAMPLE / "toy" / "reference.json").read_text(encoding="utf-8"))

    def test_the_example_agrees_with_its_reference(self) -> None:
        self.assertEqual(check_toy.check_model(self.page, self.reference), [])

    def test_a_wrong_value_is_reported(self) -> None:
        self.reference["cases"][1]["values"]["mean"] = 12
        self.assertIn("mean is 11", check_toy.check_model(self.page, self.reference)[0])

    def test_random_results_and_side_effects_are_reported(self) -> None:
        for change in ["Math.random()", "(state.largest = 5)"]:
            page = self.page.replace("median: 2", f"median: {change}")
            with self.subTest(change):
                self.assertIn("failed", check_toy.check_model(page, self.reference)[0])

    def test_the_model_has_no_access_to_the_computer(self) -> None:
        page = self.page.replace("median: 2", "median: process.pid")
        self.assertIn("process is not defined", check_toy.check_model(page, self.reference)[0])

    def test_a_missing_file_is_named(self) -> None:
        with tempfile.TemporaryDirectory() as workspace:
            folder = Path(shutil.copytree(EXAMPLE, Path(workspace) / "copy"))
            (folder / "toy" / "toy.R").unlink()
            message = io.StringIO()
            with contextlib.redirect_stderr(message), self.assertRaises(SystemExit):
                run(check_toy, folder)
            self.assertIn("toy.R", message.getvalue())


class Templates(unittest.TestCase):
    """A new package starts with a complete structure."""

    def test_a_new_package_lacks_only_content(self) -> None:
        with tempfile.TemporaryDirectory() as workspace:
            code, _ = run(new_package, workspace, "Slope index: ein Größenmaß")
            folder = Path(workspace) / "slope-index-ein-grossenmass"
            self.assertEqual(code, 0)
            codes = {issue.code for issue in primer_format.validate(folder, primer_format.DRAFT)}
            self.assertEqual(
                codes,
                {"goals", "follow-ups", "word-count", "source-mix", "question-mix", "tutor-briefing"},
            )
            for path in filter(Path.is_file, folder.rglob("*")):
                self.assertNotIn("{{", path.read_text(encoding="utf-8").replace("{{ ", ""), path.name)

    @unittest.skipUnless(shutil.which("node"), "Node is not installed")
    def test_the_toy_template_works(self) -> None:
        toy = SKILL / "assets" / "package" / "toy"
        reference = json.loads((toy / "reference.json").read_text(encoding="utf-8"))
        self.assertEqual(
            check_toy.check_model((toy / "index.html").read_text(encoding="utf-8"), reference), []
        )


def has_data_table() -> bool:
    """Whether R can run a practice on this computer."""
    if not shutil.which("Rscript"):
        return False
    question = 'quit(status = !requireNamespace("data.table", quietly = TRUE))'
    return subprocess.run(["Rscript", "-e", question], check=False, capture_output=True).returncode == 0


@unittest.skipUnless(has_data_table(), "R or data.table is not installed")
class PracticeRun(unittest.TestCase):
    """The practice runs in R as the learner would run it."""

    def problems_after(self, file: str, old: str, new: str) -> str:
        """Problems of the example after one change."""
        with tempfile.TemporaryDirectory() as workspace:
            folder = Path(shutil.copytree(EXAMPLE, Path(workspace) / "copy"))
            path = folder / "practice" / file
            text = path.read_text(encoding="utf-8")
            self.assertIn(old, text)
            path.write_text(text.replace(old, new, 1), encoding="utf-8", newline="\n")
            found = check_practice.check_practice(folder, None)
            return "\n".join(line for line in found if "rmarkdown or Pandoc" not in line)

    def test_example_and_template_run(self) -> None:
        for folder in (EXAMPLE, SKILL / "assets" / "package"):
            with self.subTest(folder.name):
                found = check_practice.check_practice(folder, None)
                self.assertEqual([line for line in found if "rmarkdown or Pandoc" not in line], [])

    def test_an_error_in_a_step_is_reported(self) -> None:
        found = self.problems_after("practice.Rmd", "sum(visits) / .N", "sum(visit) / .N")
        self.assertIn("02-mean-by-hand: error: object 'visit' not found", found)

    def test_the_practice_may_use_any_name(self) -> None:
        # These names also occur in the script that runs the steps
        code = "result <- people[, sum(visits) / .N]\nproblem <- result + 0\nmean_by_hand <- problem + 0"
        found = self.problems_after("practice.Rmd", "mean_by_hand <- people[, sum(visits) / .N]", code)
        self.assertEqual(found, "")

    def test_a_wrong_solution_is_reported(self) -> None:
        found = self.problems_after("solutions.R", "visits <= 20", "visits <= 30")
        self.assertIn("without-extreme, Mean without the extreme value: the solution gives 5", found)

    def test_a_typical_error_must_not_count_as_right(self) -> None:
        found = self.problems_after("tasks.json", '"tolerance": 0.005', '"tolerance": 3')
        self.assertIn("the typical error 5 would count as right", found)

    def test_a_deviating_second_route_is_reported(self) -> None:
        found = self.problems_after("tasks.json", '"expected": 8', '"expected": 9')
        self.assertIn("Mean of group B: the second route gives 8.0, expected is 9", found)


class Review(unittest.TestCase):
    """Three independent reviewers and the way back to the author."""

    def setUp(self) -> None:
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.work = Path(workspace.name) / "review"
        self.folder = Path(shutil.copytree(EXAMPLE, Path(workspace.name) / "arithmetic-mean"))
        for record in ("reviews.json", "seal.json"):
            (self.folder / record).unlink()

    def answer(self, round_: int, reviewer: str, findings: list | None = None, **ratings: int) -> None:
        """Fills in a prepared report. Ratings below the standard are given by criterion."""
        path = self.work / f"round-{round_}" / reviewer / "report.json"
        report = json.loads(path.read_text(encoding="utf-8"))
        report.update(
            completed="2026-12-24",
            independent=True,
            approach="Read everything.",
            verdict="Good.",
            approved=not findings,
            findings=findings or [],
        )
        for rating in report["ratings"]:
            rating.update(rating=ratings.get(rating["criterion"], 4), reason="Seen in the text.")
        for finding in report["earlier"]:
            finding["settled"] = True
        path.write_text(json.dumps(report), encoding="utf-8")

    def reviews(self) -> dict:
        return json.loads((self.folder / "reviews.json").read_text(encoding="utf-8"))

    def test_a_package_is_released_after_two_rounds(self) -> None:
        self.assertEqual(run(review_brief, self.folder, self.work)[0], 0)
        folder = self.work / "round-1" / "learner"
        self.assertIn("exactly as the learner would", (folder / "brief.md").read_text(encoding="utf-8"))
        self.assertFalse((folder / "package" / "verification.json").exists(), "a record of the author")
        self.assertNotIn("Because:", (folder / "quiz.md").read_text(encoding="utf-8"))

        code, output = run(collect_reviews, self.folder, self.work / "round-1")
        self.assertEqual(code, 1)
        self.assertIn("The report of the reviewer learner cannot be used", output)
        self.assertFalse((self.folder / "reviews.json").exists())

        finding = {
            "artifact": "explainer",
            "criterion": "clarity",
            "severity": "serious",
            "finding": "The first section uses a symbol before it is explained.",
        }
        self.answer(1, "learner", [finding])
        self.answer(1, "teaching")
        self.answer(1, "method")
        code, output = run(collect_reviews, self.folder, self.work / "round-1")
        self.assertEqual(code, 1)
        self.assertIn("F1 (learner, explainer, serious)", output)
        self.assertEqual(run(seal_package, self.folder)[0], 1)

        # The next round waits for the answer of the author
        code, output = run(review_brief, self.folder, self.work)
        self.assertEqual((code, "F1" in output), (1, True))
        reviews = self.reviews()
        reviews["findings"][0]["resolution"] = "The symbol is explained now."
        (self.folder / "reviews.json").write_text(json.dumps(reviews), encoding="utf-8")
        with (self.folder / "explainer.md").open("a", encoding="utf-8") as file:
            file.write("One more sentence.\n")

        # Every reviewer has to see the changed content
        self.assertEqual(run(review_brief, self.folder, self.work)[0], 0)
        folder = self.work / "round-2" / "learner"
        self.assertIn("+One more sentence.", (folder / "changes.diff").read_text(encoding="utf-8"))
        self.assertIn("The round before", (folder / "brief.md").read_text(encoding="utf-8"))
        for reviewer in primer_format.REVIEWERS:
            self.answer(2, reviewer)
        code, output = run(collect_reviews, self.folder, self.work / "round-2")
        self.assertEqual((code, "approved" in output), (0, True))
        self.assertTrue(self.reviews()["findings"][0]["settled"])
        self.assertEqual(run(seal_package, self.folder)[0], 0)
        self.assertEqual(primer_format.validate(self.folder), [])
        self.assertIn("All reviewers have approved", run(review_brief, self.folder, self.work)[1])

    def test_a_low_rating_needs_a_finding_and_blocks_the_approval(self) -> None:
        run(review_brief, self.folder, self.work)
        self.answer(1, "learner")
        self.answer(1, "teaching")
        self.answer(1, "method", correctness=3)
        code, output = run(collect_reviews, self.folder, self.work / "round-1")
        self.assertEqual(code, 1)
        self.assertIn("correctness of toy is rated too low for a release, but no finding says why", output)

    def test_a_review_before_the_texts_arrive_cannot_release_the_package(self) -> None:
        path = self.folder / "sources.json"
        content = json.loads(path.read_text(encoding="utf-8"))
        content["sources"][3]["key"] = True
        path.write_text(json.dumps(content), encoding="utf-8")
        code, output = run(review_brief, self.folder, self.work)
        self.assertEqual((code, "Important texts are missing" in output), (0, True))
        brief = (self.work / "round-1" / "method" / "brief.md").read_text(encoding="utf-8")
        self.assertIn("- S4 is needed in full text.", brief)

        for reviewer in primer_format.REVIEWERS:
            self.answer(1, reviewer)
        code, output = run(collect_reviews, self.folder, self.work / "round-1")
        self.assertEqual((code, "waits for the missing texts" in output), (0, True))
        self.assertEqual(run(seal_package, self.folder)[0], 1)


class Finishing(unittest.TestCase):
    """Quiz sheet, wording and seal."""

    def test_the_sheet_hides_the_key(self) -> None:
        _, sheet = run(quiz_sheet, EXAMPLE)
        _, key = run(quiz_sheet, EXAMPLE, "--key")
        self.assertIn("What is the mean of 2, 4 and 9?", sheet)
        self.assertNotIn("Because:", sheet)
        self.assertIn("Because:", key)

    def test_wording_is_checked(self) -> None:
        with tempfile.TemporaryDirectory() as workspace:
            folder = Path(workspace) / "arithmetic-mean"
            shutil.copytree(EXAMPLE, folder)
            with (folder / "case.md").open("a", encoding="utf-8") as file:
                file.write("\nThe mean is not just a number — it is a behavior.\n")
            practice = folder / "practice" / "practice.Rmd"
            text = practice.read_text(encoding="utf-8")
            practice.write_text(text.replace("```{r", "One more — here.\n\n```{r", 1), encoding="utf-8")
            _, output = run(check_style, folder)
            for words in ["dash as punctuation", "negative contrast", "American spelling"]:
                self.assertIn(words, output)
            self.assertIn("practice/practice.Rmd", output)
            # Words of the code, such as the property "color", are no texts
            self.assertNotIn("toy/index.html", output)

    def test_unfinished_packages_are_not_sealed(self) -> None:
        with tempfile.TemporaryDirectory() as workspace:
            folder = Path(workspace) / "arithmetic-mean"
            shutil.copytree(EXAMPLE, folder)
            self.assertEqual(run(seal_package, folder)[0], 0)
            path = folder / "verification.json"
            record = json.loads(path.read_text(encoding="utf-8"))
            record["open_points"] = ["TODO finish"]
            path.write_text(json.dumps(record), encoding="utf-8")
            code, output = run(seal_package, folder)
            self.assertEqual(code, 1)
            self.assertIn("verification.json", output)


class Documents(unittest.TestCase):
    """The skill carries its own copy of the format description."""

    def test_both_copies_agree(self) -> None:
        original = (ROOT / "docs" / "package-format.md").read_bytes()
        self.assertEqual((SKILL / "references" / "package-format.md").read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
