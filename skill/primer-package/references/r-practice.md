# R practice

The practice is the second session. The learner applies the concept to real data in R, checks the result, completes tasks, and ends with a script for their own data. It answers the question "Could I do this on Monday?"

## Data

1. **Open to everyone.** Use data that anyone may use and pass on, such as works of the US government, CC0, CC BY or the Open Government Licence. Read the terms on the page of the publisher and write all conditions into `licence`. If they bind the user, the text names them where the file is loaded. Data about persons have to be an official public-use file.
2. **Germany and Europe first.** The learner works with German and European data. Look there before anywhere else: Eurostat, GENESIS of Destatis, open data of the Robert Koch Institute, OECD, WHO European Region, official public-use files, data packages on CRAN with German or European studies. Data with single persons are rarely open in Europe. If the main analysis therefore needs a survey from elsewhere, such as NHANES, the practice says so in a sentence, and a task turns to European data, for example with published numbers for countries or groups. `scripts/areas.py packages` lists the data of all practices: do not add a further one from a country that already dominates.
   Real people, regions or countries, and a question that the learner could meet at work, matter more than a famous data set.
3. **Known limits.** Find out how the data were collected: target population, sampling design, weights, self-reports, missing values. Some data packages contain a version made for teaching, for example with drawn or duplicated rows. The text says who is not covered and what follows from each limit.
4. **Small files, one per source.** If the outcome comes from another source than the rest, it gets a file and a licence of its own, and the learner links both, as at work. Keep the rows and columns that the practice needs, at most 1 MB, in UTF-8. Give columns plain names and codes in words. Keep missing values, because handling them belongs to the lesson. `preparation` describes every change from the original to the file, new names of values included, so that a colleague can repeat it. Compare counts with the published codebook.

The data set is a source of the type `data` in `sources.json`.

## Steps

| Step | Purpose |
| :-- | :-- |
| The method in short | A section `## The method in short {#short}` with a skip note, because the learner may start with the practice: in 60 to 120 words, which question the method answers, its steps, how to read the result, and every abbreviation written out. Its statements carry their marks as in the explainer |
| Reading data.table | A short section with a skip note that explains `table[rows, columns, by]` and the signs of this practice |
| Load and look | What a row means, how many there are, what is missing |
| Prepare | Decisions such as exclusions and codes, each with its reason |
| Calculate | The formula of the explainer, one term per step, with the same names |
| Check | The same number from an established package or a second formula |
| Look at it | A plot that answers the question, with `fig.alt` that states its message |
| How certain? | The interval of the main result, calculated by the learner, and the interval of a difference if the method is used for comparisons |
| Tasks | Two to five, from completing a step to a problem without a template |
| Own data | The complete analysis as one script. As delivered it uses the data of the practice, so it runs at once. It loads its packages itself, because the learner takes it along. |

A step or a task uses objects from earlier steps only, never from another task, because the learner may skip one. Every chunk can run a second time without another result, because learners repeat it. One trap: `:=` changes a table that a survey design still holds, and the next `svyglm()` stops with "bad names attribute". Give the design a table of its own with `data = copy(people)` if the table changes later. The explanation may compare with the result of an earlier task, with its number.

**The script for own data** has numbered parts with headings in comments, such as `# ---- 1. Your data: change this part ----` and `# ---- 3. The analysis: runs as it is ----`, so that the learner knows at once which lines need a change. It meets tables that nobody has seen. The text before it names its limits, such as one row per person or complete follow-up. `stopifnot()` explains frequent errors in plain words. If it compares groups, the learner names the pair, and the script gives intervals for both groups and their difference, as sampled and for the adjusted version that the texts recommend.

- **Part 1 holds every decision**: file, columns, groups, limits, and how treated people count. A line that waits behind a `#` in a later part is overlooked, and the learner reports something that the script has not done.
- **Every setting in a comment is a promise.** Run each one: `NA` for a missing limit, `NULL` for no weights, a further variable in the model, one year or three in place of two. In the review of the first seven packages, most serious findings were settings that stopped the script with a message from inside a package, or gave a wrong number without any message.
- **Too few units.** With fewer than about ten sampled areas or districts in one of the groups, an interval is too narrow. The script then leaves the comparison out and says why. A fitted line is used only between the lowest and the highest value in the table, and its interval has the same problem if one large unit stands at an end. Before the text names a limit, simulate in `second_route.R` how often the interval contains the truth.
- **One missing number stops all intervals.** `withReplicates()` ends with "All replicates contained NAs" if a result is `NA` in every round. Leave out what cannot be calculated before the call, and name the cause in the briefing for the tutor.

Run it with ten or more tables of your own: a single region or subgroup, in which one of the compared groups is empty, a survey without weights or without sampled areas, missing values and empty texts (`fread()` keeps a quoted "" as a text), words and TRUE/FALSE, a category with one person, a unit or a time with one row, names that the script uses itself, a variable that never changes, very few and very many rows.

Between the steps, 350 to 2,000 words say what comes next, why, and what the number means: its sign, its size and its uncertainty. Ask for a prediction before a result that surprises.

The app opens the text after a worked step, up to the next heading, only when the step has run. The learner reads the output first and then compares. Put the meaning of the result there, and everything that the step needs above it. A text that prepares a surprise, such as a question about the next step, also belongs after the step before it.

**Uncertainty belongs to the learner.** The learner calculates the interval of every main result in the practice. A standard error or an interval that the script contains as a finished number teaches nothing and leaves the learner without the step that the own paper needs. If a survey has a design, use the survey package: `svydesign()`, then `as.svrepdesign()` and `withReplicates()` for an index that no function covers. Without a design, use the bootstrap. Explain the words of the design in a sentence each when they first appear: stratum, sampled area, degrees of freedom. The sentence for a report names only results that have an interval, single parts of a score included. If two groups, countries or years are compared, calculate the interval of the difference, because two intervals side by side do not answer whether they differ. The same holds for a ratio of two groups and for the difference between two gaps, as soon as a sentence rests on it. If the interval cannot be calculated from the data, for example from published percentages, the text says why, and what would be needed.

If all units of a country are in the data, such as all districts, say what the interval then means: how much the result depends on single units. Say as well what the data count, for example reported cases, and which conclusion about people would go too far.

**A doubt stands beside its result.** If a few units carry a result, or an interval is probably too narrow, the text says so where the learner reads this result, and gives the better interval. The model text for a paper then reports both. The open points of the package are no substitute, because nobody reads them at this moment.

**No number from nowhere.** Every number in the text, in an explanation or in a model answer comes from a step, a task or the script for own data that the learner can run. `second_route.R` confirms numbers and is no place to find them. If an explanation needs an interval, the task calculates it.

**Honest results.** A difference that chance could explain is no difference that was shown, and it is no proof of equality either. If the explainer teaches several versions or views, the practice reports all of them before it draws a conclusion.

## Code that teaches

- Flat scripts from top to bottom with data.table, and no nested expressions that hide a step. A function of your own is right for one purpose only: a calculation that a bootstrap or replicate weights repeat. Before the first one, the text explains in two or three sentences what a function is, with an example of one line, and what is put in for each argument. Give it the name of the column as an argument, so that every further interval needs one line. If a task asks for the same calculation first by hand and then in the function, the function has the same blanks; a finished function would give the answers away.
- Each step starts with a comment that gives the reason in terms of the concept. The code already says what happens.
- Explain the grammar where it first appears, for example `table[rows, columns, by]`, `:=` and `.()` in two lines. A function gets a comment at its first use, also in the script for own data.
- Names follow the concept: `rank`, `weight`, `share_smokers`. A number in the code gets a name or a comment.
- Print what the learner has to see, in a size that fits on the screen. Round for display only.
- Where an error would stay unnoticed, let the code check itself, for example that weights add up to one.
- Every package in `library()` has a reason. Plain R graphics are enough for most plots. Lines differ in more than colour, and a reference line has a style that no group can get.
- The app supports R from version 4.1. Avoid functions that are newer. Code with random numbers starts with `set.seed()`.
- The practice also runs in the browser, in the R of the web app (webR). Every package has to exist there. This holds for data.table, fixest, nlme, rineq, survey and survival; for another one, look at https://repo.r-wasm.org. That R was three to four times slower than the one of a computer in the first practices, so a step that takes more than five seconds in your R tries the patience of a learner there. Use fewer samples, or say how long the step takes.

**Rules for safe code.** The code runs on the learner's computer, so it stays with the data of the practice. It reads the files from `data.json`, named directly in quotation marks, and writes nothing. It uses no network, no other programs, no settings of the computer, and no functions such as `eval` or `get` that hide what happens. `scripts/refused.txt` lists all names that the validators and the app refuse. To use a column whose name the learner enters, rename it: `setnames(own, my_column, "value")`.

## Tasks

The order goes from support to independence: complete a step, transfer it to another group or variable, judge a result or choose a version, and solve a problem without a template.

- **With a template**, a task has one to three blanks (`____`), and each asks for an idea. If a blank also takes the grouping or another part of the grammar, a comment says so. The code around the blanks fixes the names that the checks need.
- **Without a template**, the task states the question, the names of the results and at most a plan in words, and a line with nothing but `____` stands for the code. At least one task has this form, because filling blanks trains recognition, and the learner's own work starts with an empty page. It repeats the core of the method with new data. A new trick of the grammar is given, since it would be a guessing game. Its text says that ten minutes are normal.

- **Checks** compare numbers. Take the expected value from the solution with full precision: enter 0, run `check_practice.py`, and copy the value from its message. The tolerance covers rounding and excludes every typical error.
- **Slips** are the results of typical errors. Make the error yourself, note the number, and write feedback that explains it. The right number in another unit, such as cases per 100 in place of a share, gets feedback that says so.
- **Random numbers.** If a checked result depends on them, the task names the seed and the number of samples, and the last hint and the feedback of every slip nearby begin with both. Otherwise a right solution with another start is sent to look for an error that is not there.
- **Hints** lead from the idea to the function to the first part of the code. None contains the solution.
- **Explanation** says what the result means and what it does not show. A sentence that could stand in a report is worth more than a rule, so write it as carefully as the learner would have to.

Results of tasks belong into the explanation, which opens after the solution. A statement in `claims.json` must not contain them, because learner and tutor can read it at any time.

## Second route

`second_route.R` calculates every expected value in another way: with a specialised package, from a formula in another source, or with base R from the raw data. It shares no code with the solutions. It is also the place for intervals and other numbers that the texts quote.

## Check

`check_practice.py FOLDER --out WORKFOLDER/results` runs all steps in an empty session, the script for own data alone, each task with its solution (twice, as learners do), the second route, the R lines of the cheat sheet, and the conversion that RStudio uses. Run it a second time with older versions of the packages, for example those of a Linux distribution (`apt install r-cran-survey r-cran-data.table`), because the app installs only what is missing on the learner's computer. This has shown a task that marked the right solution as wrong: before version 4.5 of survey, `confint()` returned nothing for `withReplicates()` if the single result of the function had no name. So give each result a name, as in `c(gap = low - high)`. Then read `printed.txt` and look at every plot:

- Does each number in the texts appear in the output?
- Would the learner see what matters in the first ten lines of an output?
- Do the plots work without colour, and are the axes named with units?
- Does the step for own data say which columns are needed and how to code them?
