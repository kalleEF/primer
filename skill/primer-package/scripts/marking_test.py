"""Tests whether the rubrics of written answers lead to the marking that the author expects.

The app lets Claude mark an answer in own words with the rules in `references/marking-rules.md` and
the rubric of the question. A rubric can be clear to its author and still lead to different points
from one marking to the next. This script prepares sample answers with known quality for separate
agents and compares their marking with the expected one.

    python marking_test.py prepare PACKAGES SAMPLES FOLDER [--seed 1]
    python marking_test.py compare PACKAGES SAMPLES FOLDER [FOLDER ...]

PACKAGES is the folder with the packages. SAMPLES is a JSON file. The samples of released packages stand
in `app/tests/tutor/answers.json` of the repository:

    {"samples": [{"package": "g-computation", "question": "Q8", "note": "complete, in other words",
                  "answer": "...", "verdicts": {"r1": "met", "r2": "partly", "r3": "missing"}}]}

`prepare` writes one file for each sample in random order. The names say nothing about the quality.
Each agent gets a folder of its own, prepared with another seed, and writes its marking of `07.md`
to `07.json`.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

RULES = Path(__file__).parent.parent / "references" / "marking-rules.md"
WORTH = {"met": 1.0, "partly": 0.5, "missing": 0.0}
PASS = 0.75  # share of the points from which the app counts an answer as correct


def read_question(packages: Path, sample: dict) -> dict:
    """The question of a sample."""
    quiz = json.loads((packages / sample["package"] / "quiz.json").read_text(encoding="utf-8"))
    found = [entry for entry in quiz["questions"] if entry["id"] == sample["question"]]
    if not found or found[0]["type"] != "text":
        sys.exit(f"{sample['package']} has no question {sample['question']} with an answer in own words.")
    if sorted(sample["verdicts"]) != sorted(entry["id"] for entry in found[0]["rubric"]):
        sys.exit(f"{sample['package']}, {sample['question']}: verdicts and rubric name different criteria.")
    return found[0]


def marking_message(question: dict, answer: str) -> str:
    """The message that the app sends. Its own version is in `tutor/marking.rs`."""
    rubric = "".join(f"{entry['id']}: {entry['criterion']}\n" for entry in question["rubric"])
    return (
        f"<question>\n{question['prompt'].strip()}\n</question>\n\n<rubric>\n{rubric}</rubric>\n\n"
        f"<model_answer>\n{question['model_answer'].strip()}\n</model_answer>\n\n"
        f"<learner_answer>\n{answer.strip()}\n</learner_answer>"
    )


def order_of(samples: list[dict], seed: int) -> list[int]:
    """Random order of the samples, the same for the same seed."""
    order = list(range(len(samples)))
    random.Random(seed).shuffle(order)
    return order


def prepare(packages: Path, samples: list[dict], folder: Path, seed: int) -> None:
    """Writes the files for one agent."""
    folder.mkdir(parents=True)
    task = (
        "\n## Form of the result\n\n"
        "The files `01.md`, `02.md` and so on belong to different learners. Judge each one as if it were "
        "the only one. Write the result for `01.md` to `01.json`, and so on, in this form, with one entry "
        "for each criterion of the rubric in its order:\n\n"
        '    {"criteria": [{"id": "r1", "verdict": "met", "reason": "…", "evidence": "…"}], "advice": "…"}\n'
    )
    (folder / "instructions.md").write_text(RULES.read_text(encoding="utf-8") + task, encoding="utf-8")
    (folder / "seed.txt").write_text(f"{seed}\n", encoding="utf-8")
    for number, index in enumerate(order_of(samples, seed), start=1):
        message = marking_message(read_question(packages, samples[index]), samples[index]["answer"])
        (folder / f"{number:02}.md").write_text(message + "\n", encoding="utf-8")
    print(f"{len(samples)} answers in {folder}")


def share(question: dict, verdicts: dict[str, str]) -> float:
    """Share of the points, as the app calculates it."""
    points = {entry["id"]: entry["points"] for entry in question["rubric"]}
    return sum(WORTH[verdicts[name]] * value for name, value in points.items()) / sum(points.values())


def compare(packages: Path, samples: list[dict], folders: list[Path]) -> bool:
    """Compares the markings with the expected ones. The result says whether every judgement agrees."""
    markings = []
    for folder in folders:
        seed = int((folder / "seed.txt").read_text(encoding="utf-8"))
        results = {}
        for number, index in enumerate(order_of(samples, seed), start=1):
            reply = json.loads((folder / f"{number:02}.json").read_text(encoding="utf-8"))
            results[index] = {entry["id"]: entry["verdict"] for entry in reply["criteria"]}
        markings.append(results)

    same = total = wrong = unstable = 0
    for index, sample in enumerate(samples):
        question = read_question(packages, sample)
        expected = sample["verdicts"]
        passed = share(question, expected) >= PASS
        judged = [share(question, results[index]) >= PASS for results in markings]
        lines = []
        for name, verdict in sorted(expected.items()):
            given = [results[index][name] for results in markings]
            same += sum(entry == verdict for entry in given)
            total += len(given)
            if any(entry != verdict for entry in given):
                lines.append(f"      {name}: expected {verdict}, given {', '.join(given)}")
        wrong += sum(entry != passed for entry in judged)
        unstable += len(set(judged)) > 1
        shares = ", ".join(f"{share(question, results[index]):.2f}" for results in markings)
        mark = "ok   " if all(entry == passed for entry in judged) else "WRONG"
        print(
            f"{mark} {sample['package']} {sample['question']}, {sample['note']}: "
            f"expected {share(question, expected):.2f}, given {shares}"
        )
        print("\n".join(lines) + ("\n" if lines else ""), end="")
    print(
        f"\n{same} of {total} verdicts as expected. {wrong} of {len(samples) * len(folders)} answers were "
        f"wrongly passed or failed. {unstable} of {len(samples)} answers got both results."
    )
    return wrong == 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("task", choices=["prepare", "compare"])
    parser.add_argument("packages", type=Path)
    parser.add_argument("samples", type=Path)
    parser.add_argument("folders", type=Path, nargs="+")
    parser.add_argument("--seed", type=int, default=1)
    options = parser.parse_args()
    samples = json.loads(options.samples.read_text(encoding="utf-8"))["samples"]
    if options.task == "prepare":
        for number, folder in enumerate(options.folders):
            prepare(options.packages, samples, folder, options.seed + number)
        return 0
    return 0 if compare(options.packages, samples, options.folders) else 1


if __name__ == "__main__":
    sys.exit(main())
