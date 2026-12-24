"""Prints the quiz of a package for a blind test.

    python quiz_sheet.py FOLDER          questions only, options in random order
    python quiz_sheet.py FOLDER --key    the answer key, to compare afterwards

Solve the sheet and write down every answer before you look at the key.
"""

import argparse
import json
import random
import sys
from pathlib import Path


def question_text(question: dict) -> str:
    """One question as the learner sees it before the first hint."""
    lines = [f"{question['id']}  ({question['type']}, goal {question['goal']})", f"    {question['prompt']}"]
    if question["type"] == "choice":
        options = list(question["options"])
        # The same order in every run, but independent of the order in the file
        random.Random(question["id"] + question["prompt"]).shuffle(options)
        lines += [f"    [{number}] {option['text']}" for number, option in enumerate(options, start=1)]
    elif question["type"] == "number":
        unit = question.get("unit")
        lines.append(f"    Answer with {question['decimals']} decimals{f' in {unit}' if unit else ''}")
    return "\n".join(lines)


def key_text(question: dict) -> str:
    """The answer key with everything that a comparison needs."""
    lines = [question["id"]]
    if question["type"] == "choice":
        for option in question["options"]:
            mark = "correct" if option["correct"] else "wrong"
            lines.append(f"    {mark}: {option['text']} ({option['feedback']})")
    elif question["type"] == "number":
        lines.append(f"    {question['answer']} (tolerance {question['tolerance']})")
        for slip in question.get("slips", []):
            lines.append(f"    typical slip {slip['value']}: {slip['feedback']}")
    else:
        for criterion in question["rubric"]:
            lines.append(f"    {criterion['points']} points: {criterion['criterion']}")
        lines.append(f"    Model answer: {question['model_answer']}")
    lines += [f"    Hint: {hint}" for hint in question["hints"]]
    lines.append(f"    Because: {question['explanation']}")
    return "\n".join(lines)


def sheet(folder: Path, *, key: bool = False) -> str:
    """The complete quiz of a package, without or with the answers."""
    quiz = json.loads((folder / "quiz.json").read_text(encoding="utf-8"))
    write = key_text if key else question_text
    return "\n\n".join(write(question) for question in quiz["questions"]) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Print the quiz of a Primer package.")
    parser.add_argument("folder", type=Path, help="package folder")
    parser.add_argument("--key", action="store_true", help="print the answer key instead")
    options = parser.parse_args()
    print(sheet(options.folder, key=options.key))
    return 0


if __name__ == "__main__":
    sys.exit(main())
