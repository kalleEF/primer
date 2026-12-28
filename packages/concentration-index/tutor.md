## Misunderstandings

- **The index is a difference between rich and poor.** Ask: "What does C = 0.2 say about the poorest fifth?" What helps: calculate C for 25, 25, 35, 55 and 60 per cent. The gap between the outer groups is 35 points in place of 40, and C is 0.200 as in the first table of the explainer.
- **A negative index means low inequality.** Ask which country in the case is further from equality, Spain with 0.028 or Sweden with −0.025.
- **A point of the curve is the share screened in a group.** Ask: "The poorest fifth holds 10 per cent of all screened people, and 40 per cent of the population are screened. What share of this fifth is screened?" It is 0.10 × 40 / 0.20 = 20 per cent.
- **Pro-rich means good for the rich.** Ask for the meaning of a positive index for diabetes. What helps: say "concentrated among richer people", then ask whether the variable is a benefit or a burden {C43}.
- **Zero means equality, and it is the aim.** Ask for the group values behind C = 0, and what a zero for diabetes would need: moving cases to richer people, or fewer cases among poorer people. What helps: experiment 4, then the areas on both sides of the diagonal {C6}.
- **C runs from −1 to 1 for every variable.** Ask for the largest C at a coverage of 90 per cent. What helps: only the poorest tenth is left out, and C is still only 0.1 {C11}.
- **Numbers as answers are enough for C.** Ask what happens if answers from 1 to 5 are coded 11 to 15: the mean rises, and C shrinks {C65}. The ranking needs an order as well, which names of regions lack {C59}.
- **A corrected index contains no judgement.** Ask which change in all groups leaves it the same. Equal points: GC and E. Equal percentages among the people who are counted: C. None of these: W {C20 C25}.
- **E removes the ceiling.** Ask for the largest E at a coverage of 95 per cent. It is 4 × 0.95 × 0.05 = 0.19. Only W has the same range at every mean {C58}.
- **Rank and weight are mixed up.** Ask for the weight of the richest fifth. 0.8 is right. The answer 0.9 is the rank, and 0.4 is rank − 0.5, which gives half of the index.
- **C and the slope index contradict each other.** Often only the start of the ranking differs: C begins with the poorest, some reports on the [slope index](primer:slope-and-relative-index-of-inequality) with the best off {C82}. Ask at which end the rank 0 stands in each of the two.
- **Groups of different size are treated as equal.** In the check on smoking by education (shares 0.2, 0.5 and 0.3 with 40, 30 and 10 per cent), this gives −0.25 instead of −0.22. Ask which stretch of the line the middle group covers, and where the middle of this stretch lies {C5}.

## Other explanations

- **Formulas.** GC is the average of value × (2 × rank − 1). C = GC / mean. E (Erreygers) = 4 × GC, with GC as a share. W (Wagstaff) = C / (1 − mean), or the sum of both sizes of C. C of the others = −GC / (1 − mean). C × 75 is the percentage of all screenings that would have to move, GC × 75 the number of people per 100.
- **Running examples.** First country: 20, 30, 40, 50 and 60 per cent, C 0.200, GC 0.080, E 0.320, W 0.333, C of the unscreened −0.133. Second country: 10 points more everywhere, C 0.160, GC 0.080, E and W 0.320, C of the unscreened −0.160.
- **The seesaw.** The poorest group sits far left, the richest far right, the third on the pivot. The weights 2R − 1 are the distances from the pivot. The generalised index is the average turning force, and dividing by the mean gives C.
- **Arguments for each view.** Points (GC and E, Erreygers): one more person screened at the same place in the ranking counts the same at a low and at a high coverage, and the result does not depend on who is counted. Relative to those who have it (C of the users): how a benefit is shared. Relative to those who lack it (C of the non-users): who is left behind, which may fit the principle of helping people in proportion to their disadvantage {C67}. W (Wagstaff, if both relative views disagree): a fixed range and one number for both. Ataguba's objection hits both E and W: if a service starts with the richest, W is 1 from the first person on, and E is 0.64 at a coverage of 20 and of 80 per cent {C68}.
- **Why can no relative index have the mirror property?** If all shares grow by a quarter, a relative index stays the same. The shares of the others then change by different percentages, so their index moves {C18}.
- **Questions that learners ask.** *Why does my C differ from the published one?* Groups hide differences, and printed values are rounded {C76}. *Is a C of 0.2 large?* No threshold exists. Compare with the package (0.03 and 0.08 for specialists, −0.23 for smoking), the rule of 75 and the ceiling. *GC or E?* Both take the same view. *Costs, quality of life?* C and GC fit costs, scores with two limits are outside the package. *Adjust for age?* If outcome and income both change with age, C also shows differences between young and old. The report has to say so.

## Toy example

The state contains `p1` to `p5`, the percentage of users from the poorest to the richest fifth, and `count`: users or non-users. The values are `mean`, `C`, `GC`, `E`, `W`, `limit` (largest C) and `limit_E` (largest E). `compared` holds the outlined distribution, `note` the experiment and the prediction.

1. Count the non-users: the ranking of the two countries turns round.
2. Twenty more points: E stays, C falls, W rises, because the mean moves away from 50 per cent. From 10, 20, 30, 40 and 50 per cent, W falls, from 0.381 to 0.320.
3. The ceiling: C is 0.4 and cannot be larger at this mean, E reaches 0.96, W shows 1.
4. A crossing curve: C is zero although the groups differ by up to 50 points.

After a wrong prediction, ask for the reasoning. For the same C, ask what happens to it when all bars are halved. For the small E, C above 0.3 needs a mean below about 8 per cent, because E is 4 × C × mean. For E equal to W, ask by what C is multiplied to get E (4 × mean), and by what it is divided to get W (1 − mean).

## Real-world example

- **What the learner calculates.** C for Poland (0.076), and C of the screened and the unscreened in France (0.039 and −0.069) and Romania (0.150 and −0.010) {C34}. Typical slip: dividing 0.025 by 64. The mean is needed as a share, 0.64.
- **What is contested.** The learner may defend the report: for screening, it names its aim, absolute inequality, and explains it {C31}. The label "low" for Sweden is a judgement as well {C36}.

## Quiz

Discuss a question only after it has been answered. The learner sees other numbers, so ask for the topic.

- **Four regions and the check before school.** Often the view is missing: "E, because it corrects the index." Ask which change in the regions would leave E the same. Or the weakness is missing: for C and E, ask how large the index can become at a coverage of 45 and of 92 per cent, for W, which two views it mixes.
- **Press release on cancer screening.** Often the answer stops at "coverage has to be considered". Ask for the generalised index before and after.
- **Mirror property.** Often only the change of sign is named. Ask why the size changes for C.
- **Two reports on births in Indonesia.** Often one report is called wrong. Ask which births an index can count, and calculate both. "More births" is another slip: their number fell, and only the share in poorer households grew.

## R practice

The objects follow each other: `people` (all rows), `adults` (complete answers), `incomes` (one row per income value), then `mean_smoking`, `GC` and `C`. If R cannot find one, an earlier step has not run.

- **Ranks that run on.** In the second task, C for men is 1.757 if `by = sex` is missing. Look at `rank` in `groups` where the women end.
- **The middle is missing.** Without `- share / 2`, C for women is −0.199. What helps: one group with everyone in it has the rank 0.5.
- **The report on women and men.** Often missing: why the view fits the purpose, and the values of the groups.
- **What is the jackknife?** Leave out one of the 62 areas (in fact masked units that stand for them {C88}), let the others of its stratum take over its weight, and calculate C again {C84}. If C hardly changes, it depends little on the choice of the areas. A picture: a team plays 62 matches, each without one of its players, to see how much the result depends on single players.
- **Why a function?** `withReplicates()` hands over new weights in each round. The calculation therefore has to start from the weights, and nothing may be stored from the round before.
- **Two intervals overlap.** For E, the intervals of men and women overlap a little, and the interval of the difference leaves out zero {C56 C85}. Ask what the question is about: each group, or the distance between them. Intervals that stay apart settle the question, overlapping ones do not {C87}.
- **The sign of E.** E is negative here, so a rise from −0.175 to −0.149 means less inequality.
- **An interval with zero.** The data cannot tell the direction of the change. This is no proof that nothing changed.
- **Germany and the Netherlands.** Typical slips: E is 100 times too large, because the shares are in per cent, the weights are missing the factor 2, or the products are added up and never divided by five. The two countries change places between C and E, because bad health is almost twice as frequent in Germany {C80}. The table has no intervals.
- **Own data.** You receive neither code nor output of this step. Ask for the text of an error message, never for rows of data. Without a message, a ranking that rises with deprivation turns every sign round, and missing incomes that are coded as numbers such as 99 count as rich. Otherwise the script stops and says why: the ranking consists of words (turn them into numbers in part 2), the outcome holds other codes than 0 and 1 (recode yes and no to 1 and 0; `my_yes_no <- FALSE` is for amounts such as costs only), it has negative values (C does not fit), or in one group nobody or everybody has the outcome (join groups or leave this one out).

Messages of R: `unexpected input` usually points to an open blank, `unexpected end of input` to a missing bracket. `object 'share' not found`: a column was used outside the brackets of its table.

## Limits

- The package recommends no version, so do not either.
- The open points of the package name the articles that were read in part or as abstracts.
- The practice shows one way to intervals, the jackknife, and the bootstrap for data without sampled areas. Other ways belong to the topic "Survey weights and complex designs". If a topic is outside the scope, answer briefly and name the follow-up topic.
