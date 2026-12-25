## Misunderstandings

- **The index is a difference between rich and poor.** Ask: "What does C = 0.2 say about the poorest fifth?" The index alone says nothing about a single group. What helps: calculate C for 20, 35, 30, 55 and 60 per cent, or for 15, 40, 40, 40 and 65 per cent. Both give 0.200, like the first table of the explainer.
- **A negative index means low inequality.** Ask which country in the case is further from equality, Spain with 0.028 or Sweden with −0.025. What helps: the sign shows the direction, the distance from zero shows the size.
- **Pro-rich means good for the rich.** Ask for the meaning of a positive index for diabetes. What helps: say "concentrated among richer people" first, then judge whether the variable is a benefit or a burden {C43}.
- **Zero means equality.** Ask for the group values behind C = 0. What helps: experiment 4, then the areas on both sides of the diagonal {C6}.
- **C runs from −1 to 1 for every variable.** Ask for the largest C at a coverage of 90 per cent. What helps: only the poorest tenth is left out, and C is still only 0.1 {C11}.
- **E removes the ceiling.** Ask for the largest E at a coverage of 95 per cent. It is 4 × 0.95 × 0.05 = 0.19. Only W has the same range at every mean {C58}.
- **The corrected versions are neutral.** Ask which change in all groups leaves E unchanged, then the same for C. Every index ignores some change, and this is its judgement {C25}.
- **Rank and weight are mixed up.** Typical in calculations: the learner multiplies by the rank or by rank − 0.5. What helps: write the weights next to the groups and check that they average zero, counting each group with its share.
- **C of a report and C from group values must be identical.** Groups hide the differences within each fifth, and published values come from unrounded individual data.

## Other explanations

- **The seesaw.** Place the income groups on a seesaw, the poorest far left, the richest far right, the third group on the pivot. The weights 2R − 1 are the distances from the pivot. The generalised index is the average turning force, and dividing by the mean gives C.
- **The guest list.** For the ceiling: 80 of 100 people are invited to a party. Even if exactly the poorest 20 are left out, the guests are most of the population, so their average place in the ranking is only slightly above the middle.
- **Two photographs.** For the mirror property: the same room photographed twice, once showing who is present and once who is missing. An index with the mirror property gives the same size for both.
- **Arguments for each view.** Points (GC, E): each person helped counts the same, and the result does not depend on who is counted. Relative to those who have it (C of the users): how a benefit is shared, the usual view for income. Relative to those who lack it (C of the non-users): who is left behind when most people are served. W: a fixed range and one number for both relative views. Against each stands what it ignores. Let the learner find it.

## Toy example

The state contains `p1` to `p5`, the percentage of users from the poorest to the richest fifth, and `count`, which says whether users or non-users are counted. The values are `mean`, `C`, `GC`, `E`, `W`, `limit` (largest C) and `limit_E` (largest E). `compared` holds the outlined distribution, `note` the experiment and the prediction.

1. Twenty more points: E stays, C falls, W rises, because the relative differences among the non-users grow.
2. Count the non-users: the ranking of the two countries turns round. This prepares France and Romania in the case.
3. The ceiling: C is 0.4 and cannot be larger at this mean, E reaches 0.96, W shows 1.
4. A crossing curve: C is zero although the groups differ by up to 50 points.

After a wrong prediction, ask for the reasoning behind it before you explain. The three challenges have many solutions. If the learner is stuck, ask what happens to C when all bars are halved.

## Real-world example

- **What the learner calculates.** C for Poland (0.076), and C of the screened and the unscreened in France (0.039 and −0.069) and Romania (0.150 and −0.010) {C34}. Typical slip: dividing 0.025 by 64. The mean is needed as a share, 0.64.
- **Why two rankings behave differently.** For specialists, Poland is more unequal in every view, because its gap is larger in points as well. For screening, France leads in points and Romania relative to the few who are screened.
- **What is contested.** The learner may defend the report: counting points treats every person alike, and the report explains its choice {C31}. Ask whether the same reason holds for doctor visits. The label "low" for Sweden is a judgement as well {C36}.
- **What the numbers cannot show.** Intervals were read from a figure and assume known means. The study on programmes {C39} is a snapshot and gives odds ratios.

## Quiz

Discuss a question only after it has been answered.

- **Q10, choosing a version.** Often the view is missing: "E, because it corrects the index." Ask which change in the regions would leave E the same. Or the limit is missing: ask what the ceiling is at 45 and at 92 per cent.
- **Q11, the press release.** Often the answer stops at "coverage has to be considered". Ask for the generalised index before and after.
- **Q15, the mirror property.** Often only the change of sign is named. Ask why the size changes for C.
- **Q17, births in Indonesia.** Often one report is called wrong. Ask which births each report counts, and how large the index can become at a coverage of 92 per cent.

## R practice

The learner works with adults of the US survey NHANES 2009–2012: smoking by income. The objects follow each other: `people` (all rows), `adults` (complete answers), `incomes` (one row per income value), then `mean_smoking`, `GC` and `C`. If R cannot find one, an earlier step has not run yet.

- **Two kinds of weight.** The sample weight says how many people someone stands for, the position weight where they stand in the ranking.
- **Ranks that run on.** In the second task, C for men is 1.757 if `by = sex` is missing. What helps: print the last women and the first men of `groups` and read the column `rank`.
- **The middle is missing.** Without `- share / 2`, C for women is −0.199. What helps: a single group with everyone in it. Its rank should be 0.5.
- **Order of the rows.** Ask which of two people with the same income should have the higher rank {C28}.
- **The sign of E.** E is negative here, so a rise from −0.175 to −0.149 means less inequality. Compare sizes first, then the direction.
- **An interval with zero.** The data cannot tell the direction of the change. This is no proof that nothing changed. It applies to all three views in the last task.

Messages of R: `unexpected input` usually points to a blank that is still there, `unexpected end of input` to a bracket that was not closed. `object 'share' not found` means that a column was used outside the brackets of its table.

## Limits

- The package recommends no version. It names the views and lets the learner choose. Keep it that way.
- Wagstaff's articles of 2005 and 2009 were read as abstracts, and Erreygers' article of 2009 as its free draft of 2006. Say so if a question goes into their details.
- Calculating standard errors, decomposition and need adjustment are outside the scope. Answer briefly and name the follow-up topic. `practice/second_route.R` shows a jackknife that the learner may read.
- NHANES describes civilians outside institutions in the USA in 2009 to 2012. Smoking is self-reported. Incomes above five times the poverty line are recorded as one value, so nothing can be said about differences within the richest quarter.
- All data are snapshots of a gradient. They do not show what causes it.
