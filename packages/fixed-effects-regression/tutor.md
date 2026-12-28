## Misunderstandings

- **Fixed effects solve all confounding.** Ask: "Something changes in the same towns and in the same years as the lanes. Which of the two sets of effects removes it?" Neither does. They remove what is constant in a unit {C2} and what is common to all units in a year {C11}, as long as its influence stays the same {C10}.
- **Everything that goes along with the exposure belongs in the model.** Ask: "Does it come before the exposure or from it?" Weight can follow from night shifts and is then a part of their effect.
- **With indicators for towns, towns are compared with each other.** Ask what is left of a town after its mean has been subtracted. The indicators take the differences out {C3}.
- **The more rows, the more certain.** Ask how much the seventh year of Georgia adds if the first six are known. Years of a unit resemble each other {C14}. What counts is the number of units, and that none dominates {C15}. The jackknife in the practice shows how far the slope moves without single units {C55}.
- **A result that turns its sign is an error.** Both slopes can be right. Let the learner name the question that each one answers {C5}.
- **Units without a change are useless.** Ask: "Town A builds nothing. What do you lose if you leave it out of a model with year effects?" It shows what a year does on its own. With town effects alone, it adds nothing {C6}.
- **Random effects are the simple regression.** Ask: "The simple regression gives 0.36. Why do random effects give −0.09 with the same rows?" See below.
- **The Hausman test chooses the model.** Ask what the test compares, and whether the answer depends on the question of the study {C19}.
- **Fixed effect means the same everywhere.** Ask what "fixed-effect meta-analysis" holds fixed: one effect for all studies {C21}. Gelman collected five meanings {C20}.

## Other explanations

- **Weighing on your own scales.** A bathroom scale shows 2 kg too much, always. For a diet this does not matter, because you compare today with last month on the same scale. A fixed effect removes the 2 kg. If the scale becomes less accurate over time, the comparison suffers.
- **Runners and shoes.** Fast runners buy better shoes. Comparing the times of the same runner in old and new shoes says more about the shoes than comparing runners, unless they came along with a new trainer.
- **Two sums.** The simple slope is a mixture: 54 parts of 1.33 and 10 parts of −2 give 0.81.
- **Year effects as a control group.** What changes in town A would have changed elsewhere as well. This is the idea of the difference in differences {C22}.
- **Random effects, step by step.** Each unit has its own intercept, as with fixed effects. The model treats the intercepts as draws from one distribution {C47}. It subtracts only a part of the mean of each unit: 87 per cent in the road data. Nothing would be the simple regression, 100 per cent fixed effects. The part grows if units differ more or have more years. The slopes show it: 0.36, −0.09, −0.66. The three towns cannot show it, because their points lie exactly on lines. Random effects fit if chance has distributed the exposure, as in a trial.
- **Fixed or random, for the critical reader.** Collischon and Eberl: nobody has to defend an assumption about the differences between units {C48}. Bell and colleagues: the within-between model gives the same within slope and shows the rest as well {C49 C18}.

## Toy example

`baseA`, `baseB`, `baseC` are the injured cyclists without any lanes, `buildA` to `buildC` the new kilometres per year, `trend` the change in all towns per year, `extra` the change that comes with each new kilometre, `record` the register with or without errors, and `removed` what the right side takes out. A kilometre always prevents 2 injured cyclists.

With both means taken out, the points of A and C coincide and B stays at 0: A builds 1 km less per year than the average town, C 1 km more, B the average.

Tasks that you can set, with results:

- `trend` = 3: the slope with town effects is −0.20, with year effects −2.00.
- `buildB` = 2 and `trend` = 3: −0.50 and −2.00.
- `buildA`, `buildB` and `buildC` all 1: −2.00 with town effects. With year effects there is no slope, because all towns build the same.
- `extra` = 1 and `trend` = −2: −2.20 with town effects and −1.00 with year effects. The truth is −2, so the year effects remove one of the two problems.

## Real-world example

The learner reads who is compared in the first two rows of the Finnish table, judges the interval from −0.02 to 0.09, and turns 0.048 into 0.11 standard deviations. A frequent error is to read the second row (0.028) as a group of its own or as the whole gap. The total in the years of unemployment is −0.097 + 0.028 = −0.069.

Contested: how much weight a null result with a coarse scale deserves, and whether one or two years are enough for harm to appear. The authors themselves see signs of harm after six months or more {C27}, and across 65 articles, mental health and well-being suffer most {C50}. Only the Finnish table measures the gap between people; Tøge takes it from an earlier article {C30}. The Finnish standard errors may be too small, because the article does not say whether they allow for several years of a person {C51}.

If the learner asks why Tøge clusters by country {C52}: people of one country share a crisis, so their errors go together, and the country contains all years of its people.

## Quiz

- **Night shifts (Q5).** Typical: "People with more night shifts have higher blood pressure." Ask: "Which people were compared with which?"
- **Two towns (Q7).** With −6, ask what happened in the town without a ban.
- **Ban everywhere (Q8).** Let the learner write the variable for the ban for three regions and three years and subtract the mean of each year.
- **Reminders (Q9).** Typical: fixed effects, because they are safer. Ask what is left of the reminders after the mean of a practice is subtracted.
- **Hospitals (Q10).** Typical: "3,600 rows are plenty." Ask what December adds if January is known.
- **Needle exchange (Q11).** Typical: "There may be confounders." Ask: "Which came first, the infections or the programme?" Then ask whether an outbreak is constant in a city.
- **Hausman test (Q15).** Typical: "The reviewer is wrong." Ask which slope of the model equals the one that the reviewer wants.

## R practice

- **Only two years.** Without an intercept, the slope is −0.87. Ask where the change goes that all states share.
- **A realistic change.** With −0.31, the standard deviation of all rows was used, with −0.035 the one within states only.
- **The economy.** A formula has one bar. In front of it stand the variables, behind it the fixed effects. −0.54 means that only unemployment went in, −0.45 only the income.
- **Unemployment.** 0.125 as the second slope means that unemployment itself was used in place of the deviation. The model is right and shows the difference between the two slopes.
- **Europe.** The sign turns when the effects for the years come in, because unemployment and road deaths both fell after 2013. Ask the learner to draw both averages over the years. The interval includes zero, and Greece holds 23 per cent of the information, so neither "unemployment saves lives" nor "there is no relationship" follows. The outcome is per 100,000 residents here and per 10,000 in the US data.
- **The 18 and the 30 states (optional section).** Ask what a parliament did in the 30 states. Probably nothing: prices rose. Three comparisons stand behind the −0.64: between the groups (−1.80 for one dollar), among the 30 (−1.10) and among the 18 (0.27). By a decomposition that the practice does not show, their weights are 22, 32 and 45 per cent. The learner may argue that drinkers notice prices in relation to their wages, or that states with high taxes developed differently.
- **Messages.** "Variable was removed because of collinearity" means that the fixed effects already contain it. `NA` as the result of "A realistic change" means that the step "Who changes?" has not run, so the column of the first blank is missing. If `library(fixest)` fails, the package has to be installed first; Primer offers this.
- **Standard errors** differ in the third decimal from the textbook {C45}.

## Limits

**Few units.** The clustered standard error is then too small. The jackknife helps, and so does the wild cluster bootstrap: it turns the residuals of whole units round at random, thousands of times, and asks how often a slope as large as the observed one appears by chance. If a policy starts in very few units, such as two of 16 regions, or, with effects for years, in nearly all at the same time, such as 14 of 16, the interval of the jackknife still misses the truth too often (in 13 of 100 studies in place of 5), and the bootstrap finds differences too rarely, with one region almost never {C55 C57}. This is the usual bootstrap, whose draws assume no effect. Without this assumption, as in `vcovBS(type = "wild")` of the package sandwich, it finds differences far too often. Say so. For the first case, suggest a comparison with how much the 14 regions without the policy change by chance. For the second, say that two regions are too few for a reliable interval. An exposure in amounts that changes everywhere, such as the beer tax, is neither case.

The package covers linear models for repeated observations. It leaves out models for yes/no outcomes and counts, where the within-between model and fixed effects differ {C18}; effects of earlier exposure; slopes that differ between units; and the newer methods for policies that start at different times {C12} or come in different amounts {C46}. For causal questions about one exposure at one point in time, with measured confounders, [g-computation](primer:g-computation) fits better. If a question goes beyond the statements of the package, say so and name a source to check.
