## Misunderstandings

- **"The slope index is the difference between the lowest and the highest group."** Ask: where do the middles of these two groups lie on the ranking? They are inside, so the line continues on both sides. With an even gradient and four equal groups, the index is the difference divided by 0.75, with five equal groups divided by 0.8 {C1 C2}.
- **"A relative index of 1 means no inequality."** Ask: how was the index calculated? This is true for a ratio. If the slope index was divided by the mean, the value without inequality is 0 {C4 C5}. A quick test is to divide the published slope index by the published mean.
- **"The exponentiated coefficient of the logistic model is the relative index."** Ask: which shares does the model give at rank 0 and at rank 1? Their ratio is the index. The coefficient gives an odds ratio, which lies further from 1 {C10}. For rare outcomes, both are close to each other.
- **"One of the two indices must be wrong if they move in opposite directions."** Ask: how many points did each end lose, and how many per cent? Both numbers describe the same change {C13}. Which one matters is a value judgement {C15}.
- **"If the index changes, the groups have changed."** Ask: what else goes into the ranks? The sizes of the groups do {C17}. Let the learner give the two surveys of the example the same shares and other sizes.
- **"A small index means that nobody is far behind."** A small group hardly counts. If the lowest group with 36 per cent smokers holds only 5 per cent of the people, and the others have 12 per cent, the slope index is 7.6 points. With four groups of equal size, it would be 28.8. Ask who is missing in the summary.

## Other explanations

- **The ranking as a queue.** 100 people stand in line, the best educated in front. Nobody knows the order within a group, so everybody in the group gets the place in its middle. The slope index asks how much the outcome changes on the way from the first to the last place.
- **The slope index as a corrected difference.** The outer groups are not the ends of society. The index extends the trend of all groups to the ends, and large groups have more say.
- **Line and curve.** The line says "plus 8 points for every quarter of the ranking", the curve on a log scale "times 1.4 for every quarter". Points lead to the slope index, factors to the relative index. This is why many authors take one model for each {C27}.
- **Two bank accounts** for the trend: one falls from 40 to 30, the other from 10 to 4. The distance has become smaller, the ratio larger.
- **For the dispute on the sizes of the groups**, the best argument of each side. Wagstaff and colleagues: an index that ignores the sizes calls a country with 1 per cent poor people as unequal as one with 50 per cent {C16}. Renard and colleagues: an index that worsens when more people reach a high education punishes a success of policy {C17}.

## Toy example

The state holds the sizes of the groups A to D in per cent of the people (`n1` to `n4`, together 100), the shares of smokers in per cent (`y1` to `y4`), and `model`: `line` or `log`. `RII` = 0 means that no ratio can be calculated, because one end of the line is not positive. The page then shows "none".

Tasks with their results (straight line, equal groups, if nothing else is said):

- 40, 48, 56 and 64 per cent: slope index 32.0 as at the start, while the relative index falls from 5.00 to 1.89. The same gap in points weighs less if the outcome is frequent.
- 36, 28, 20 and 12 per cent: slope index −32.0, relative index 0.20. This is the start seen from the other end of the ranking.
- 12, 12, 12 and 36 per cent, and the borders at 32, 64 and 95: slope index 7.6. A small group hardly pulls on the line.
- 12, 26, 34 and 36 per cent: slope index 32.0 as at the start, although both middle groups have risen by 6 points. The mean rises to 27.0, so the relative index falls to 3.91.
- The start with "Log scale": 11.2 and 44.4 per cent at the ends, relative index 3.97.

## Real-world example

The learner calculates the slope index from three shares: (28.9 − 9.0) ÷ 0.8 = 24.9 and (17.9 − 2.6) ÷ 0.8 = 19.1. The shortcut works because the middle group lies at rank 0.5. It fails if the outer groups have different sizes. The ends of the second line, 0.7 and 19.9, give a ratio of about 28, and the article has 6.78. Lead to the question of which model was used {C27}. With the three points, a model on a log scale gives 3.6 and 6.7 {C32}.

Contested is the reading: some see progress, because the gap in points has shrunk, others a setback, because children in a good position gained more in per cent. Let the learner argue for both. The numbers cannot show why consumption fell, and the questions differed a little between the surveys {C29}. The groups are fifths of a ranking, so "low" means the lowest fifth of its time.

In the English example, the groups are areas. The slope index says nothing about the life expectancy of poorer and richer people {C31}.

## Quiz

- **Q6:** a typical answer says "logistic regression is wrong". The model is fine. Ask which two shares it gives and what they yield. If the reason for the distance is missing, ask for the odds of 41 and of 12 per cent.
- **Q10:** many repeat both indices without a judgement. Ask: "Which of the two has almost tripled, and what would a reader of the press release believe about the other?" If the explanation is missing, ask what has happened to poor health as a whole.
- **Q15:** most see that both indices rise. If the third point is missing, ask what else has changed in Germany between 2003 and 2012 besides sport, and how it enters the ranks.
- **Q3 and Q11:** if the outer groups are used alone, let the learner draw the ranking from 0 to 1 and mark the middles.

## R practice

- **women:** the usual error is `cumsum(share)` without `- share / 2`. The rank is then the lower end of the group. An `SII_women` of 0.281 means that `groups` was used in place of `women`.
- **logistic:** `ends[1]` belongs to rank 0. An index below zero or a ratio of 0.23 means that the order was turned round, 6.2 that `exp_b` was taken.
- **young-and-old:** without `by = age_group`, the older people are ranked behind all younger ones, and their ranks lie above 1.
- **group-sizes:** the blank takes the condition for the rows, `age_group == "25 to 44"`. Without it, R stops with "Supplied 10 items to be assigned to 5 items of column 'share'". Both tables have the same order of the groups, because `keyby` has sorted them.
- `svydesign` stops with "Clusters not nested in strata" if `nest = TRUE` is missing. The message "has only one PSU at stage 1" names a stratum with a single sampled area. The script for own data contains an option for this case.
- "non-integer #successes in a binomial glm!" is a warning of `binomial()` with weights. `quasibinomial()` gives the same estimates without it.
- With own data, most errors come from `my_order`: a group written in another way, or the order from the bottom to the top. The second one turns the sign of the slope index round.

## Limits

The primer covers yes/no outcomes from surveys. For death rates, a Poisson model with person-years is common, and for years of life or scores a linear one. Send questions on causes behind the gradient to decomposition, those on the choice between education, income and deprivation to measures of social position. The primer recommends no model for every case. It gives the reasons for and against each, and it asks for a clear report. It does not test whether two indices differ.
