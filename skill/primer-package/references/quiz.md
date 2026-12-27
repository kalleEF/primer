# Quiz

The quiz shows the learner what they can do, and its feedback teaches. Ten core questions and five for refreshers are a good size. The format requires 8 to 12 and 4 to 6.

## Plan

Draw a table of goals and types first. Every goal appears in at least two core questions and one refresh question. The core set has at least three `choice`, two `number` and two `text` questions. Begin with an easier question and end with one that connects several ideas.

Ask yourself what a person does who has reached the goal, and let the learner do that: calculate from a new small table, choose a method for a described study and defend the choice, judge a sentence from a report. The verb of the goal decides. A question that only asks for a number tests no judgement. If a goal names several rules or versions, each of them is calculated or judged in a question. If the goal says "choose", the explainer has a rule for the choice, the toy example or the practice lets the learner choose, and the core set tests it.

**The quiz stands on its own.** The learner may start with it, or come back to it after a year. Every question, option and hint can be understood without the other parts: it defines its symbols, writes out every abbreviation, brings its numbers with their units, and never says "the explainer" or "as in the practice". Only `review` points to a section. `check_style.py` lists the places that break this rule.

Use new numbers and settings. A question that repeats a sentence of the explainer tests recognition, and the same calculation three times tests one skill once: vary the number of groups, their sizes and the direction. Compare both again after each change of the explainer: a case that has moved into the text since then asks for memory only. A prompt may show an image from `figures/`, for example a curve that the learner has to read.

## Types

**Choice.** Three to five options, exactly one correct. Phrase the question positively. Each wrong option comes from a misunderstanding that exists, and its feedback names it and explains the reason. Keep options similar in length and form, so that wording gives nothing away: the right one is not the longest, and it is not the only one with a reason. An option that is true but does not answer the question invites an argument, so replace it. Avoid "all of the above", "none of the above", double negation and trick details.

**Number.** The prompt contains every input. The calculation takes less than three minutes with paper and calculator. The tolerance covers reasonable rounding on the way, which is usually one to two units of the last requested decimal. Go through the calculation and ask at each step what else someone could do: the end of a range where its middle counts, the rank where the weight counts, a mean over groups of unequal size. Calculate each of these results and list them as `slips` with helpful feedback. Give each slip in the decimals that the question asks for, and make sure that it still differs from the answer then.

**Text.** Ask for a reason, a comparison or a judgement in two to four sentences. The rubric has two to four criteria. Each names one idea that can be judged without the others, in the form "States that ..." or "Explains why ...". The prompt asks for everything that earns points, and it does not hint that something is missing. Give 2 points to the central idea. If several answers are defensible, the rubric accepts each of them. The criterion says what is enough: whether the reason has to be named or only the choice, and what earns half of the points. The model answer earns full points and is no longer than you expect from the learner. If a question asks for another explanation of a relation, only something that lies before the exposure counts. A consequence of the exposure says how it acts, and the rubric has to tell the two apart.

## Test of the marking

In the app, Claude marks the answers in own words with the rules in `marking-rules.md` and your rubric. Whether a rubric is clear shows only in use. Test it before the review:

1. Write at least five answers for each question, as learners write them: a complete one in other words than the model answer, one with a typical gap, one with the misunderstanding that the question is about, and two that lie close to 75 per cent of the points. Note for each criterion which verdict you expect.
2. `python marking_test.py prepare PACKAGES SAMPLES FOLDER` writes one file for each answer without your notes. Prepare a second folder with another `--seed`.
3. Start one agent for each folder with this message only: "Read instructions.md in <folder> and carry it out for every numbered file. Work in this folder only."
4. `python marking_test.py compare PACKAGES SAMPLES FOLDER FOLDER` shows every difference. If both agents disagree with you, the rubric or your expectation is wrong. If they disagree with each other, the criterion is ambiguous. Reword it, and test the changed questions again.

A learner who fails a good answer loses trust, and one who passes a wrong answer keeps an error. Near the limit, single differences remain. In the test for version 1.3 of the app, 3 of 28 markings of such answers fell on the other side, and none of 84 for clear answers.

## Hints, explanations, places

- One to three hints. The first is a question that points to the idea, the second names it, the third shows the first step or a parallel case with other numbers. The answer never appears, and the first hint leaves the central idea to the learner.
- The explanation says why the answer is correct, for calculations line by line. It is shown to those who were right as well, so it should add something for them. Advice for practice needs a statement, like any other fact.
- Feedback is teaching text: it has to be right without the context, with every condition. A wrong option deserves the same care as the right one.
- `review` names the section that contains the answer. Open it and look. `claims` lists the statements on which the answer key rests. None of them may contain the answer to a calculation.

## Refresh set

Refresh questions come months later. They need no memory of the package's examples, cover each goal, and prefer application over detail.

## Blind test

Print the sheet with `quiz_sheet.py`, answer all questions from the texts alone, and note doubts. Then compare with `--key`. Do this once more as somebody who starts with the quiz and has read nothing else: every question has to be understandable, even if the answer is unknown. A difference, or a second defensible answer, means that the question changes. Also check that no question gives away the answer to another one, and that no two questions contradict each other.
