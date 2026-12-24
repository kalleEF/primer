# R practice

The practice is the second session. The learner applies the concept to real data in R, checks the result, completes tasks, and ends with a script for their own data. It answers the question "Could I do this on Monday?"

## Data

1. **Open to everyone.** Use data that anyone may use and pass on, such as works of the US government, CC0, CC BY or the Open Government Licence. Read the terms on the page of the publisher and write them into `licence`. Data about persons have to be an official public-use file.
2. **Close to the learner's work.** Real people, regions or countries, and a question that the learner could meet at work. Good places: NHANES and NHIS of the CDC, Eurostat, OECD, WHO Global Health Observatory, World Bank, GENESIS of Destatis, data packages on CRAN.
3. **Known limits.** Find out how the data were collected: sampling design, weights, self-reports, missing values. Some data packages contain a version made for teaching, for example with drawn or duplicated rows. Say in the text what follows from this, and choose a version that supports the lesson honestly.
4. **A small file.** Keep the rows and columns that the practice needs, at most 1 MB. Give columns plain names and codes in words. Keep missing values, because handling them belongs to the lesson. `preparation` describes the way from the original to the file so that a colleague could repeat it. Compare counts with the published codebook.

The data set is a source of the type `data` in `sources.json`.

## Steps

| Step | Purpose |
| :-- | :-- |
| Load and look | What a row means, how many there are, what is missing |
| Prepare | Decisions such as exclusions and codes, each with its reason |
| Calculate | The formula of the explainer, one term per step, with the same names |
| Check | The same number from an established package or a second formula |
| Look at it | A plot that answers the question, with `fig.alt` that states its message |
| Tasks | Two to five, from completing a step to a judgement or a variation |
| Own data | The complete analysis as one script. As delivered it uses the data of the practice, so it runs at once. |

Between the steps, 350 to 1,300 words say what comes next, why, and what the number means. Ask for a prediction before a result that surprises.

The app opens the text after a worked step, up to the next heading, only when the step has run. The learner reads the output first and then compares. Put the meaning of the result there, and everything that the step needs above it. A text that prepares a surprise, such as a question about the next step, also belongs after the step before it.

## Code that teaches

- Flat scripts from top to bottom with data.table. No functions of your own, no nested expressions that hide a step.
- Each step starts with a comment that gives the reason in terms of the concept. The code already says what happens.
- Names follow the concept: `rank`, `weight`, `share_smokers`. A number in the code gets a name or a comment.
- Print what the learner has to see, in a size that fits on the screen. Round for display only.
- Where an error would stay unnoticed, let the code check itself, for example that weights add up to one.
- Every package in `library()` has a reason. Plain R graphics are enough for most plots.

## Tasks

A task has one to three blanks (`____`), and each asks for an idea. The code around them fixes the names that the checks need. The order goes from support to independence: complete a step, transfer it to another group or variable, then judge a result or choose a version.

- **Checks** compare numbers. Take the expected value from the solution with full precision. The tolerance covers rounding and excludes every typical error.
- **Slips** are the results of typical errors. Make the error yourself, note the number, and write feedback that explains it.
- **Hints** lead from the idea to the function to the first part of the code. None contains the solution.
- **Explanation** says what the result means and what it does not show.

## Second route

`second_route.R` calculates every expected value in another way: with a specialised package, from a formula in another source, or with base R from the raw data. It shares no code with the solutions.

## Check

`check_practice.py FOLDER --out WORKFOLDER` runs all steps in an empty session, each task with its solution, the second route, and the conversion that RStudio uses. Then read `printed.txt` and look at every plot:

- Does each number in the texts appear in the output?
- Would the learner see what matters in the first ten lines of an output?
- Do the plots work without colour, and are the axes named with units?
- Does the step for own data say which columns are needed and how to code them?
