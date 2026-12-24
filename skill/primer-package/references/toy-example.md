# Toy example

The toy example lets the learner form a prediction, test it, and see why it was right or wrong. It has one small model, few controls and three to four experiments.

## Design

1. **List the insights** that surprise people who meet the concept. Keep three or four, each tied to a learning goal.
2. **Find the smallest model** that shows all of them. Invented numbers, small enough to follow by hand, with results that come out even.
3. **Define each experiment** as a state before and a state after. One thing changes between them. A second distribution in grey (`other`) allows a comparison.
4. **Write `compute`**, then the reference values, then the R script, then the figure, and the texts last.

Take the reference values from a third route: exact fractions, a published example, or an established package. Two versions written from the same idea can share the same error.

## Page

`new_package.py` creates a working page. Replace the parts marked "Content" and the model. Keep the parts marked "Shell": they bring the look of the app, the order predict, try, explain, both themes, keyboard use, and the messages to the app.

| Part | Content |
| :-- | :-- |
| `toyModel` | `defaults` and `compute(state)`. States are flat objects of numbers and short texts. |
| `INTRODUCTION` | How to read the figure, in two short paragraphs |
| `EXPERIMENTS` | Title, situation, question, options, `correct`, button, `before`, `after`, explanation |
| `ROWS` | Rows of the table of values |
| `buildControls`, `drawFigure` | Controls and figure. Controls stay locked until the prediction has been tested. |

Figures use the colour variables: `--mark` for the current state, `--other` for the comparison, `--ink-soft` for axes and labels. Label values at the marks. Give every control a visible name. Everything that can be dragged also needs a field or a button for the keyboard. The page has to work at 480 pixels width.

**Good questions.** The answer follows from the explainer, and one wrong option is tempting for a reason you can name. The situation describes what will change without revealing the result.

**Good explanations.** 40 to 80 words: what happened, why, what it means in practice. Numbers appear exactly as in the table.

## R script

`toy.R` runs from top to bottom with data.table. The learner reads it to improve their R, so each step has a comment that says what happens and why, in terms of the concept. Name columns after the concept. Prefer several simple steps to one clever expression, and avoid self-written functions. End with a `data.table` named `results` with the columns `case`, `quantity`, `value`. Where it helps, add a last step that shows the same calculation on individual data, as the learner would meet it in a survey.

## Check

`check_toy.py FOLDER --shots WORKFOLDER` compares both versions with the reference values and takes pictures of every experiment in both themes. Look at each picture and ask:

- Is the change between before and after visible at a glance?
- Do labels overlap or leave the figure?
- Does the explanation match the figure and the table?
- Would the learner know what to do first?
