"""Tests of the helper scripts: references, toy example, practice, templates, review and seal."""

import contextlib
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Callable
from contextlib import AbstractContextManager
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skill" / "primer-package"
EXAMPLE = ROOT / "fixtures" / "valid" / "arithmetic-mean"
sys.path.insert(0, str(SKILL / "scripts"))

import areas  # noqa: E402
import check_practice  # noqa: E402
import check_refs  # noqa: E402
import check_style  # noqa: E402
import check_toy  # noqa: E402
import collect_reviews  # noqa: E402
import marking_test  # noqa: E402
import new_package  # noqa: E402
import primer_format  # noqa: E402
import quiz_sheet  # noqa: E402
import review_brief  # noqa: E402
import review_report  # noqa: E402
import seal_package  # noqa: E402
import validate_package  # noqa: E402


def run(script, *arguments: object) -> tuple[int, str]:
    """Runs a script with arguments and returns its exit code and output."""
    output = io.StringIO()
    with (
        mock.patch.object(sys, "argv", [script.__name__, *map(str, arguments)]),
        contextlib.redirect_stdout(output),
    ):
        code = script.main()
    return code, output.getvalue()


def accepted_calculations(practice: tuple[str, ...] = ()) -> AbstractContextManager:
    """Seals without Node and R. The checks of the calculations have tests of their own."""
    toy = mock.patch.object(seal_package, "check_calculations", return_value=[])
    script = mock.patch.object(seal_package, "check_practice", return_value=list(practice))
    context = contextlib.ExitStack()
    context.enter_context(toy)
    context.enter_context(script)
    return context


def packages_file(folder: Path) -> Path:
    """Place of the areas in a new folder for packages."""
    folder.mkdir()
    return folder / "areas.json"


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

    def check(self, entry: dict, **answers: object) -> check_refs.Result:
        table = {"api.crossref.org": {"message": CROSSREF_ITEM}, **answers}
        return check_refs.check_source(entry, FakeWeb(table))

    def test_a_correct_source_is_confirmed(self) -> None:
        self.assertEqual(self.check(source()), check_refs.Result("confirmed", "Crossref"))

    def test_small_differences_in_form_are_accepted(self) -> None:
        title = "Explaining the Differences in Income-Related Health Inequalities"
        self.assertEqual(self.check(source(title=title, pages="609-28")).status, "confirmed")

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
                result = self.check(source(**changes))
                self.assertEqual(result.status, "open")
                self.assertIn(words, " ".join(result.remarks))

    def test_a_neighbouring_year_is_a_remark(self) -> None:
        result = self.check(source(year=2005))
        self.assertEqual(result.status, "confirmed")
        self.assertTrue(result.remarks[0].startswith("note, year"))

    def test_an_invented_doi_is_reported(self) -> None:
        result = check_refs.check_source(source(), FakeWeb({}))
        self.assertEqual((result.status, result.remarks), ("open", ["no registry knows this DOI"]))

    def test_an_incomplete_entry_is_reported(self) -> None:
        result = check_refs.check_source({"id": "S1", "title": "A title"}, FakeWeb({}))
        self.assertEqual(result.remarks, ["the entry lacks authors, year"])

    def test_an_unreachable_registry_is_replaced(self) -> None:
        work = {
            "title": CROSSREF_ITEM["title"][0],
            "publication_year": 2004,
            "authorships": [
                {"author": {"display_name": "Eddy van Doorslaer"}},
                {"author": {"display_name": "Koolman, Xander"}},
            ],
        }
        web = FakeWeb({"api.crossref.org": check_refs.Unreachable("down"), "api.openalex.org": work})
        self.assertEqual(check_refs.check_source(source(), web), check_refs.Result("confirmed", "OpenAlex"))

    def test_a_registry_without_an_answer_is_named(self) -> None:
        web = FakeWeb({"api.datacite.org": check_refs.Unreachable("blocked")})
        result = check_refs.check_source(source(), web)
        self.assertEqual(result.remarks, ["not found, but DataCite did not answer"])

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
        result = check_refs.check_source(source(), web)
        self.assertEqual((result.status, result.registry), ("confirmed", "PubMed"))
        self.assertIn("Crossref differs", result.remarks[0])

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
        self.assertEqual(check_refs.check_source(source(), web).notices, ["correction: doi 10.1000/fix"])

    def stored(self, entry: dict, web: FakeWeb) -> dict:
        """The entry after `--write`."""
        with tempfile.TemporaryDirectory() as workspace, contextlib.redirect_stdout(io.StringIO()):
            path = Path(workspace) / "sources.json"
            path.write_text(json.dumps({"sources": [entry]}), encoding="utf-8")
            self.assertEqual(check_refs.check_file(path, web, write=True), 1)
            return json.loads(path.read_text(encoding="utf-8"))["sources"][0]

    def test_bad_news_replaces_an_earlier_result(self) -> None:
        confirmed = {"status": "confirmed", "registry": "Crossref", "checked": "2026-12-01"}
        item = {**CROSSREF_ITEM, "updated-by": [{"type": "retraction", "DOI": "10.1000/gone"}]}
        entry = self.stored(source(identity=confirmed), FakeWeb({"api.crossref.org": {"message": item}}))
        self.assertEqual(entry["identity"]["status"], "retracted")
        self.assertEqual(entry["notice"], "retraction: doi 10.1000/gone")

        entry = self.stored(source(identity=confirmed), FakeWeb({}))
        self.assertEqual(entry["identity"]["status"], "open")

        # Without an answer from every registry, the earlier result stays
        web = FakeWeb({"api.datacite.org": check_refs.Unreachable("blocked")})
        self.assertEqual(self.stored(source(identity=confirmed), web)["identity"], confirmed)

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
        self.assertIn(f"possible open version: {expected}", output.getvalue())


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

    def test_a_finger_must_not_lose_what_it_drags(self) -> None:
        self.assertEqual(check_toy.check_dragging(self.page), [])
        page = self.page + 'bar.addEventListener("pointerdown", (event) => drag(event));'
        page += ".movable { touch-action: none; } svg.setPointerCapture(event.pointerId);"
        self.assertIn("not safely with a finger", check_toy.check_dragging(page)[0])
        page += "if (pointer.pointerId !== event.pointerId) return;"
        self.assertIn("pointercancel", check_toy.check_dragging(page)[0])
        page += 'if (pointer.type === "pointercancel") view = before;'
        self.assertEqual(check_toy.check_dragging(page), [])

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
            expected = {
                *("date", "minutes", "source-identity", "source-mix", "verification-steps"),
                *("goals", "follow-ups", "word-count", "question-mix", "tutor-briefing", "unfinished"),
            }
            self.assertEqual(codes, expected)
            for path in filter(Path.is_file, folder.rglob("*")):
                self.assertNotIn("{{", path.read_text(encoding="utf-8").replace("{{ ", ""), path.name)

    def test_any_title_leaves_the_files_readable(self) -> None:
        title = 'The "healthy worker" effect <in C:\\cohorts> & more'
        with tempfile.TemporaryDirectory() as workspace:
            _, output = run(new_package, workspace, title)
            folder = Path(workspace) / "the-healthy-worker-effect-in-c-cohorts-more"
            self.assertIn(f"package format {primer_format.FORMAT_VERSION}", output)
            package, _ = primer_format.load(folder)
            self.assertEqual(package.data["package.json"]["title"], title)
            page = (folder / "toy" / "index.html").read_text(encoding="utf-8")
            self.assertIn("&lt;in C:", page)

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

    def test_a_table_is_not_printed_after_an_assignment(self) -> None:
        # Packages such as Matrix bring a `print` of their own
        code = 'suppressMessages(methods::setGeneric("print"))\npeople[, extra := 8128]\n'
        with tempfile.TemporaryDirectory() as workspace:
            folder = Path(shutil.copytree(EXAMPLE, Path(workspace) / "copy"))
            path = folder / "practice" / "practice.Rmd"
            text = path.read_text(encoding="utf-8")
            self.assertIn("mean_by_hand <- people[", text)
            text = text.replace("mean_by_hand <- people[", code + "mean_by_hand <- people[", 1)
            path.write_text(text, encoding="utf-8", newline="\n")
            check_practice.check_practice(folder, Path(workspace) / "out")
            printed = (Path(workspace) / "out" / "printed.txt").read_text(encoding="utf-8")
        self.assertIn("02-mean-by-hand", printed)
        self.assertNotIn("8128", printed)

    def test_an_error_in_a_step_is_reported(self) -> None:
        found = self.problems_after("practice.Rmd", "sum(visits) / .N", "sum(visit) / .N")
        self.assertIn("02-mean-by-hand: error: object 'visit' not found", found)

    def test_the_script_for_own_data_has_to_run_alone(self) -> None:
        own = "the name of the column\nlibrary(data.table)\n"
        found = self.problems_after("practice.Rmd", own, "the name of the column\n")
        self.assertIn('own-data: error: could not find function "fread"', found)

    def test_the_practice_may_use_any_name(self) -> None:
        # These names also occur in the script that runs the steps
        code = "result <- people[, sum(visits) / .N]\nproblem <- result + 0\nmean_by_hand <- problem + 0"
        found = self.problems_after("practice.Rmd", "mean_by_hand <- people[, sum(visits) / .N]", code)
        self.assertEqual(found, "")

    def test_a_wrong_solution_is_reported(self) -> None:
        found = self.problems_after("solutions.R", "visits <= 20", "visits <= 30")
        self.assertIn("without-extreme, Mean without the extreme value: the solution gives 5", found)

    def test_a_solution_has_to_run_a_second_time(self) -> None:
        # Learners repeat a chunk. This one removes a column that its first line needs.
        line = "mean_without <- people[visits <= 20, mean(visits)]\n"
        found = self.problems_after("solutions.R", line, line + "people[, visits := NULL]\n")
        self.assertIn("without-extreme-again: error: Object 'visits' not found", found)

    def test_a_typical_error_must_not_count_as_right(self) -> None:
        found = self.problems_after("tasks.json", '"tolerance": 0.005', '"tolerance": 3')
        self.assertIn("the typical error 5 would count as right", found)

    def test_the_lines_of_the_cheat_sheet_have_to_run_and_to_agree(self) -> None:
        found = self.problems_after("sheet_test.R", "expected = c(mean(sorted)", "expected = c(2")
        self.assertIn("The R lines of the cheat sheet miss an expected value: 1.5", found)
        found = self.problems_after("sheet_test.R", "value = visits", "count = visits")
        self.assertIn("01-cheat-sheet: error: object 'value' not found", found)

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

    def report(self, round_: int, reviewer: str, change: Callable[[dict], None] | None = None) -> None:
        """Fills in a prepared report completely. `change` alters it before it is saved."""
        path = self.work / f"round-{round_}" / reviewer / "report.json"
        report = json.loads(path.read_text(encoding="utf-8"))
        report.update(
            completed="2026-12-24",
            independent=True,
            approach="Read every part in the order of the learner, and compared it with the criteria. " * 2,
            verdict="The package teaches the mean step by step, and its numbers agree in all parts of it.",
            approved=True,
            findings=[],
        )
        for number, rating in enumerate(report["ratings"]):
            if rating["rating"] is None:
                rating.update(
                    rating=4, reason=f"Evidence number {number}: seen in the first section of this part."
                )
        for finding in report["earlier"]:
            finding["settled"] = True
        self.do_the_work(report["work"])
        if change:
            change(report)
        path.write_text(json.dumps(report), encoding="utf-8")

    def do_the_work(self, work: dict) -> None:
        """Fills in the part of the report that shows what a reviewer has done."""
        quiz = json.loads((self.folder / "quiz.json").read_text(encoding="utf-8"))
        questions = {question["id"]: question for question in quiz["questions"]}
        for part in work.get("minutes", {}):
            work["minutes"][part] = 12
        for entry in work.get("answers", []):
            question = questions.get(entry["id"], {"type": "code"})
            if question["type"] == "choice":
                options = quiz_sheet.shown_options(question)
                entry["answer"] = next(n for n, option in enumerate(options, 1) if option["correct"])
            else:
                entry["answer"] = question.get("answer", "in my own words")
        for entry in work.get("goals", []):
            entry.update(taught="idea", practised="first experiment", tested="Q1 (apply)")
        for number, entry in enumerate(work.get("statements", [])):
            entry.update(result="supported", place=f"section {number}, second sentence")
        if "calculations" in work:
            work["calculations"] = "Recalculated all means and medians of the texts with own code. " * 3
        for entry in work.get("changes", []):
            entry["checked"] = "Read the passage in its place; the number agrees with the quiz."

    def start(self, *options: object) -> tuple[int, str]:
        return run(review_brief, self.folder, self.work, *options)

    def collect(self, round_: int) -> tuple[int, str]:
        return run(collect_reviews, self.folder, self.work / f"round-{round_}")

    def reviews(self) -> dict:
        return json.loads((self.folder / "reviews.json").read_text(encoding="utf-8"))

    def answer(self, identifier: str, text: str) -> None:
        """The answer of the author to a finding."""
        reviews = self.reviews()
        for finding in reviews["findings"]:
            if finding["id"] == identifier:
                finding["resolution"] = text
        (self.folder / "reviews.json").write_text(json.dumps(reviews), encoding="utf-8")

    def append(self, file: str, text: str) -> None:
        with (self.folder / file).open("a", encoding="utf-8") as stream:
            stream.write(text)

    @staticmethod
    def raising(severity: str, criterion: str = "clarity") -> Callable[[dict], None]:
        """A report with one finding."""

        def change(report: dict) -> None:
            text = "The first section uses a symbol before it is explained, so the learner has to guess."
            finding = {"artifact": "explainer", "criterion": criterion, "severity": severity, "finding": text}
            report["findings"] = [finding]
            report["approved"] = severity == "minor"

        return change

    def assert_refused(self, change: Callable[[dict], None], message: str, reviewer: str = "method") -> None:
        """A report with this change is not accepted, for the reason given."""
        if not self.work.exists():
            self.start()
        for name in primer_format.REVIEWERS:
            self.report(1, name, change if name == reviewer else None)
        code, output = self.collect(1)
        self.assertEqual(code, 1)
        self.assertIn(message, output)
        self.assertFalse((self.folder / "reviews.json").exists())

    def test_a_package_is_released_after_two_rounds(self) -> None:
        self.assertEqual(self.start()[0], 0)
        folder = self.work / "round-1" / "learner"
        brief = (folder / "brief.md").read_text(encoding="utf-8")
        self.assertIn("exactly as the learner would", brief)
        self.assertNotIn("{{", brief)
        self.assertFalse((folder / "package" / "verification.json").exists(), "a record of the author")
        self.assertNotIn("Because:", (folder / "quiz.md").read_text(encoding="utf-8"))

        code, output = self.collect(1)
        self.assertEqual(code, 1)
        self.assertIn("The report of the reviewer learner cannot be used", output)
        self.assertFalse((self.folder / "reviews.json").exists())

        self.report(1, "learner", self.raising("serious"))
        self.report(1, "teaching")
        self.report(1, "method")
        code, output = self.collect(1)
        self.assertEqual(code, 1)
        self.assertIn("F1 (learner, explainer, serious)", output)
        self.assertEqual(run(seal_package, self.folder)[0], 1)
        with self.assertRaises(SystemExit):
            self.collect(1)  # The same findings must not appear twice

        # The next round waits for the answer of the author
        code, output = self.start()
        self.assertEqual((code, "F1" in output), (1, True))
        self.answer("F1", "The symbol is explained now.")
        self.append("explainer.md", "One more sentence.\n")

        # Everybody has judged the complete package, so all look at the small change
        code, output = self.start()
        self.assertEqual(code, 0)
        for reviewer in primer_format.REVIEWERS:
            self.assertIn(f"{reviewer} (changes in explainer.md)", output)
        folder = self.work / "round-2" / "learner"
        self.assertIn("+One more sentence.", (folder / "changes.diff").read_text(encoding="utf-8"))
        brief = (folder / "brief.md").read_text(encoding="utf-8")
        self.assertIn("judge the changes", brief)
        self.assertIn("Findings that are still open", brief)
        for reviewer in primer_format.REVIEWERS:
            self.report(2, reviewer)
        code, output = self.collect(2)
        self.assertEqual((code, "It can be sealed" in output), (0, True), output)
        self.assertTrue(self.reviews()["findings"][0]["settled"])
        with accepted_calculations():
            self.assertEqual(run(seal_package, self.folder)[0], 0)
        self.assertEqual(primer_format.validate(self.folder), [])
        self.assertIn("All reviewers have approved", self.start()[1])

    def test_a_large_change_needs_the_complete_task(self) -> None:
        def unread(report: dict) -> None:
            report["work"]["statements"][0]["result"] = "not_opened"
            report["approved"] = False

        self.start()
        for reviewer in primer_format.REVIEWERS:
            self.report(1, reviewer, unread if reviewer == "method" else None)
        self.collect(1)
        self.append("explainer.md", "One more sentence.\n")
        output = self.start()[1]
        self.assertIn("teaching (changes in explainer.md)", output)
        # A statement that nobody has compared with its source joins the look at the changes
        name = primer_format.load_json(self.folder / "claims.json")["claims"][0]["id"]
        self.assertIn(f"method (changes in explainer.md, claims.json, {name})", output)
        brief = (self.work / "round-2" / "method" / "brief.md").read_text(encoding="utf-8")
        self.assertIn(f"could not open the source of {name}", brief)

        self.assertIn("teaching (complete package)", self.start("--full")[1])
        brief = (self.work / "round-3" / "method" / "brief.md").read_text(encoding="utf-8")
        self.assertIn("The round before", brief)
        with mock.patch.object(review_brief, "SMALL_CHANGE", 0):
            self.assertIn("teaching (complete package)", self.start()[1])

    def test_a_criterion_that_is_new_stays_open(self) -> None:
        def older(report: dict) -> None:
            report["ratings"] = [entry for entry in report["ratings"] if entry["artifact"] != "sheet"]

        self.start()
        for reviewer in primer_format.REVIEWERS:
            self.report(1, reviewer)
        self.collect(1)
        path = self.work / "round-1" / "learner" / "report.json"
        report = json.loads(path.read_text(encoding="utf-8"))
        older(report)
        path.write_text(json.dumps(report), encoding="utf-8")
        self.append("explainer.md", "One more sentence.\n")
        self.start()
        ratings = primer_format.load_json(self.work / "round-2" / "learner" / "report.json")["ratings"]
        empty = [(entry["artifact"], entry["criterion"]) for entry in ratings if entry["rating"] is None]
        self.assertEqual(empty, [("sheet", "clarity")])

    def test_the_data_do_not_hide_a_change(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            package = Path(folder)
            (package / "practice" / "data").mkdir(parents=True)
            (package / "explainer.md").write_text("One two three.\n", encoding="utf-8")
            (package / "practice" / "practice.Rmd").write_text("Four five.\n", encoding="utf-8")
            (package / "practice" / "data" / "people.csv").write_text("a\n" * 500, encoding="utf-8")
            self.assertEqual(review_brief.words_in(package), 5)

    def test_new_data_are_named_and_not_counted(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            before, after = Path(folder, "before"), Path(folder, "after")
            name = "practice/data/people.csv"
            before.mkdir()
            (after / name).parent.mkdir(parents=True)
            (after / name).write_text("value\n" + "1\n" * 500, encoding="utf-8")
            self.assertEqual(review_brief.changed_words(before, after, [name]), 0)
            text = review_brief.difference(before, after, [name])
            self.assertEqual(text, f"The data file {name} has changed: 0 rows before, 500 rows now.\n")

    def test_confirmed_statements_are_carried_over_while_they_stay_the_same(self) -> None:
        self.start()
        for reviewer in primer_format.REVIEWERS:
            self.report(1, reviewer)
        self.collect(1)
        path = self.folder / "claims.json"
        claims = primer_format.load_json(path)
        claims["claims"][0]["note"] = "A new condition."
        primer_format.save_json(path, claims)
        self.start("--full")
        report = primer_format.load_json(self.work / "round-2" / "method" / "report.json")
        first, *others = report["work"]["statements"]
        self.assertIn("TODO", first["result"])
        self.assertEqual({entry["result"] for entry in others}, {"supported"})
        brief = (self.work / "round-2" / "method" / "brief.md").read_text(encoding="utf-8")
        self.assertIn(f"already filled in for {len(others)} statements", brief)

    def test_a_reused_identifier_is_noticed(self) -> None:
        self.start()
        for reviewer in primer_format.REVIEWERS:
            self.report(1, reviewer)
        self.collect(1)
        path = self.folder / "claims.json"
        claims = primer_format.load_json(path)
        name = claims["claims"][0]["id"]
        claims["claims"][0]["text"] = "Something entirely different stands here now, on another topic."
        primer_format.save_json(path, claims)
        _, output = self.start()
        self.assertIn("say something else than in the last round", output)
        self.assertRegex(output, rf"  {name} \(.*explainer\.md")

    def test_a_new_reader_means_a_new_look_by_the_learner(self) -> None:
        self.start()
        for reviewer in primer_format.REVIEWERS:
            self.report(1, reviewer)
        self.collect(1)
        path = self.folder / "package.json"
        manifest = primer_format.load_json(path)
        manifest["learner"]["note"] = "Knows nothing about means."
        primer_format.save_json(path, manifest)
        _, output = self.start()
        self.assertIn("learner (complete package)", output)
        self.assertIn("teaching (changes in package.json)", output)

    def test_a_moved_paragraph_is_no_change(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            before, after = Path(folder, "before"), Path(folder, "after")
            for root, text in [
                (before, "One two three.\n\nFour five.\n\nSix seven.\n"),
                (after, "Four five.\n\nSix eight.\n\nOne two three.\n"),
            ]:
                root.mkdir()
                (root / "text.md").write_text(text, encoding="utf-8")
            self.assertEqual(review_brief.changed_words(before, after, ["text.md"]), 2)

    def test_a_moved_question_is_no_change(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            before, after = Path(folder, "before"), Path(folder, "after")
            questions = [{"id": f"Q{n}", "prompt": f"Question number {n}"} for n in range(1, 5)]
            changed = [{**questions[3], "prompt": "Question number five"}, *questions[:3]]
            for root, entries in [(before, questions), (after, changed)]:
                root.mkdir()
                primer_format.save_json(root / "quiz.json", {"questions": entries})
            self.assertEqual(review_brief.changed_words(before, after, ["quiz.json"]), 2)
            lines = review_brief.difference(before, after, ["quiz.json"]).splitlines()
            self.assertEqual(lines[0], "The order of questions has changed. It is now Q4, Q1, Q2, Q3.")
            marked = [line for line in lines[3:] if line.startswith(("+", "-"))]
            self.assertEqual([line[0] for line in marked], ["-", "+"], marked)

    def test_minor_findings_leave_the_approval_valid(self) -> None:
        self.start()
        self.report(1, "learner", self.raising("minor"))
        self.report(1, "teaching")
        self.report(1, "method")
        code, output = self.collect(1)
        self.assertEqual((code, "1 minor findings are open" in output), (0, True), output)
        with accepted_calculations():
            self.assertEqual(run(seal_package, self.folder)[0], 0)

    def test_a_second_look_stands_in_its_own_field(self) -> None:
        self.start()
        self.report(1, "learner", self.raising("serious"))
        self.report(1, "teaching")
        self.report(1, "method")
        self.collect(1)
        self.answer("F1", "The user has decided to keep the text.")

        def not_yet(report: dict) -> None:
            report["earlier"][0].update(settled=False, comment="The symbol still lacks its meaning.")
            report["approved"] = False

        self.start()
        self.report(2, "learner", not_yet)
        code, output = self.collect(2)
        self.assertEqual((code, "Second look: The symbol still lacks" in output), (1, True), output)
        finding = self.reviews()["findings"][0]
        self.assertEqual((finding["resolution"], finding["settled"]), ("", False))
        self.assertNotIn("Second look", finding["finding"])

    def test_a_round_that_was_broken_off_does_not_count(self) -> None:
        self.start()
        self.start()
        self.assertFalse((self.work / "round-2" / "learner" / "earlier-ratings.json").exists())
        for reviewer in primer_format.REVIEWERS:
            self.report(2, reviewer)
        self.assertEqual(self.collect(2)[0], 0)

    def test_the_work_folder_may_be_gone(self) -> None:
        self.start()
        self.report(1, "learner", self.raising("serious"))
        self.report(1, "teaching")
        self.report(1, "method")
        self.collect(1)
        self.answer("F1", "The symbol is explained now.")
        shutil.rmtree(self.work)
        self.start()
        folder = self.work / "round-1" / "learner"
        self.assertIn("Findings that are still open", (folder / "brief.md").read_text(encoding="utf-8"))
        self.assertFalse((folder / "changes.diff").exists())

    def test_a_reviewer_receives_texts_results_and_wishes(self) -> None:
        extra = self.work.parent / "extra"
        extra.mkdir()
        (extra / "toy-start.png").write_bytes(b"picture")
        wishes = self.work.parent / "wishes.md"
        wishes.write_text("Code with data.table, please.\n", encoding="utf-8")
        self.start("--texts", extra, "--results", extra, "--wishes", wishes, "--zip")
        for reviewer in primer_format.REVIEWERS:
            folder = self.work / "round-1" / reviewer
            self.assertTrue((folder / "results" / "toy-start.png").exists())
            self.assertEqual((folder / "sources").exists(), reviewer == "method")
            self.assertIn("data.table, please", (folder / "brief.md").read_text(encoding="utf-8"))
            self.assertTrue(folder.with_suffix(".zip").exists())
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.start("--texts", self.work.parent / "nowhere")
        self.assertFalse((self.work / "round-2").exists())

    def test_every_reviewer_knows_the_standing_wishes_and_the_neighbours(self) -> None:
        packages = self.work.parent / "packages"
        topics = [{"id": name} for name in ("arithmetic-mean", "median", "mode")]
        primer_format.save_json(packages_file(packages), {"areas": [{"topics": topics}], "next": []})
        for name in ("median", "mode"):
            shutil.copytree(EXAMPLE, packages / name)
        (packages / "mode" / "seal.json").unlink()  # in preparation, so it is no neighbour yet
        self.start("--packages", packages)
        for reviewer in primer_format.REVIEWERS:
            folder = self.work / "round-1" / reviewer
            brief = (folder / "brief.md").read_text(encoding="utf-8")
            self.assertIn("**One level.**", brief)
            self.assertNotIn("{{", brief)
            self.assertEqual([path.name for path in (folder / "neighbours").iterdir()], ["median.md"])

    def test_empty_reports_are_refused(self) -> None:
        def short(report: dict) -> None:
            report["ratings"][0]["reason"] = "ok"

        def repeated(report: dict) -> None:
            for rating in report["ratings"]:
                rating["reason"] = "Everything in this part is right and well explained."

        def without_work(report: dict) -> None:
            report["work"] = {}

        self.assert_refused(short, "the reason for correctness of explainer has 2 characters")
        self.assert_refused(repeated, "ratings have the same reason")
        self.assert_refused(without_work, "work needs the fields calculations, statements")

    def test_a_low_rating_needs_a_finding_and_blocks_the_approval(self) -> None:
        def low(report: dict) -> None:
            report["ratings"][1]["rating"] = 3

        self.assert_refused(low, "correctness of toy is rated too low for a release, but no finding says why")
        self.assert_refused(low, "approved is true although correctness of toy is rated too low")

    def test_the_answers_of_the_learner_are_compared_with_the_key(self) -> None:
        def wrong(report: dict) -> None:
            report["work"]["answers"][1]["answer"] = 99

        def explained(report: dict) -> None:
            wrong(report)
            report["work"]["answers"][1]["comment"] = "I divided by the largest value."

        self.assert_refused(wrong, "your answer to Q2 differs from the key", "learner")
        for reviewer in primer_format.REVIEWERS:
            self.report(1, reviewer, explained if reviewer == "learner" else None)
        code, output = self.collect(1)
        self.assertEqual((code, "answered Q2 differently: I divided" in output), (0, True), output)

    def test_a_number_may_be_written_as_text(self) -> None:
        for answer, number in {" 0.48 ": 0.48, "−2": -2, "3": 3, "about 3": "about 3"}.items():
            self.assertEqual(review_report.plain_number(answer), number)
        self.assertIs(type(review_report.plain_number("3")), int)

    def test_every_statement_and_goal_needs_a_result(self) -> None:
        def unopened(report: dict) -> None:
            report["work"]["statements"][0]["result"] = "not_opened"

        def wrong(report: dict) -> None:
            report["work"]["statements"][0]["result"] = "change"

        def forgotten(report: dict) -> None:
            del report["work"]["statements"][0]

        def gap(report: dict) -> None:
            report["work"]["goals"][0]["tested"] = ""

        self.assert_refused(unopened, "approved is true although these statements were not compared: C1")
        self.assert_refused(wrong, "C1 has to change, but no finding names it")
        self.assert_refused(forgotten, "no result for C1")
        self.assert_refused(gap, "the places for G1 are not filled in", "teaching")

    def test_a_review_before_the_texts_arrive_cannot_release_the_package(self) -> None:
        path = self.folder / "sources.json"
        content = json.loads(path.read_text(encoding="utf-8"))
        content["sources"][3]["key"] = True
        path.write_text(json.dumps(content), encoding="utf-8")
        code, output = self.start()
        self.assertEqual((code, "the method reviewer waits" in output), (0, True))
        self.assertFalse((self.work / "round-1" / "method").exists())
        brief = (self.work / "round-1" / "learner" / "brief.md").read_text(encoding="utf-8")
        self.assertIn("- S4 is needed in full text.", brief)

        for reviewer in ("learner", "teaching"):
            self.report(1, reviewer)
        code, output = self.collect(1)
        self.assertEqual((code, "method: no report yet" in output), (1, True))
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

    def test_a_quiz_that_needs_other_parts_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as workspace:
            folder = Path(shutil.copytree(EXAMPLE, Path(workspace) / "arithmetic-mean"))
            _, output = run(check_style, folder)
            self.assertNotIn("points to another part", output)
            quiz = primer_format.load_json(folder / "quiz.json")
            quiz["questions"][0]["hints"][0] = "Think of the example in the explainer."
            primer_format.save_json(folder / "quiz.json", quiz)
            _, output = run(check_style, folder)
            self.assertIn("quiz.json.Q1.hints[0]  points to another part: the explainer", output)

    def test_finished_standard_errors_are_reported(self) -> None:
        with tempfile.TemporaryDirectory() as workspace:
            folder = Path(shutil.copytree(EXAMPLE, Path(workspace) / "arithmetic-mean"))
            with (folder / "practice" / "solutions.R").open("a", encoding="utf-8") as file:
                file.write("standard_error <- 0.031\nx + c(lower = -1.96, upper = 1.96) * se\n")
            _, output = run(check_style, folder)
            self.assertEqual(output.count("finished number"), 1)
            self.assertIn("finished number: standard_error <- 0.031", output)

    def test_typical_errors_with_too_few_digits_are_reported(self) -> None:
        with tempfile.TemporaryDirectory() as workspace:
            folder = Path(shutil.copytree(EXAMPLE, Path(workspace) / "arithmetic-mean"))
            _, output = run(check_style, folder)
            self.assertNotIn("slip with too few digits", output)

            # The learner rounds 11.25 to a whole number, and the author has cut off -212.063
            quiz = primer_format.load_json(folder / "quiz.json")
            question = next(entry for entry in quiz["questions"] if entry["type"] == "number")
            question.update(decimals=0, tolerance=0.1, slips=[{"value": 11.25, "feedback": "Wrong."}])
            primer_format.save_json(folder / "quiz.json", quiz)
            tasks = primer_format.load_json(folder / "practice" / "tasks.json")
            tasks["tasks"][0]["checks"][0].update(
                tolerance=0.02,
                slips=[{"value": -212.0, "feedback": "Wrong."}, {"value": 5, "feedback": "Wrong."}],
            )
            primer_format.save_json(folder / "practice" / "tasks.json", tasks)
            _, output = run(check_style, folder)
            self.assertEqual(output.count("slip with too few digits"), 2)
            self.assertIn("11.25 is entered as 11", output)

    def test_the_minutes_are_estimated(self) -> None:
        minutes = validate_package.estimated_minutes(EXAMPLE)
        self.assertEqual(sorted(minutes), ["case", "explainer", "practice", "quiz", "toy"])
        self.assertEqual((minutes["quiz"], minutes["practice"]), (16, 25.5))
        _, output = run(validate_package, EXAMPLE)
        # The figure of the example does not follow the template, so nothing can be counted there
        self.assertIn("explainer 15 (11), toy 15, case 12 (3), quiz 18 (16), practice 25 (26)", output)

    def test_an_important_source_without_a_statement_is_named(self) -> None:
        already = validate_package.unused_key_sources(EXAMPLE)
        with tempfile.TemporaryDirectory() as workspace:
            folder = Path(workspace) / "package"
            shutil.copytree(EXAMPLE, folder)
            claims = json.loads((folder / "claims.json").read_text(encoding="utf-8"))
            sources = json.loads((folder / "sources.json").read_text(encoding="utf-8"))["sources"]
            keys = [source["id"] for source in sources if source["key"]]
            key = next(name for name in keys if name not in already)
            for claim in claims["claims"]:
                claim["support"] = [entry for entry in claim["support"] if entry["source"] != key]
            (folder / "claims.json").write_text(json.dumps(claims), encoding="utf-8")
            self.assertEqual(set(validate_package.unused_key_sources(folder)), {key, *already})

    def test_passages_copied_from_a_source_are_found(self) -> None:
        with tempfile.TemporaryDirectory() as workspace:
            folder = Path(shutil.copytree(EXAMPLE, Path(workspace) / "arithmetic-mean"))
            texts = Path(workspace) / "texts"
            texts.mkdir()
            # A word that is divided at the end of a line, formatting, and a file without text
            (texts / "S1.txt").write_text(
                "Every obser-\nvation pulls on the balance point with its distance.", encoding="utf-8"
            )
            (texts / "S2.xml").write_text("<p>Six words in <i>a row</i> are common.</p>", encoding="utf-8")
            (texts / "S3.rda").write_bytes(b"\x00")
            with (folder / "case.md").open("a", encoding="utf-8") as file:
                file.write("\nEvery observation pulls on the balance point with its distance.\n")
                file.write("\nSix words in a row are no copy.\n")
            _, output = run(check_style, folder, "--texts", texts)
            self.assertIn("10 words in a row as in S1.txt: every observation pulls on", output)
            self.assertNotIn("as in S2.xml", output)
            self.assertIn("Compared with 2 texts: S1.txt, S2.xml", output)

            (texts / "S4.pdf").write_bytes(b"%PDF-1.4")
            with (
                mock.patch.object(check_style.shutil, "which", return_value=None),
                self.assertRaisesRegex(SystemExit, "pdftotext is needed to read S4.pdf"),
            ):
                run(check_style, folder, "--texts", texts)

    def test_unfinished_packages_are_not_sealed(self) -> None:
        with tempfile.TemporaryDirectory() as workspace, accepted_calculations():
            folder = Path(shutil.copytree(EXAMPLE, Path(workspace) / "arithmetic-mean"))
            self.assertEqual(run(seal_package, folder)[0], 0)
            path = folder / "verification.json"
            record = json.loads(path.read_text(encoding="utf-8"))
            record["steps"][2]["result"] = "open"
            path.write_text(json.dumps(record), encoding="utf-8")
            (folder / "seal.json").unlink()
            code, output = run(seal_package, folder)
            self.assertEqual(code, 1)
            self.assertIn("verification.json", output)

    def test_a_changed_package_needs_a_new_version(self) -> None:
        with tempfile.TemporaryDirectory() as workspace, accepted_calculations():
            folder = Path(shutil.copytree(EXAMPLE, Path(workspace) / "arithmetic-mean"))
            with (folder / "case.md").open("a", encoding="utf-8") as file:
                file.write("One more sentence.\n")
            code, output = run(seal_package, folder)
            self.assertEqual((code, "Raise the" in output), (1, True), output)

    def test_broken_calculations_are_not_sealed(self) -> None:
        with tempfile.TemporaryDirectory() as workspace:
            folder = Path(shutil.copytree(EXAMPLE, Path(workspace) / "arithmetic-mean"))
            (folder / "seal.json").unlink()
            with accepted_calculations(("group-means: the solution gives 9, expected is 8",)):
                code, output = run(seal_package, folder)
            self.assertEqual((code, "the solution gives 9" in output), (1, True))
            self.assertFalse((folder / "seal.json").exists())


class Marking(unittest.TestCase):
    """The test of the rubrics with sample answers."""

    def test_differences_are_found(self) -> None:
        packages = EXAMPLE.parent
        quiz = primer_format.load_json(EXAMPLE / "quiz.json")
        question = next(entry for entry in quiz["questions"] if entry["type"] == "text")
        good = {entry["id"]: "met" for entry in question["rubric"]}
        samples = [
            {
                "package": EXAMPLE.name,
                "question": question["id"],
                "note": note,
                "answer": note,
                "verdicts": given,
            }
            for note, given in (("complete", good), ("empty", dict.fromkeys(good, "missing")))
        ]
        with tempfile.TemporaryDirectory() as workspace:
            path, folder = Path(workspace) / "samples.json", Path(workspace) / "agent"
            primer_format.save_json(path, {"samples": samples})
            run(marking_test, "prepare", packages, path, folder)
            self.assertIn("Judge every criterion", (folder / "instructions.md").read_text(encoding="utf-8"))
            for file in sorted(folder.glob("0*.md")):
                message = file.read_text(encoding="utf-8")
                self.assertNotIn("met", message.split("<learner_answer>")[1])  # the expectation stays hidden
                criteria = [{"id": name, "verdict": "met"} for name in good]
                primer_format.save_json(file.with_suffix(".json"), {"criteria": criteria})
            code, output = run(marking_test, "compare", packages, path, folder)
        self.assertEqual(code, 1)
        self.assertIn("ok    arithmetic-mean", output)
        self.assertIn("1 of 2 answers were wrongly passed or failed", output)

    def test_the_samples_of_the_repository_fit_the_packages(self) -> None:
        samples = primer_format.load_json(ROOT / "app" / "tests" / "tutor" / "answers.json")["samples"]
        for sample in samples:
            with self.subTest(sample["package"], question=sample["question"], note=sample["note"]):
                marking_test.read_question(ROOT / "packages", sample)


class Areas(unittest.TestCase):
    """The roadmap of all topics."""

    def setUp(self) -> None:
        self.content = primer_format.load_json(ROOT / "packages" / "areas.json")

    def test_the_repository_has_a_topic_for_every_package(self) -> None:
        code, output = run(areas, ROOT / "packages")
        self.assertEqual(code, 0, output)
        self.assertIn("The concentration index (concentration-index): ready, core", output)
        self.assertIn("      data: NHANES 2009-2010", output)

    def test_mistakes_are_reported(self) -> None:
        first = self.content["areas"][0]
        first["topics"][1]["id"] = first["topics"][0]["id"]
        first["topics"][2]["why"] = "x" * 201
        self.content["next"][0] = "unknown-topic"
        self.content["next"][1] = "concentration-index"
        found = "\n".join(areas.problems(self.content, ["concentration-index", "new-package"]))
        for text in [
            "concentration-index stands there 2 times",
            "why needs 1 to 200 characters",
            "The package new-package belongs to no area",
            "next names the unknown topic unknown-topic",
            "next names concentration-index, which has a package",
        ]:
            with self.subTest(text):
                self.assertIn(text, found)
        del self.content["next"]
        self.assertEqual(list(areas.problems(self.content, [])), ['the file lacks the field "next"'])


class Documents(unittest.TestCase):
    """The skill is complete on its own, so some files exist twice."""

    def test_the_copies_agree(self) -> None:
        practice = ROOT / "app" / "crates" / "primer-core" / "src" / "practice"
        for copy, original in [
            (SKILL / "references" / "package-format.md", ROOT / "docs" / "package-format.md"),
            (SKILL / "scripts" / "refused.txt", practice / "refused.txt"),
        ]:
            with self.subTest(copy.name):
                self.assertEqual(copy.read_bytes(), original.read_bytes())

    def test_the_instructions_name_the_current_version(self) -> None:
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        version, number = primer_format.SKILL_VERSION, primer_format.FORMAT_VERSION
        self.assertIn(f"Version {version} of the skill, for package format {number}.", text)
        description = next(line for line in text.split("\n") if line.startswith("description: "))
        self.assertLessEqual(len(description.removeprefix("description: ")), 1024)

    def test_the_instructions_name_only_files_that_exist(self) -> None:
        for document in [SKILL / "SKILL.md", *(SKILL / "references").glob("*.md")]:
            for name in re.findall(r"`((?:scripts|references|assets)/[\w./-]+)", document.read_text("utf-8")):
                with self.subTest(document.name, file=name):
                    self.assertTrue((SKILL / name).exists())


if __name__ == "__main__":
    unittest.main()
