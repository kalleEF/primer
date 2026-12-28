## Misunderstandings

- **"The slope index is the difference between the lowest and the highest group."** Ask: where do the middles of these two groups lie on the ranking? They are inside, so the line continues on both sides. With an even gradient and four equal groups, the index is the difference divided by 0.75, with five equal groups divided by 0.8 {C1 C2}.
- **"A relative index of 1 means no inequality."** Ask how it was calculated. This is true for a ratio. If the slope index was divided by the mean, the value without inequality is 0 {C4 C5}. A quick test is to divide the published slope index by the published mean.
- **"The exponentiated coefficient of the logistic model is the relative index."** Ask: which shares does the model give at the ranks 0 and 1? Their ratio is the index. The coefficient gives an odds ratio, which lies further from 1 {C10}. For rare outcomes, both are close to each other.
- **"A negative index is an error."** Ask: which end has the rank 0, and which end has more of the outcome? The shares 36, 28, 20 and 12 per cent give −32.0 points and a ratio of 0.20 {C3}.
- **"It does not matter which side is counted."** Let the learner calculate with people who do not smoke. The slope index changes only its sign, the ratio of the line is 0.65 in place of 5.0. Between the two surveys, it moves away from 1 for smoking (5.0 to 12.2) and towards 1 for not smoking (0.65 to 0.71) {C56}.
- **"One of the two indices must be wrong if they move in opposite directions."** Ask: how many points did each end lose, and how many per cent? Both numbers describe the same change {C13}. Which one matters is a value judgement {C15}.
- **"If the index changes, the groups have changed."** Ask: what else goes into the ranks? The sizes of the groups do {C17}.
- **"The intervals overlap, so both gaps may be equal."** Ask what the question is about: each gap, or the distance between them. The distance has an interval of its own {C59}. In the practice, the two relative indices are 5.0 and 4.1, and their ratio has an interval from about a half to one and a half.
- **"C and the slope index contradict each other."** Ask at which end the rank 0 stands. C usually starts with the worst off {C3}.
- **"A small group does not matter."** Ask: where does it stand in the ranking? Its pull is its share times its distance from the middle {C52}. In the practice, 6 per cent of the people take 7 points off the slope index.
- **"A small index means that nobody is far behind."** Ask: the slope index is 7.6 points. How far behind can the lowest group be? 24 points, for example: the groups have 12, 12, 12 and 36 per cent, and the lowest holds only 5 per cent of the people. With equal groups, the index would be 28.8.

## Other explanations

- **The ranking as a queue.** 100 people stand in line, the best educated in front. Nobody knows the order within a group, so everybody in the group gets the place in its middle. The slope index asks how much the outcome changes on the way from the first to the last place.
- **Line and curve.** The line says "plus 8 points for every quarter of the ranking", the curve on a log scale "times 1.4 for every quarter". Points lead to the slope index, factors to the relative index. This is why many authors take one model for each {C27}.
- **The two surveys of the explainer.** First: 12, 20, 28 and 36 per cent, mean 24, line from 8 to 40, curve from 11.2 to 44.4. Second: 6, 13, 20 and 27 per cent, mean 16.5, line from 2.5 to 30.5, curve from 6.0 to 35.8. The ratio of the line (5.0 and 12.2) jumps, because its top comes close to 0.
- **Does the model matter in published work?** Measles vaccination in Nigeria, from the poorest to the richest fifth: the ratio is 10.6 with a line and 6.4 with a logistic model {C9}.
- **For the dispute on the sizes of the groups**, the best argument of each side. Wagstaff and colleagues: without the sizes, comparisons over time or between countries can mislead {C16}. An illustration of this primer: the difference of the outer groups calls a country with 1 per cent poor people as unequal as one with 50 per cent. Renard and colleagues: an index that worsens when more people reach a high education punishes a success of policy {C17}.

## Toy example

The state holds the sizes of the groups A to D in per cent of the people (`n1` to `n4`, together 100), the shares in per cent (`y1` to `y4`), and `model`: `line`, `log` or `logistic`. `RII` = 0 means that no ratio can be calculated, because one end of the line is not positive. The page then shows "none".

Experiments: 1. minus 4 points in every group (slope index stays at 32.0, relative index 5.00 to 9.00). 2. Older and younger generation with the same shares (28.8 in both, 3.12 to 6.14). 3. A gap at one end (28.8 against 32.0). 4. A rare disease (the line stands at −1.2 per cent at the top).

Challenges, with a solution each: slope index above 36 with a relative index below 4 (30, 40, 50 and 60 per cent). Slope index of 0 with different groups (20, 10, 10 and 20). Log scale above 100 per cent (50, 65, 80 and 90: 102.1 at the bottom, 92.3 with the logistic model).

Further tasks with results (line, equal groups):

- 40, 48, 56 and 64 per cent: slope index 32.0 as at the start, relative index 1.89 in place of 5.00. The same gap in points weighs less if the outcome is frequent.

## Real-world example

The slope index follows from three shares: (28.9 − 9.0) ÷ 0.8 = 24.9 and (17.9 − 2.6) ÷ 0.8 = 19.1. The shortcut works because the middle group lies at rank 0.5. It fails if the outer groups have different sizes. The top and the bottom of the second line, 0.7 and 19.9, give a ratio of about 28, and the article has 6.78. Ask which model was used {C27}. With the three points, a model on a log scale gives 3.6 and 6.7 {C32}.

Contested is the reading: some see progress, because the gap in points has shrunk, others a setback, because children in a good position gained more in per cent. Let the learner argue for both. The numbers cannot show why consumption fell, and the questions differed a little between the surveys {C29}. "Low" means the lowest fifth of its time.

Participation fell from 66.6 to 40.1 per cent {C58}. If children with many soft drinks are missing from the low group, its share is too low and the line too flat. Weights repair this only as far as the missing families resemble the others with the same education.

## Quiz

- **Q3 and Q11:** if the outer groups are used alone, let the learner draw the ranking from 0 to 1 and mark the middles.
- **Q6:** a typical answer says "logistic regression is wrong". The model is fine. Ask which two shares it gives and what they yield. If the reason for the distance is missing, ask for the odds of 41 and of 12 per cent.
- **Q9:** ask what the slope index would do if the programme succeeds. It falls to 0, and half of the people stay behind.
- **Q10:** many repeat both indices without a judgement. Ask: "Which of the two has almost tripled, and what would a reader of the press release believe about the other?"
- **Q12 and Q16:** ask which share each model gives at the top, and which model has a limit there {C7 C48}.
- **Q15:** if the sizes of the groups are missing, ask what else has changed in Germany between 2003 and 2012 besides sport, and how it enters the ranks. The sizes explain little here {C53}.

## R practice

- **women:** the usual error is `cumsum(share)` without `- share / 2`. The rank is then the place where the group ends. An `SII_women` of 0.281 means that `groups` was used in place of `women`.
- **logistic:** the top has rank 0 and comes first. An index below zero or a ratio of 0.23 means that the order was reversed, 6.2 that `exp_b` was taken. The intervals treat the ranks as known.
- **Younger and older adults:** without `by = age_group`, the older people would be ranked behind all younger ones, and their ranks would lie above 1.
- **group-sizes:** the first blank takes both columns, `.(smoking_of, sizes_of)`. With one of them, `cumsum()` runs over two rankings, and some ranks lie above 1. The standard is a choice, so if the answer depends on it, both belong in the report.
- **The product of group and rank.** With `age_group * age_rank`, each age group has a line with its own start and its own slope {C59}. The coefficient of `age_rank` belongs to the younger adults, who come first. The product says how much the slope changes for the older adults. Let the learner write down both lines with the four coefficients.
- **relative-difference:** an answer of −0.21 lacks `exp()`, 5.02 is the relative index of the younger adults, and 0.40 compares both age groups at the top of the ranking. The interval includes 1, the value for equal ratios. This is no proof that the ratios are equal.
- **two-countries:** alphabetical order of the groups (high, low, medium) gives wrong ranks, so ask for the table before the regression. A ratio of 8.9 for Germany comes from the ends of the line. In 2024, the line stands below 0 at the top for Austria, France and Poland. The weighted mean lies 0.4 to 0.5 points from the published value in the Netherlands, France and Sweden, and 0.2 to 0.3 in Poland and Austria. Rounding explains about 0.1. From 2021 to 2025, the slope index is always larger in Germany than in Italy, and the relative index changes places {C70}: ask which of the two results the learner would put into a headline.
- **The objects** follow each other: `people` (all rows), `adults` (both answers), `groups` (one row per level of education), `design`, `line`, `curve_model`, then `by_age`, `ages` and `both` for the two age groups.
- `svydesign` stops with "Clusters not nested in strata" if `nest = TRUE` is missing.
- **Own data:** most errors come from `my_order`: a group written in another way, or the order from the bottom to the top, which changes the sign of the slope index. Variables such as age belong into `my_adjust`. The script stops with a message for a group that is missing in `my_order`, weights that are no numbers, other codes than 0 and 1, and fewer than three groups. Two surveys that number their strata alike need `paste(compare, stratum)`, unless both went to the same places.

## Limits

The primer covers yes/no outcomes from surveys. For death rates, a Poisson model with person-years is common, and for years of life or scores a linear one. After a logistic model with further variables, both indices come from averaged predictions {C49}. In R, `svypredmeans()` gives them. The primer on [g-computation](primer:g-computation) explains the idea. Questions on causes behind the gradient belong to decomposition, those on the choice between education, income and deprivation to measures of social position. Both indices also work with a rank for every person, such as income in euros {C57}. In R, every distinct income is then a group of its own, sorted from the highest: `factor(income, levels = sort(unique(income), decreasing = TRUE))`. The other lines stay the same. An alternative is the [concentration index](primer:concentration-index) {C19}.
