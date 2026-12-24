# Verification

These are your own checks, before the independent review. They look for errors. Approach them as a sceptical reviewer who gets credit for each one found, because every error that reaches the reviewers costs another round.

## 1. Identity

`check_refs.py sources.json --write` until everything is confirmed. Read each notice about a correction and find out whether it touches a statement. Enter it in `notice`. A retracted source leaves the package.

## 2. Support

For every statement in `claims.json`, open the source at the locator and compare. Keep a list in the work folder: identifier, what the source says there, verdict, action.

| Verdict | Action |
| :-- | :-- |
| Supported as worded | None |
| Supported with a condition | Add the condition to the text or the note |
| Supported elsewhere | Correct the locator |
| Weaker, narrower or different | Reword the statement and every passage that uses it |
| Not found | Remove it, or find a source that says it |

Frequent errors: a condition was dropped, an association became a cause, a finding for one group became general, a direction was reversed, a number came from a neighbouring row or has another unit, a view of the authors was presented as a fact, the locator points to a different version.

Then read the texts once from the other side: is there an unmarked sentence that states a fact? Give it a statement or rephrase it.

**Second pass.** Open the sources again, go through the statements in a different order, and judge from the source text instead of your memory. The independent reviewer for method repeats this check later without your notes. Record `second_pass`, or `separate_agent` if another agent has done it.

## 3. Numbers

- `check_toy.py` has to pass for the page and the R script. Name the third route that produced the reference values.
- Compare each published number with the original table, digit by digit, including sign and unit.
- Recalculate derived numbers with a short script and test how much rounding of the published values could change the conclusion.
- `check_practice.py` has to pass. Compare each number in the texts of the practice with its output, and the counts of the data with the published codebook.

## 4. Quiz

Blind test as described in `quiz.md`. Record how many questions were changed.

## 5. Structure

`validate_package.py --draft` reports no problems. Look at the pictures of the toy example and at the plots of the practice. If the app is available, open the package there once, read it as the learner would, and follow a few evidence notes.

## The record

`verification.json` documents the work in the repository. The app shows the learner only the open points.

- `details` contains facts: "29 of 29 statements were compared with the source. Four were reworded, one was removed."
- `passed_with_notes` applies when something limits the check, for example statements that rest on an abstract.
- `open_points` names what remains uncertain, why, and what would settle it. Typical entries: closed papers read only as abstracts, a derived value limited by rounding, a debate without agreement, a check that could not run.

A step that failed blocks the seal. Solve it or remove the content it concerns.
