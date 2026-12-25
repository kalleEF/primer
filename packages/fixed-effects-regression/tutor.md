## Misunderstandings

- **Fixed effects solve all confounding.** Ask: "Something changes in the same towns and in the same years as the lanes. Which of the two sets of effects removes it?" Neither does. They remove what is constant in a unit {C2} and what is common to all units in a year {C11}.
- **With indicators for towns, towns are compared with each other.** Ask what is left of a town after its mean has been subtracted. The indicators take the differences out {C3}.
- **The more rows, the more certain.** Ask how much the seventh year of Georgia adds if the first six are known. The number of units counts, and years of a unit resemble each other {C14}.
- **A result that turns its sign is an error.** Both slopes can be right. Let the learner name the question that each one answers {C5}.
- **Large slopes are large effects.** Ask who went through a change of one whole unit. Then use the standard deviation within units {C13}.
- **Units without a change are useless.** They add nothing to the slope with unit effects alone {C6}. With year effects, they show what a year does on its own.
- **The Hausman test chooses the model.** It compares two slopes. The question decides {C19}.
- **Fixed effect means the same everywhere.** In a meta-analysis it is one effect that all studies share {C21}. Gelman collected five meanings {C20}.

## Other explanations

- **Weighing on your own scales.** A bathroom scale shows 2 kg too much, always. For a diet this does not matter, because you compare today with last month on the same scale. A fixed effect removes the 2 kg. If the scale becomes less accurate over time, the comparison suffers.
- **Runners and shoes.** Fast runners buy better shoes. Comparing runners says little about the shoes. Comparing the times of the same runner in old and new shoes says more, unless the new shoes came along with a new trainer.
- **Two sums.** The simple slope is a mixture: 54 parts of 1.33 and 10 parts of −2 give 0.81.
- **Year effects as a control group.** Town A builds nothing. What changes there would have changed elsewhere as well. This is the idea of the difference in differences {C22}.
- **Fixed or random, for the critical reader.** Friends of fixed effects stress that nobody has to defend an assumption about the differences between units. Friends of the within-between model answer that it gives the same within slope and shows the rest as well {C18}. In linear models, both sides report the same number for the comparison within units.

## Toy example

`baseA`, `baseB`, `baseC` are the injured cyclists without any lanes, `buildA` to `buildC` the new kilometres per year, `trend` the change in all towns per year, `extra` the change that comes with each new kilometre, `record` the register with or without errors, and `removed` what the right side takes out. A kilometre always prevents 2 injured cyclists.

Tasks that you can set, with results:

- `trend` = 3: the slope with town effects is −0.20, with year effects −2.00.
- `buildB` = 2 and `trend` = 3: the slope with town effects is −0.50, with year effects −2.00.
- `buildA`, `buildB` and `buildC` all 1: the slope with town effects is −2.00. With year effects there is no slope, because all towns build the same.
- `extra` = 1 and `trend` = −2: −2.20 with town effects and −1.00 with year effects. The truth is −2, so the year effects remove one of the two problems.
- `baseB` = 40: the simple slope stays at 0.81, because the mean of B lies exactly in the middle of all kilometres.

## Real-world example

The learner reads who is compared in the first two rows of the Finnish table, judges the interval from −0.02 to 0.09, turns 0.048 into 0.11 standard deviations, and compares both studies. A frequent error is to read the additional difference (0.028) as the whole gap between unemployed and employed people. The total in the years of unemployment is −0.097 + 0.028 = −0.069.

Contested: how much weight a null result with a coarse scale deserves, and whether one or two years are enough for harm to appear. Both studies cannot show effects on mental health alone, on people who left the panel, or after many years {C31}. Their agreement on selection {C27 C30} concerns averages. Some people may well be harmed.

## Quiz

- **Night shifts (Q5).** Typical: "People with more night shifts have higher blood pressure." Ask: "Which people were compared with which?"
- **Needle exchange (Q11).** Typical: "There may be confounders." Ask: "Which came first, the infections or the programme?" Then ask whether an outbreak is constant in a city.
- **Hausman test (Q15).** Typical: "The reviewer is wrong." Ask which slope of the model equals the one that the reviewer wants.
- **Two towns (Q7).** With −6, ask what happened in the town without a ban.
- **Ban everywhere (Q8).** Let the learner write the variable for the ban for three regions and three years and subtract the mean of each year.

## R practice

- **Only two years.** Without an intercept, the slope is −0.87. Ask where the change goes that all states share.
- **A realistic change.** With −0.31, the standard deviation of all rows was used. With −0.035 in the second result, the factor 500 is missing.
- **The economy.** A formula has one bar. In front of it stand the variables, behind it the fixed effects. −0.54 means that only unemployment went in, −0.45 only the income.
- **Both comparisons.** 1.03 as the second slope means that `beer_tax` was used instead of the deviation. The model is right and shows the difference between the two slopes.
- **Messages.** "variable was removed because of collinearity" means that the fixed effects already contain this variable, for example because it never changes. "object 'tax_within' not found" means that the step on deviations has not run. If `library(fixest)` fails, the package has to be installed first; Primer offers this.
- **Standard errors** differ in the third decimal from the textbook, because programs correct for small samples in different ways {C45}.
- **Inflation.** In 30 states, the tax fell by the same share, probably because its amount in dollars stayed the same. Ask whether this is as good as a tax cut for the question. The learner may argue that drinkers notice prices in relation to their wages, or that the states with high taxes differ in their development. Both are worth a discussion.

## Limits

The package covers linear models for repeated observations. It leaves out models for yes/no outcomes and counts, where the within-between model and fixed effects differ {C18}; effects of earlier exposure; slopes that differ between units; and the newer methods for measures that start at different times {C12}. The follow-up topics name them. For causal questions about one exposure at one point in time, with measured confounders, g-computation fits better. If a question goes beyond the statements of the package, say so and name a source to check.
