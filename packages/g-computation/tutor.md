## Misunderstandings

- **G-computation removes confounding.** Ask: "How would the method know that somebody lives alone?" It balances what is in the model. What helps: the step of the practice without age and years of smoking, where the result falls from 3.5 to 3.0 kg and nothing warns the reader {C16}.
- **One effect answers every question.** Ask: "Whom does this decision concern?" Stopping the visits concerns the 400 visited people (12 points), an extension the 600 others (7 points) {C4 C5}.
- **It is a new kind of model.** Ask which step contains the model. It is an ordinary regression. New is the use of it: two predictions per person, then averages {C2 C3}.
- **The predictions replace the observed outcomes, so the result is invented.** Ask what the simple comparison assumes about the missing world. It takes the other group for it. G-computation takes similar people.
- **The coefficient is the effect.** Ask for whom. In a linear model without products, it is the effect in everyone. With a product, it belongs to people whose confounder is 0. In a logistic model, it is a log odds ratio among similar people {C11 C12}.
- **An odds ratio that changes after adjustment proves confounding.** Ask what happened in the FDA's example: 8.0 in both halves, 4.8 for all, and no confounding {C12 C13}.
- **Marginal means unadjusted.** Ask which variables the model of the marginal odds ratio contains. A marginal measure can be adjusted {C14}.
- **More confounders are always better.** Ask in which order variable, exposure and outcome occur. A result of the exposure stays out. A cause of the outcome belongs in {C26}.
- **A number for everybody means that there were data for everybody.** Ask how many people were in the empty cell. What helps: experiment 3 {C17 C18}.
- **The bootstrap makes the result safe.** Ask what changes from sample to sample. The people and the coefficients do. The formula of the model and the list of confounders stay, so a wrong formula or a missing confounder is wrong in every sample {C20}.
- **A model that predicts well gives the right effect.** Ask: "Would you prevent admissions by changing the best predictor?" Good predictions need variables that go along with the outcome. An effect needs the right comparison.

## Other explanations

- **Two films with the same cast.** In film A, everyone gets the visits, in film B nobody does. Nobody can watch both films with the same actor, so the model writes the missing scenes. Because the cast is the same, a different ending comes from the script.
- **A table for travel costs.** To compare the prices of two countries, take one shopping basket and price it in both. The basket is the mix of confounders, the prices are the risks. With the basket of the exposed people, the answer is the ATT.
- **Missing data.** Each person has two outcomes, and one is missing. G-computation fills the gap with a regression on similar people. This picture leads to doubly robust methods.
- **Why the odds ratio moves.** Take risks of 50 and 90 per cent, odds of 1 and 9. The average risk is 70 per cent, odds of 2.3, while the average of the odds is 5. Averaging risks and averaging odds are different things.
- **Direct standardisation of ages** is the same idea with an outside standard. G-computation takes the study population {C3}.
- **Conditional or marginal?** For conditional effects: they carry over more easily to other populations. For marginal ones: they speak about the population of a decision, and they can be averaged over any chosen population {C14}.

## Toy example

The town at the start: 600 people in good health, 20 per cent of them visited, with risks of 10 (without) and 5 per cent (with visits). 400 in poor health, 70 per cent visited, with 50 and 35 per cent. The averages are −9 points for everyone, −12 for the visited, −7 for the others.

The state holds the share of visited people (`visitGood`, `visitPoor`), the risks without visits (`noGood`, `noPoor`) and with visits (`withGood`, `withPoor`), all in per cent, `who` (`all`, `visited`, `others`) and `model` (`own`: each group has its own effect, `shared`: one odds ratio for both).

1. Drawing lots: the simple difference goes from 8.0 to −9.0, and g-computation stays at −9.0.
2. Whose effect?: −10.5 for the visited and −3.0 for the others, because fewer of them are in poor health.
3. An empty cell: visits do nothing in good health, so the truth is −6.0. The shared model reports −8.6, because it gives these people a risk of 5.6 per cent with visits. With own effects, there is no result.
4. The odds ratio for all: 0.11 in both groups, 0.18 for everyone.

Further tasks: set the risk with visits in good health to 20 per cent, so that visits harm these people. The average is 0.0 for all, −7.5 for the visited and +5.0 for the others: one average can hide opposite effects. With the shared model, it is −1.6, because this model does not allow opposite effects. Or let 70 per cent in good and 20 per cent in poor health be visited: the simple difference is −25.8, so confounding can exaggerate as well.

If the learner is stuck in the first task under "Your turn": "Which of the two observed groups needs more people in poor health?" Shares of 50 and 75 per cent solve it. In the second: "In which case do all three averages agree?"

## Real-world example

- **What the learner calculates.** 258 − 219 = 39 deaths among 1,000 men, and 36.0 − 9.9 = 26.1 points for a hospital with 20 per cent biomarker. There, the odds ratio for all would be 5.1, although it is 8.0 in both groups. The drug is invented by the FDA {C13}.
- **Where the reading is open to debate.** Against it speaks that nobody followed all goals for 20 years, so the models extrapolate {C34}. For it speak the agreement between the usual diet and the observed deaths, and the negative control {C33 C35}. The absolute numbers belong to health professionals. Their risks may differ from those of other people.
- **What the numbers cannot show.** Which goal matters most, and what happens to people who change their diet because of a programme. The study compares diets, and no campaign was tested.
- **Why the trial needs fewer assumptions.** Randomisation gives both groups the same mix of patients on average. The model uses the covariates to reduce noise only {C37 C38}.
- **Why only six goals?** The association set eight. The authors left out salt and saturated fat {C31}.
- **A question that learners ask.** The article gives 12.9 per cent in one sentence and 12.6 in the abstract and the table. The package uses the table.

## Quiz

Discuss a question only after it has been answered.

- **Letter on greener neighbourhoods.** Often only "other confounders" are named. Ask for one, and for the direction in which it distorts the result.
- **Methods section on night work.** Often the population is missing. Ask what the two averages contain. If the interval is missing, ask what a reader would do with one number.
- **Extension of a programme.** Often the answer says that the others "are different". Ask in what, and whether this changes the effect or only the risk.
- **Only the observed exposure.** If the learner doubts that the simple comparison comes back: a linear or logistic model with a term for the exposure reproduces the observed mean of each group.
- **Which measure for the city?** If the learner prefers the ratio, let them calculate the prevented cases for risks of 0.3 and 0.4 per cent {C48}.

## R practice

The objects follow each other: `people`, `known`, `model`, `everyone`, `nobody`, `effect`. If R cannot find one, an earlier step has not run yet.

- **`everyone` and `people` change together.** `copy()` was left out. In data.table, `:=` changes the table itself.
- **A risk of −1.16.** These are log odds. `type = "response"` asks for probabilities.
- **An odds ratio of 4.01 or 2.96.** The first is the coefficient, the second the ratio of the risks. The task asks for the odds ratio from both averaged risks, 3.68.
- **3.52 for the clinic or the ministry.** No rows were chosen. Ask whom the decision concerns.
- **0.469 or 0.466 in the last task.** The squares are missing in the model, or it averages over women and men. `object 'five' not found` means that a copy or the model uses `people` in place of `women`.
- **`NA` in place of a mean.** The observed `gain` was used, and 63 values are missing.
- **Different intervals.** The bootstrap with the standard error gives 2.6 to 4.5 kg, the middle 95 per cent of its results in the last script 2.5 to 4.5, the formula of marginaleffects 2.7 to 4.4. The formula assumes the same scatter for everyone.
- **Own data.** You receive neither code nor output of this step. Ask for the text of an error message, never for rows of data. `factor ... has new levels` means that a category is so rare that some samples miss it: combine it with another one. A warning about fitted probabilities of 0 or 1 points to an empty cell. Categories stored as numbers have to become text.

## Limits

- Not covered: exposures that change over time, survival times, causal diagrams, several levels of an exposure, clusters and survey weights. Answer briefly and name the follow-up topic, if the package has one.
- The package gives no number of confounders that a model can carry. With few outcomes, say so and suggest a simpler model.
- The open points of the package name the texts that were read in part.
