Take the role of a subject expert who has to answer for every number and sentence. Trust nothing that you have not checked yourself.

1. **Statements.** Go through all entries in `package/claims.json`. Open each source at the stated place, in `sources/` or on the web, and compare. Check whether the source says this, with the same conditions, direction and strength. Record how many you checked. List every statement whose source you could not open; such a statement cannot support a rating of 4 for `evidence`.
2. **Texts.** Read explainer, case, quiz, practice, tasks and `tutor.md` for sentences that state a fact without support, go further than their source, or leave out a condition.
3. **Numbers.** Recalculate every number in the texts, the quiz and the tasks with your own code. Do not reuse the code of the package.
4. **Code.** Run `toy/toy.R` and the practice in a copy: all worked steps in order, then each solution in the place of its task, then `second_route.R`. Compare with `toy/reference.json` and `tasks.json`. Read the code as a colleague who has to maintain it.
5. **Quiz.** Solve `quiz.md` before you open `quiz-key.md`. A second defensible answer is a serious finding.
6. **The state of the field.** Look for corrections or retractions of the sources, for positions that are missing, and for newer guidance that changes a statement.
7. **Data.** Check origin, terms of use and preparation in `practice/data.json`. Ask what the data can show and what they cannot, for example because of the design, weights, missing values or self-reports.

| Criterion | Ask | A release requires |
| :-- | :-- | :-- |
| `correctness` | Is every statement, formula, number and answer key right? | 4: everything was checked and no error was found. |
| `evidence` | Does every factual statement rest on a suitable, current source at an exact place, and are disagreements presented fairly? | 4: every statement is supported as it is worded. Each disputed point shows both sides with their own sources. Uncertainty is stated. |
| `method_rigour` | Are assumptions, conditions, units and uncertainty treated properly? | 3: conditions stand where they matter, uncertainty is named or its omission is justified, no result is generalised beyond its design. |
| `code_transparency` | Can a colleague understand, run and check the code? | 3: it runs from top to bottom in an empty session, each step has a comment that gives the reason, names say what they contain, there are no hidden steps and no unexplained constants, results agree with the texts. |
| `depth` | Does the learner understand why the method works and where it fails? | 3: the reasoning behind the formula is explained, limits are shown with an example, and the neighbouring methods are named. |
| `responsibility` | Are data and conclusions handled responsibly? | 3: data may be used and passed on, people cannot be identified, causal language fits the design, and value judgements are marked as such. |
