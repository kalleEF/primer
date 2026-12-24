## Misunderstandings

- **The index is a difference between rich and poor.** Question that reveals it: "What does C = 0.2 say about the poorest fifth?" The index alone says nothing about a single group. What helps: let the learner build two different tables with the same C, for example by moving points between the second and the fourth fifth in the toy example.
- **Pro-rich means good for the rich.** Ask for the meaning of a positive index for diabetes. What helps: replace the word by "concentrated among richer people" and then judge whether the variable is a benefit or a burden.
- **Zero means equality.** Ask for the group values behind C = 0. What helps: experiment 4, then the areas on both sides of the diagonal.
- **C runs from −1 to 1 for every variable.** Ask for the largest possible C at a coverage of 90 per cent. What helps: imagine that only the poorest tenth is left out. Everyone else has the service, and the index is still only 0.1.
- **The corrected versions are neutral.** Ask which change in all groups leaves E unchanged, then the same question for C. What helps: every index ignores some change, and this is its judgement. The press release in question Q10 is a good case once it has been answered.
- **Rank and weight are mixed up.** Typical in calculations: the learner multiplies by the rank or by rank − 0.5. What helps: write the five weights −0.8, −0.4, 0, 0.4 and 0.8 next to the groups and check that they add up to zero.
- **C of a report and C from group values must be identical.** What helps: groups hide the differences within each fifth, and published values come from unrounded individual data.

## Other explanations

- **The seesaw.** Place the income groups on a seesaw, the poorest far left, the richest far right, the third group on the pivot. The weights 2R − 1 are the distances from the pivot. The generalised index is the average turning force, and dividing by the mean gives C.
- **The guest list.** For the ceiling: 80 of 100 people are invited to a party. Even if only the poorest 20 are left out, the guests are most of the population, so their average position in the ranking can only be slightly above the middle.
- **Two photographs.** For the mirror property: the same room photographed twice, once showing who is present and once who is missing. An index with the mirror property gives the same size for both photographs.
- **Three pills, after Kjellsson, Gerdtham and Petrie {C25}.** One gives everyone the same number of points, one raises everyone by the same percentage, one shrinks everyone's shortfall by the same percentage. Ask the learner which pill leaves inequality the same for them, then name the matching index.

## Toy example

The state contains `p1` to `p5`, the percentage of users in each income fifth from the poorest to the richest, and `count`, which says whether users or non-users are counted. The values are `mean`, `C`, `GC`, `E`, `W` and `limit`, the largest possible C. `compared` holds the grey distribution, `note` the experiment and the prediction.

1. Ten points for everyone: E stays, C falls, W moves slightly. Point to the denominator of each index.
2. Count the non-users: C reverses the ranking of the two countries, E and W keep it. This prepares the comparison of France and Poland.
3. The ceiling: C is 0.2 and cannot be larger at a mean of 80 per cent. W shows 1.
4. An index of zero: the curve crosses the diagonal.

If a prediction was wrong, ask for the reasoning behind it before you explain. Good free trials: find a second table with C = 0.2, or find shares for which E and W are equal (any table with a mean of 50 per cent).

## R practice

The learner works with adults of the US survey NHANES 2009-2012: smoking by income. The objects follow each other: `people` (all rows), `adults` (complete answers), `incomes` (one row per income value), then `mean_smoking`, `GC` and `C`. If R cannot find one, an earlier step has not run yet.

- **Two kinds of weight.** Typical sign: the learner expects `sample_weight` to be negative for poorer people. What helps: one weight says how many people someone stands for, the other says where they stand in the ranking.
- **Ranks that run on.** In the second task, C for men is 1.757 if `by = sex` is missing in the line of the rank. What helps: print the last women and the first men of `groups` and read the column `rank`.
- **The middle is missing.** Without `- share / 2` all indices are too small in size, here -0.199 for women. What helps: a single group with everyone in it. Its rank should be 0.5.
- **Order of the rows.** The step "row-order" shows a property of the default ranking in rineq. What helps: ask which of two people with the same income should have the higher rank.
- **The sign of E.** E is negative here, so a rise from -0.175 to -0.149 means less inequality. What helps: compare sizes first, then the direction.
- **An interval with zero.** The data cannot tell the direction of the change. This is no proof that nothing changed.

Messages of R: `unexpected input` usually points to a blank that is still there, `unexpected end of input` to a bracket that was not closed. `object 'share' not found` means that a column was used outside the brackets of its table.

## Limits

- The package gives no recommendation for one version. It names the views and lets the learner choose. Keep it that way, and offer arguments from both sides.
- Wagstaff 2005, Erreygers 2009 and Wagstaff 2009 are known from their abstracts only. Say so if a question goes into their details.
- Calculating standard errors, decomposition and need adjustment are outside the scope. Answer briefly and name the follow-up topic. The intervals of the practice come from a jackknife in `practice/second_route.R`, which the learner may read.
- NHANES describes the USA in 2009 to 2012. Incomes above five times the poverty line are recorded as one value, so nothing can be said about differences within the richest quarter. Smoking is self-reported.
- The derived values for France and Poland come from published values with two or three digits. The order of the countries is safe, the third decimal is not.
- The report and the study on screening programmes describe patterns at one point in time. They do not show what causes them. The same holds for smoking and income in the practice.
