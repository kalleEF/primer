"""The report of an independent reviewer: the prepared form and the rules for a complete one.

Ratings alone do not show that somebody has done the work. Each role therefore also delivers something
that can be checked: the learner answers every question and task, the teaching reviewer locates every
goal, and the method reviewer states the result for every statement. A reviewer who only looks at
changes says for each changed file what was checked.
"""

from __future__ import annotations

import datetime
import re
from collections import Counter
from collections.abc import Iterator

from primer_format import (
    ARTIFACTS,
    CRITERIA,
    PARTS,
    REVIEW_TEXT,
    OneOf,
    Whole,
    is_number,
    structure_problem,
)
from quiz_sheet import shown_options

SHORTEST = {"approach": 150, "verdict": 80, "reason": 40, "finding": 60, "place": 15, "comment": 20}
TIMES_THE_SAME = 2  # how often a reviewer may give the same reason

RATING = {
    "artifact": OneOf(ARTIFACTS),
    "criterion": OneOf(tuple(CRITERIA)),
    "rating": Whole(4),
    "reason": str,
}
FINDING = {
    "artifact": OneOf(ARTIFACTS),
    "criterion": OneOf(tuple(CRITERIA)),
    "severity": OneOf(("serious", "minor")),
    "finding": str,
}
EARLIER = {
    "id": str,
    "artifact": str,
    "criterion": str,
    "severity": str,
    "finding": str,
    "reply": str,
    "resolution": str,
    "settled": bool,
    "comment": str,
}
STATEMENT = {"id": str, "result": OneOf(("supported", "change", "not_opened")), "place": str}
GOAL = {"goal": str, "taught": str, "practised": str, "tested": str}
CHANGE = {"file": str, "checked": str}


# ------------------------------------------------------------------------------------------------
# Form
# ------------------------------------------------------------------------------------------------


def empty_statement(identifier: str) -> dict:
    return {
        "id": identifier,
        "result": "TODO supported, change or not_opened",
        "place": "TODO the words or numbers in the source that decide it",
    }


def work_form(reviewer: str, data: dict[str, dict]) -> dict:
    """The part of the report that belongs to the role."""
    if reviewer == "learner":
        tasks = [task["chunk"] for task in data["practice/tasks.json"]["tasks"]]
        questions = [question["id"] for question in data["quiz.json"]["questions"]]
        return {
            "minutes": dict.fromkeys(PARTS),
            "answers": [{"id": name, "answer": None, "comment": ""} for name in questions + tasks],
        }
    if reviewer == "teaching":
        return {
            "goals": [
                {
                    "goal": goal["id"],
                    "taught": "TODO sections",
                    "practised": "TODO check questions, experiments, tasks",
                    "tested": "TODO questions and tasks, with the level: recall, understand, apply, judge",
                }
                for goal in data["package.json"]["goals"]
            ]
        }
    return {
        "statements": [empty_statement(claim["id"]) for claim in data["claims.json"]["claims"]],
        "calculations": "TODO which numbers you recalculated, how, and which ones differed",
    }


def rating_form(reviewer: str) -> list[dict]:
    """One empty rating for each pair of criterion and artifact."""
    return [
        {"artifact": artifact, "criterion": name, "rating": None, "reason": "TODO place and evidence"}
        for name, criterion in CRITERIA.items()
        if criterion.reviewer == reviewer
        for artifact in criterion.artifacts
    ]


def form(reviewer: str, content: str, work: dict, ratings: list[dict], earlier: list[dict]) -> dict:
    """The prepared report. Every null and every TODO has to be replaced."""
    return {
        "reviewer": reviewer,
        "content": content,
        "completed": "TODO date as YYYY-MM-DD",
        "independent": None,
        "approach": "TODO what you did, with counts",
        "verdict": "TODO your judgement in two to five sentences",
        "approved": None,
        "work": work,
        "ratings": ratings,
        "earlier": earlier,
        "findings": [
            {
                "artifact": f"TODO {', '.join(ARTIFACTS[:-1])} or {ARTIFACTS[-1]}",
                "criterion": "TODO one of your criteria",
                "severity": "TODO serious or minor",
                "finding": "TODO where, what, why it matters, what would solve it",
            }
        ],
    }


# ------------------------------------------------------------------------------------------------
# Rules
# ------------------------------------------------------------------------------------------------


def text_problem(text: object, kind: str, place: str) -> str | None:
    """A text has to be finished, long enough to say something, and short enough for the package."""
    if not isinstance(text, str) or "TODO" in text:
        return f"{place} is not filled in"
    length = len(text.strip())
    if length < SHORTEST[kind]:
        return f"{place} has {length} characters, needed are at least {SHORTEST[kind]}"
    if length > REVIEW_TEXT:
        return f"{place} has {length} characters, allowed are {REVIEW_TEXT}"
    return None


def entries(report: dict, name: str, schema: dict, place: str) -> Iterator[tuple[dict | None, str]]:
    """The entries of a list. An entry of the wrong form comes with its problem."""
    items = report.get(name)
    if not isinstance(items, list):
        yield None, f"{name} is no list"
        return
    for number, item in enumerate(items, start=1):
        problem = structure_problem(item, schema, f"{place} {number}")
        yield (None, problem) if problem else (item, "")


def problems(
    report: dict, reviewer: str, content: str, known: list[dict], data: dict, changed: list[str] | None
) -> Iterator[str]:
    """Everything that is missing or wrong in a report.

    `known` contains the open findings of this role, `data` the JSON files of the package, and `changed`
    the files that a reviewer who only looks at changes has to check. It is `None` for the complete task.
    """
    if report.get("reviewer") != reviewer:
        yield f"the report belongs to {report.get('reviewer')}"
    if report.get("content") != content:
        yield "the report is about another version of the package"
    if report.get("independent") is not True:
        yield "independent is not true, so another agent has to repeat this review"
    try:
        datetime.date.fromisoformat(str(report.get("completed")))
    except ValueError:
        yield "completed is not a date such as 2026-12-24"
    for name in ("approach", "verdict"):
        if problem := text_problem(report.get(name), name, name):
            yield problem

    findings = []
    for entry, problem in entries(report, "findings", FINDING, "finding"):
        if entry is None:
            yield problem
            continue
        findings.append(entry)
        place = f"finding {len(findings)}"
        # An error can lie where the criterion is not rated, for example in a follow-up topic
        if CRITERIA[entry["criterion"]].reviewer != reviewer:
            yield f"{place} names {entry['criterion']}, a criterion of another reviewer"
        if problem := text_problem(entry["finding"], "finding", place):
            yield problem
    unsettled = []
    open_findings = {finding["id"]: finding for finding in known}
    decided = set()
    for entry, problem in entries(report, "earlier", EARLIER, "earlier finding"):
        if entry is None:
            yield problem
        elif entry["id"] not in open_findings:
            yield f"{entry['id']} is no open finding of this reviewer"
        else:
            decided.add(entry["id"])
            if not entry["settled"]:
                unsettled.append(open_findings[entry["id"]])
                place = f"the comment on {entry['id']}"
                if problem := text_problem(entry["comment"], "comment", place):
                    yield problem
    if missing := [name for name in open_findings if name not in decided]:
        yield f"no decision on earlier findings: {', '.join(missing)}"

    objections = findings + unsettled
    yield from rating_problems(report, reviewer, objections)
    yield from work_problems(report, reviewer, findings, data, changed)
    if not isinstance(report.get("approved"), bool):
        yield "approved has to be true or false"
    elif report["approved"] and any(entry["severity"] == "serious" for entry in objections):
        yield "approved is true although a serious finding is open"


def rating_problems(report: dict, reviewer: str, objections: list[dict]) -> Iterator[str]:
    """Each criterion is rated once for each of its artifacts, with evidence."""
    rated: Counter = Counter()
    reasons: Counter = Counter()
    explained = {(entry["artifact"], entry["criterion"]) for entry in objections}
    for entry, problem in entries(report, "ratings", RATING, "rating"):
        if entry is None:
            yield problem
            continue
        pair = (entry["artifact"], entry["criterion"])
        place = f"{entry['criterion']} of {entry['artifact']}"
        rated[pair] += 1
        reasons[entry["reason"].strip()] += 1
        if entry["rating"] == 0:
            yield f"{place} has no rating from 1 to 4"
        if problem := text_problem(entry["reason"], "reason", f"the reason for {place}"):
            yield problem
        if entry["rating"] < CRITERIA[entry["criterion"]].required:
            if pair not in explained:
                yield f"{place} is rated too low for a release, but no finding says why"
            if report.get("approved") is True:
                yield f"approved is true although {place} is rated too low for a release"
    expected = {(entry["artifact"], entry["criterion"]) for entry in rating_form(reviewer)}
    if rated != Counter(expected):
        yield "the ratings do not cover every criterion and artifact exactly once"
    for reason, times in reasons.items():
        if times > TIMES_THE_SAME:
            yield f"{times} ratings have the same reason: {reason[:60]}"


def work_problems(
    report: dict, reviewer: str, findings: list[dict], data: dict, changed: list[str] | None
) -> Iterator[str]:
    """The part of the report that shows the work itself."""
    expected = {"changes"} if changed is not None else set(work_form(reviewer, data))
    work = report.get("work")
    if not isinstance(work, dict) or set(work) != expected:
        yield f"work needs the fields {', '.join(sorted(expected))}"
    elif changed is not None:
        yield from change_problems(work, changed)
    elif reviewer == "learner":
        yield from answer_problems(work, data)
    elif reviewer == "teaching":
        yield from goal_problems(work, data)
    else:
        yield from statement_problems(report, work, findings, data)


def change_problems(work: dict, changed: list[str]) -> Iterator[str]:
    """What was checked in each changed file."""
    checked = set()
    for entry, problem in entries(work, "changes", CHANGE, "work, change"):
        if entry is None:
            yield problem
            continue
        checked.add(entry["file"])
        if problem := text_problem(entry["checked"], "reason", f"work: the check of {entry['file']}"):
            yield problem
    if missing := [name for name in changed if name not in checked]:
        yield f"work: no entry for {', '.join(missing)}"


def goal_problems(work: dict, data: dict) -> Iterator[str]:
    """Where each learning goal is taught, practised and tested."""
    located = set()
    for entry, problem in entries(work, "goals", GOAL, "work, goal"):
        if entry is None:
            yield problem
            continue
        located.add(entry["goal"])
        if any("TODO" in entry[name] or not entry[name].strip() for name in GOAL):
            yield f"work: the places for {entry['goal']} are not filled in"
    goals = [goal["id"] for goal in data["package.json"]["goals"]]
    if missing := [name for name in goals if name not in located]:
        yield f"work: no entry for {', '.join(missing)}"


def answer_problems(work: dict, data: dict) -> Iterator[str]:
    """The learner's own answers and estimated times."""
    minutes = work["minutes"]
    if not (
        isinstance(minutes, dict)
        and set(minutes) == set(PARTS)
        and all(is_number(value) and value > 0 for value in minutes.values())
    ):
        yield "work: minutes need your estimate for each part"
    if not isinstance(work["answers"], list):
        yield "work: answers is no list"
        return
    questions = {question["id"]: question for question in data["quiz.json"]["questions"]}
    expected = [entry["id"] for entry in work_form("learner", data)["answers"]]
    given = {entry.get("id"): entry for entry in work["answers"] if isinstance(entry, dict)}
    for name in expected:
        entry = given.get(name) or {}
        kind = questions[name]["type"] if name in questions else "code"
        if kind in ("choice", "number"):
            entry["answer"] = plain_number(entry.get("answer"))
        answer = entry.get("answer")
        if kind == "choice":
            valid = answer in range(1, len(questions[name]["options"]) + 1) and not isinstance(answer, bool)
            wanted = "the number of an option in quiz.md"
        elif kind == "number":
            valid, wanted = is_number(answer), "a number"
        else:
            valid = isinstance(answer, str) and len(answer.strip()) >= 10
            wanted = "your own words" if kind == "text" else "the code that you wrote"
        if not valid:
            yield f"work: the answer to {name} has to be {wanted}"
        elif kind in ("choice", "number") and not is_right(questions[name], answer):
            comment = text_problem(entry.get("comment"), "comment", f"work: the comment on {name}")
            if comment:
                yield f"your answer to {name} differs from the key. Say why. {comment}"


def plain_number(answer: object) -> object:
    """Reviewers often write a number as text, such as "0.48". Everything else stays as it is."""
    if isinstance(answer, str) and re.fullmatch(r"[-−]?\d+(\.\d+)?", answer.strip()):
        value = float(answer.strip().replace("−", "-"))
        return int(value) if value.is_integer() else value
    return answer


def is_right(question: dict, answer: float) -> bool:
    """Compares the answer of the reviewer with the key."""
    if question["type"] == "choice":
        return shown_options(question)[int(answer) - 1]["correct"]
    return abs(answer - question["answer"]) <= question["tolerance"]


def statement_problems(report: dict, work: dict, findings: list[dict], data: dict) -> Iterator[str]:
    """The result for every statement. A statement that has to change needs a finding."""
    places: Counter = Counter()
    unopened = []
    seen = []
    for entry, problem in entries(work, "statements", STATEMENT, "work, statement"):
        if entry is None:
            yield problem
            continue
        seen.append(entry["id"])
        places[entry["place"].strip()] += 1
        if problem := text_problem(entry["place"], "place", f"work: the place for {entry['id']}"):
            yield problem
        name = re.compile(rf"\b{re.escape(entry['id'])}\b")
        if entry["result"] == "change" and not any(name.search(found["finding"]) for found in findings):
            yield f"{entry['id']} has to change, but no finding names it"
        if entry["result"] == "not_opened":
            unopened.append(entry["id"])
    expected = [claim["id"] for claim in data["claims.json"]["claims"]]
    if missing := [name for name in expected if name not in seen]:
        yield f"work: no result for {', '.join(missing)}"
    if unopened and report.get("approved") is True:
        yield f"approved is true although these statements were not compared: {', '.join(unopened)}"
    for place, times in places.items():
        if times > 2 * TIMES_THE_SAME:
            yield f"{times} statements have the same place: {place[:60]}"
    if problem := text_problem(work["calculations"], "approach", "work: calculations"):
        yield problem


def remarks(report: dict, data: dict) -> list[str]:
    """What the work of a reviewer tells the author beyond ratings and findings."""
    work, lines = report["work"], []
    questions = {question["id"]: question for question in data["quiz.json"]["questions"]}
    for entry in work.get("answers", []):  # a look at the changes only has no answers
        question = questions.get(entry["id"])
        if question and question["type"] != "text" and not is_right(question, entry["answer"]):
            lines.append(f"The learner answered {entry['id']} differently: {entry['comment']}")
    if minutes := work.get("minutes"):
        stated = data["package.json"]["minutes"]
        pairs = ", ".join(f"{part} {minutes[part]:g} ({stated[part]})" for part in PARTS)
        lines.append(f"Minutes estimated by the learner (and stated): {pairs}")
    unopened = [entry["id"] for entry in work.get("statements", []) if entry["result"] == "not_opened"]
    if unopened:
        lines.append(f"Not compared with the source. Provide the texts for {', '.join(unopened)}")
    return lines
