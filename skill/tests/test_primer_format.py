"""Tests of the Python validator with the shared examples in `fixtures/`."""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skill" / "primer-package" / "scripts"
FIXTURES = ROOT / "fixtures"
sys.path.insert(0, str(SCRIPTS))

import primer_format  # noqa: E402


def apply(folder: Path, edit: dict) -> None:
    """Applies one change from `faults.json`."""
    path = folder / edit["file"]
    path.parent.mkdir(parents=True, exist_ok=True)
    if edit.get("delete"):
        path.unlink()
    elif "write" in edit:
        path.write_text(edit["write"], encoding="utf-8", newline="")
    elif "append" in edit:
        text = path.read_bytes().decode("utf-8") + edit["append"]
        path.write_text(text, encoding="utf-8", newline="")
    elif "find" in edit:
        text = path.read_bytes().decode("utf-8")
        assert edit["find"] in text, f"{edit['find']!r} is not in {edit['file']}"
        path.write_text(text.replace(edit["find"], edit["replace"]), encoding="utf-8", newline="")
    elif "hex" in edit:
        path.write_bytes(bytes.fromhex(edit["hex"]))
    elif "repeat" in edit:
        path.write_text(edit["repeat"] * edit["times"], encoding="utf-8", newline="")
    else:
        value = json.loads(path.read_text(encoding="utf-8"))
        *parents, last = edit.get("set") or edit["unset"]
        target = value
        for key in parents:
            target = target[key]
        if "set" in edit:
            target[last] = edit["value"]
        else:
            del target[last]
        path.write_text(json.dumps(value), encoding="utf-8", newline="")


class SharedExamples(unittest.TestCase):
    """Every fault has to lead to exactly the expected codes."""

    @classmethod
    def setUpClass(cls) -> None:
        shared = json.loads((FIXTURES / "faults.json").read_text(encoding="utf-8"))
        cls.base = FIXTURES / shared["base"]
        cls.faults = shared["faults"]

    def test_the_example_is_valid(self) -> None:
        self.assertEqual(primer_format.validate(self.base), [])

    def test_faults(self) -> None:
        for fault in self.faults:
            with self.subTest(fault["name"]), tempfile.TemporaryDirectory() as workspace:
                folder = Path(workspace) / self.base.name
                shutil.copytree(self.base, folder)
                for edit in fault["edits"]:
                    apply(folder, edit)
                issues = primer_format.validate(folder, fault.get("stage", primer_format.DRAFT))
                self.assertEqual(
                    sorted({issue.code for issue in issues}),
                    fault["expect"],
                    "\n".join(map(str, issues)),
                )


class Words(unittest.TestCase):
    """The same examples as in the Rust tests."""

    def test_words_are_counted_without_numbers_formulas_and_markup(self) -> None:
        text = "The index $C = 1$ is well-known, isn't it? [Yes.]{C1}"
        self.assertEqual(primer_format.count_words(text), 7)
        text = "Value 0.039 in [this table](https://example.org/a b), 3rd row."
        self.assertEqual(primer_format.count_words(text), 6)
        self.assertEqual(primer_format.count_words("See ![a curve](figures/curve.svg) below."), 2)


if __name__ == "__main__":
    unittest.main()
