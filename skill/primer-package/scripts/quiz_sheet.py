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


def print_question(question: dict) -> None:
    """One question as the learner sees it before the first hint."""
    print(f"{question['id']}  ({question['type']}, goal {question['goal']})")
    print(f"    {question['prompt']}")
    if question["type"] == "choice":
        options = list(question["options"])
        # The same order in every run, but independent of the order in the file
        random.Random(question["id"] + question["prompt"]).shuffle(options)
        for number, option in enumerate(options, start=1):
            print(f"    [{number}] {option['text']}")
    elif question["type"] == "number":
        unit = question.get("unit")
        print(f"    Answer with {question['decimals']} decimals{f' in {unit}' if unit else ''}")
    print()


def print_key(question: dict) -> None:
    """The answer key with everything that a comparison needs."""
    print(question["id"])
    if question["type"] == "choice":
        correct = next(option for option in question["options"] if option["correct"])
        print(f"    {correct['text']}")
    elif question["type"] == "number":
        print(f"    {question['answer']} (tolerance {question['tolerance']})")
        for slip in question.get("slips", []):
            print(f"    typical slip {slip['value']}: {slip['feedback']}")
    else:
        for criterion in question["rubric"]:
            print(f"    {criterion['points']} points: {criterion['criterion']}")
        print(f"    Model answer: {question['model_answer']}")
    print(f"    Because: {question['explanation']}\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Print the quiz of a Primer package.")
    parser.add_argument("folder", type=Path, help="package folder")
    parser.add_argument("--key", action="store_true", help="print the answer key instead")
    options = parser.parse_args()
    quiz = json.loads((options.folder / "quiz.json").read_text(encoding="utf-8"))
    for question in quiz["questions"]:
        if options.key:
            print_key(question)
        else:
            print_question(question)
    return 0


if __name__ == "__main__":
    sys.exit(main())
