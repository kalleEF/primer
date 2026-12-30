## Misunderstandings

- **"If the difference falls, the ratio must fall as well."** Ask for the decline of each group, first in points, then in per cent. The town of the explainer: 16 and 12 points, 40 and 60 per cent {C8}.
- **"One of the two measures must be wrong."** Both follow from the same two numbers. Let the learner say which question each answers {C5 C6}.
- **"16 per cent more"** for 24 against 8 per cent. The difference is 16 percentage points, and in per cent it is 200 more. Ask: 16 per cent of what?
- **"A ratio of 0.5 is a smaller gap than a ratio of 2."** Ask how the ratio looks if the groups change places {C6}.
- **"The ratio of the healthy has to show the same trend."** Let the learner calculate 60 ÷ 80 and 76 ÷ 92. The same points stand beside another level {C11}.
- **"A small ratio means little inequality."** Ask for the largest ratio that is possible at this level: 100 divided by the share of the better-off group {C13}.
- **"The intervals overlap, so nothing has changed."** Ask what the question is about: each gap, or the change. The change has an interval of its own {C15 C20}.
- **"No clear change means no change."** Ask for the ends of the interval. In the practice, −3.6 to 4.9 points contain gaps that would matter.
- **"The relative gap always grows when health improves."** It is a tendency. Kazakhstan and Uzbekistan had few deaths of children and small ratios {C35}.
- **"The better measure is the relative one, because most articles use it."** Frequent use is no argument {C3}. Ask what a reader cannot learn from it {C4}.

## Other explanations

- **Two runners.** One stands at 40 metres from the finish, the other at 20. Each runs 10 metres: the distance between them is still 20 metres, but the first now has three times as far to go in place of twice. Points are metres, the ratio compares what is left.
- **Prices.** A loaf costs 2 euros in one shop and 3 in another. If both raise the price by 1 euro, the difference stays, and the ratio falls from 1.5 to 1.33. This is the case of an outcome that becomes more frequent {C10}.
- **The rule in one line.** Difference: compare the declines in points. Ratio: compare them in per cent.
- **Why the logarithm?** Doubling and halving are the same step in opposite directions. The logarithm turns them into +0.69 and −0.69, so an interval can reach equally far to both sides {C14}.
- **The dispute, with the best argument of each side.** Absolute: the additional deaths affect people's lives {C17}. Relative: as long as the ratio does not shrink, the gap is not on its way to disappear {C18}.

## Toy example

The state holds `high` and `low`, the shares of ill people in per cent. `ratio` or `healthy` = 0 stands for "none", because nothing can be divided by 0. The lines run through the dot of the comparison if there is one. The shaded wedge marks a smaller difference with a larger ratio.

Experiments: 1. Two towns: 2 and 6 per cent (difference 4, ratio 3.00) against 30 and 45 (15 and 1.50). 2. Keep the pace: from 30 and 45 to 15 and 22.5 per cent (15 to 7.5 points, ratio 1.50). With 15 and 30, the ratio would be 2.00. 3. More of it: from 50 and 70 to 70 and 90 per cent (20 points, 1.40 to 1.29, for the healthy 0.60 to 0.33).

Challenges, with a solution each: into the wedge (8 and 24). A ratio below 1.3 with 20 points or more (75 and 95). A ratio of at least 8 with less than 5 points (0.5 and 4.5).

Further task: find two places with the same ratio for the ill and another one for the healthy. 10 and 20 per cent give 2.00 and 0.89, 40 and 80 give 2.00 and 0.33.

## Real-world example

The rates follow from difference and ratio, for example 688 ÷ 0.86 = 800 for Switzerland {C25}. The usual error is 688 ÷ 1.86 = 370. Ask: which part of the ratio belongs to the difference?

Finland is the best case to understand the rule. Both groups lose about 360 deaths, so the difference stays. This is 37 per cent of the lower and 22 per cent of the higher rate.

Contested is the word success. The authors argue with the absolute view {C17 C26}. Let the learner write the conclusion of a critic who uses the ratio. The study cannot say why the difference shrank, and the group with low education is a smaller and perhaps more extreme one at the end {C16}.

## Quiz

- **Q2:** if the answer is 150, let the learner test it: 150 × 1.6 = 240 is the rate, and the difference is only 90.
- **Q6:** if 7.4 comes out, ask what happens to the uncertainty if two errors can cancel each other out.
- **Q7:** many calculate both ratios and forget the reason. Ask: beside which number do the 4 points stand in each case?
- **Q8:** the interval of 1.4 follows from the widths on the log scale: the standard errors are about 0.117 and 0.108, together 0.160.
- **Q10:** a typical answer lacks the level or the unit of the difference. Ask whether a reader could recalculate both measures.
- **Q11:** if only the small groups are named, ask why he chose this pair.

## R practice

- **women:** a ratio of 0.62 means high divided by low education. If `change_women` is 0.19, `exp()` is missing. If the last value is 0.95, the ages have not been made equal. With `over = ~low` it is −0.72, because the ages still differ between the years. With `over = ~year` it is 1.74, because low and high education still differ in age. Ask: which of the four groups still have different ages? Then ask: which women were older in 2012, and how often did they smoke? From 55 to 64, it was 13 per cent with low and 19 with high education, from 25 to 34 it was 41 and 20.
- **Why standardise in place of adding age to the model?** The gap differs between the age groups. Standardisation says openly which ages count how much. The model chooses weights of its own, and they differ between the years.
- **other-side:** the shares are taken away from 1 and not from 100, because the table holds shares.
- **exercise-gap:** without `keyby = .(sex, year)`, men and women are mixed. If the change is 5.2 points, it belongs to the men. The subset is taken from the design and not from the data. This keeps the design complete and changes little here.
- **The Poisson model for a yes/no outcome.** The learner may ask why this is allowed. The model is only used to put the shares on a log scale. `svyglm()` calculates the standard errors from the data and not from the Poisson assumption.
- **The product** `low * factor(year)` gives four coefficients: high education in 2012, low against high in 2012, 2023 against 2012 for high education, and how much larger the gap is in 2023. Let the learner build the four shares from them.
- **The objects** follow each other: `people`, `men`, `shares` (one row per year and education), `gap` (one row per year), `outer_men` and `design`, `in_2023`, then both models of the change, `by_age` (one row per year and age group), `standard` (the common ages), `same_ages` (the design with new weights) and `same_age`.
- **What the intervals leave out:** the sampled areas {C33}, and the change of the method. In 2023, people could answer on the internet {C38}. Ask in which group this could change the answers more.
- **Own data:** if the same people were asked twice, `my_panel` has to be TRUE and `my_cluster` the number of the person, or the area if areas were drawn as well. Otherwise, the interval of the change is usually too wide. Most errors come from the order in `my_two_groups` (the group that is worse off stands first) and from outcomes that are coded 1 and 2. For rates per person-year, the lines for shares do not suit: use a Poisson model with the logarithm of the person-years as an offset.

## Limits

The primer covers two groups at one or two points in time. For all groups of a ranking, the next steps are the [slope and relative index of inequality](primer:slope-and-relative-index-of-inequality) and the [concentration index](primer:concentration-index). The odds ratio has the same distance from 1 on both sides of an outcome and no ceiling. Many readers take it for a ratio of shares, though. Standardisation for age, attributable fractions, and the question why a gap exists belong to other primers. In the practice, only the step "The same age" and the last number of the first task take age into account. All other numbers compare people from 25 to 64 as they are, and those with low education are older on average. The numbers of the toy example and of the town are invented.
