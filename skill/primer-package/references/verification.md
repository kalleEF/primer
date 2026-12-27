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

Frequent errors: a condition was dropped, an association became a cause, a finding for one group became general, a direction was reversed, a number came from a neighbouring row or has another unit, a view of the authors was presented as a fact, a rule of thumb lost the reservation of its source, the locator points to a different version.

Judge from the source text instead of your memory. The reviewer for method repeats this check later without your notes.

`check_style.py FOLDER --texts WORKFOLDER/texts` lists passages that follow the wording of a source. Rewrite them, because the package is public and has to stand in own words.

Then read the texts once from the other side: is there an unmarked sentence that states a fact? Give it a statement or rephrase it. A fact in the toy example, in a quiz feedback or in the briefing also stands in the explainer or the case, where it carries its mark.

## 3. Numbers

- `check_toy.py` has to pass for the page and the R script. Name the third route that produced the reference values.
- Compare each published number with the original table, digit by digit, including sign and unit.
- Recalculate derived numbers with a short script and test how much rounding of the published values could change the conclusion. Ask the same of sampling error.
- Follow each worked step with the printed digits and a pocket calculator. If the result differs in the last digit, print one digit more.
- A rule in words is a calculation as well: "a small group hardly matters", "the programme would leave most of the gap". Test each one with the toy example or the data of the practice, and look for a case in which it fails. Such sentences stand in the reading of plots, in the feedback of the quiz and in the briefing.
- An interval belongs to the quantity that the sentence names. The interval of a net benefit is another one than that of the gain between two models.
- `check_practice.py` has to pass, also for the R lines of the cheat sheet. It runs each solution twice in one session, because learners do so. Compare each number in the texts of the practice with its output, and the counts of the data with the published codebook.

## 4. Quiz

Blind test and test of the marking as described in `quiz.md`. Record how many questions were changed, how many sample answers were marked, and how many verdicts differed from yours.

## 5. Structure and minutes

`validate_package.py --draft` reports no problems. Look at the pictures of the toy example and at the plots of the practice. If the app is available, open the package there once, read it as the learner would, and follow a few evidence notes.

State honest minutes. `validate_package.py` prints an estimate next to them: 150 words a minute for texts with new ideas, one and a half minutes for each check question, table and figure, three for each experiment and challenge, one and a half for a choice question, two for a number, three for a question in own words, three for each worked step in R, five for a task with a template and ten for one without. Take over the estimate, and round the practice to five minutes. A smaller number would only please, because the learner plans an evening with it. The learner reviewer estimates independently, and the numbers have to agree within a third.

If the estimate is far above the target of 60 and 30 minutes, look for parts that serve no goal, for a fourth goal that could become a package of its own, and for boxes that can be closed.

## The record

`verification.json` is your list for the repository, with one short entry for each step. Write an entry only after the check has been made, and say what it did not cover. `details` contains facts: "58 of 58 statements were compared with the source. Four were reworded, one was removed." `passed_with_notes` applies when something limits the check, for example a statement that rests on an abstract.

`open_points` in `package.json` is written for the learner: what remains uncertain, why, and what would settle it. Typical entries: a derived value limited by rounding, a debate without agreement, a check that could not run. The reviewers judge them with the package.
