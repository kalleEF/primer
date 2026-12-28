## Misunderstandings

- **Allostatic load is the amount of stress.** Ask: "Which of the five biomarkers in the table is a messenger of the stress response?" None is. What helps: the figure with the four boxes and the lower arrows {C5 C6}.
- **A mean score of 2.5 in two surveys shows that both populations are equally healthy.** Ask how many biomarkers the score has, and whose values set the cut-offs. What helps: experiment 3, where everyone becomes healthier and the mean stays at 1.25 {C18}.
- **z-scores are comparable, because they are standardised.** Ask what the mean z-score of any sample is. It is 0, so two samples need the mean and the standard deviation of one of them. What helps: experiment 3, where nobody's z-score changes.
- **Then quartiles are useless.** Ask what quartiles of the whole sample say about two income groups. Within one sample, groups that share the cut-offs can differ, and this is how most studies use them {C14}.
- **Clinical limits are always better.** Ask which clinical limit exists for cortisol {C16}. They also miss values that are raised and still lie inside the limit, while allostatic load was meant to find the state before a disease {C15}.
- **Separate cut-offs for women and men are fairer.** Ask which comparison the study makes. Differences between the sexes disappear, differences between income groups stay.
- **A person with 3 points is 10 years older inside.** Ask from which people the 0.051 points per year come. Points become years only for averages of groups {C30}.
- **A higher score means a higher risk of 46 per cent, so it kills.** Ask what remains at equal age, sex and deprivation. It is 8 per cent, and an association is no proof of a cause {C27}.
- **More biomarkers make a score better.** Ask which system gets the new votes. A sum gives the weight to systems with many biomarkers {C19}.
- **A tablet solves the problem.** Ask what has happened to the vessels in the years before the tablet. It lowers the value. Whether the load falls depends on what the score should describe {C20}.

## Other explanations

- **The door.** Someone opens and shuts a door gently for years, and it holds. Slam it every day, and the hinges wear out, although each single bang does no harm. Adrenaline and cortisol move the door, blood pressure and blood sugar are the hinges.
- **The school grade on a curve.** If the worst quarter of each class fails, the share of failures is the same in every class. It says nothing about which class knows more. A fixed pass mark can. This is the difference between quartiles and clinical limits.
- **Concept or prediction?** For a marker of the HPA axis in every score: the name should fit the content, and without it the score is one of many risk scores {C23 C24}. Against: cortisol changes within hours and is missing in many surveys. In the comparison of McCrory and colleagues, only 3 of 13 cohorts had it, so the lack of a link there is weak evidence. DHEA-S, another primary mediator, was linked with health {C22 C25}.
- **One factor behind all systems?** An analysis of 23 biomarkers supports a shared factor and shows its limit: blood pressure has a weak link with it, LDL cholesterol none, and cortisol and adrenaline point in the opposite direction {C28}.

## Toy example

The state holds Eva's five values (`crp`, `heart`, `hdl`, `waist`, `hba1c`), `better` (improvement of all values in per cent), `treated` (Finn takes a medicine), `count` (treated people count as high risk) and `rule` (`quarter`, `clinical` or `z`). The gaps are the mean of the four adults with low incomes minus the mean of the other four.

1. Three verdicts: HbA1c rises from 5.3 to 6.5. Only the clinical limits give Eva a point. Two others have higher values, and her mean z-score rises from −0.85 to −0.56. With 11, it is −0.24, still below 0. This holds for a group of eight only, where no value can lie more than 2.47 standard deviations from the mean. In the survey, 11 lies 7.8 out, and her mean would be 1.13.
2. Someone else's score: Eva's CRP of 5.5 takes a point from Carla, whose values have not changed.
3. Healthier for all: with 10 per cent better values, the gap falls from 1.25 to 0.50 with clinical limits, because more values of people with low incomes lie just beyond a limit. The mean falls from 1.38 to 0.50. With quartiles, the gap stays at 1.50 and the mean at 1.25.
4. A medicine: treating Finn raises the gap from 1.25 to 1.50. If treated people count, it is 1.25 again.

If the learner is stuck under "Your turn", ask for the first task: "Whose two values are the worst for the pulse, and what would push Hugo out?" For the second: "Which numbers lie beyond the clinical limit and are still better than the second worst value of the row?" For the third: "How close to each limit can Eva go?"

## Real-world example

- **What the learner calculates.** 2.4 × 0.15 = 0.36 points, and e^(−0.235) = 0.79, so 21 per cent fewer or 0.23 of 1.11 values.
- **Quartiles in the three cities.** The share for CRP is about 0.25 everywhere, and the part for blood pressure fits as well (0.47, 0.46 and 0.49 for two biomarkers). This suggests quartiles of each city. In Lausanne, the seven metabolic values give 2.15 points in place of 1.75, and the article gives no reason {C58}.
- **Why the paper on the tax credit says 23 per cent.** It reads the coefficient as a percentage {C55}.
- **Where the reading is contested.** Whether scores without primary mediators may be called allostatic load {C23}. Neither study has one {C42}. And what raised the employment of single mothers, the welfare reform (Kleven) or the tax credit (Schanzenbach and Strain) {C68 C75 C76}. The two examine employment and not health.
- **What the numbers cannot show.** In the neighbourhood study, whether poor health leads to a poor neighbourhood. In the other study, whether both groups of mothers would have developed equally without the reform. In both, whether stress was the way. The second survey on the tax credit (7 per cent fewer days with poor mental health, 1 to 13) asks about stress, depression and emotional problems together {C67 C69}.

## Quiz

Discuss a question only after it has been answered.

- **Press release on children.** Often the criticism names stress, and the new sentence still says "makes ill". Ask whether one of the four biomarkers is an illness.
- **Two German health surveys.** Often the reason for the cut-offs is missing. Ask what the mean would be with new quartiles in 2023. Quartiles of the first survey are as good as clinical limits here.
- **Stress test from the internet.** Often only one problem is named. Ask with whom the friend was compared.
- **Medicines and the income gap.** Tempting is "right", because the same share is treated. Ask how many of 100 people lose their point in each group: 20 and 10. In the toy example, the gap comes out too large, because only Finn, who has a high income, gets a medicine, and Carla, who has a low income, gets none.
- **Forty per cent and seven per cent.** If the learner chooses the 7 per cent of all deaths, let them compare two people with one point difference.

## R practice

The objects follow each other: `people`, `adults`, `long`, `cutoffs`, `scores`. The step "How certain is the gap?" defines the functions `sets_of_weights()`, `average()` and `income_means()`, which all later intervals need. If R cannot find one of these names, an earlier step has not run.

- **The mean with clinical limits is 1.66.** HDL counts on the wrong side. With 0.86 or 1.86, nobody or everybody has a point for HDL, because `risk` was compared in place of `value`.
- **The gap at the same age stays at 0.41.** The old scores were compared. The result has to come from `same_age`.
- **The difference between the sexes stays at 0.08.** The share was calculated for each biomarker only, or `high` was added up again. With 0.11 (and 0.36 for the incomes), the tables were joined by biomarker only.
- **What does `function(w, data, column)` mean?** Three empty places. withReplicates() fills the first two in each round, with the weights and the table. The learner fills the third one, for example with `column = "clinical"`.
- **What is a stratum?** A group of similar areas. The areas were drawn within each of the 15 strata, so the spread between strata does not count as chance. 31 areas minus 15 strata leave 16 degrees of freedom for the interval.
- **What is the jackknife?** Leave out one of the 31 areas, let the others of its stratum take over its weight, and calculate the gap again. The more the 31 gaps differ, the wider the interval. `withReplicates()` hands over new weights in each round, so the function has to start from the weights.
- **The interval in the task differs from the one in `second_route.R`.** The practice treats the cut-offs as known, the other file calculates them anew each time {C52}. For the income gap, the difference is 0.01.
- **`All replicates contained NAs` in the task on own cut-offs.** With `by = sex` alone, the count runs through all five biomarkers together. The table of cut-offs then has two rows in place of five, and three biomarkers get none.
- **`object 'clinical' not found`** in the first task: a blank is still open, so the column does not exist yet.
- **The last task gives a gap of 0.32.** The old column was used. The steps: limits, points, score per person, new column in `scores`, new sets of weights.
- **Why weights everywhere?** Without them, groups that were sampled more often count too much. The gap between low and high incomes would be 0.38 in place of 0.41.
- **Own data.** You receive neither code nor output of this step. Ask for the text of an error message, never for rows of data. The script stops and names the cause if a name in `my_pair` is not in the file, a value is 0 or less, `my_yes` is wrong, or a group has nobody of some age. It does not notice codes such as 999 or another unit than that of the limit: ask whether the lowest and highest value of each biomarker in part 2 can be real. Nobody has to name them. With `NA` as the limit of a biomarker, the score with clinical limits is left out, and the other three remain. Treated people count as high risk if `my_markers` names the column with the medicine. `All replicates contained NAs` points to a score that is `NA` for a whole group.

## Limits

- The package recommends no list of biomarkers. It gives five questions for a methods section.
- Not covered: grade of membership models, latent variables, growth of the load over a life, genetics, and methods for missing values. Answer briefly and name the follow-up topic, if the package has one.
- The open points of the package name the articles that were read in part or not at all.
- The gradient of a count along income: divide it by the number of biomarkers, then use the primer on the [concentration index](primer:concentration-index) or on the [slope index](primer:slope-and-relative-index-of-inequality) (linear model).
- For questions on own values, refer to a doctor.
