## Misunderstandings

- **"Poor health rose in every group, so the country became less healthy."** Let the learner calculate the last row of the first table: 25.0 in both years.
- **"Those who move up drag the high group down, so somebody loses."** Ask who exactly is worse off than before. The average of a group changes because other people are in it.
- **"The gap grows because the low group shrinks."** Ask for the gap with 10 per cent low and 40 per cent high education, and with 40 and 10. It is the same. What counts is the part in between.
- **"With ranks, inequality disappears."** Ask what happened to the lowest tenth of white women in the United States {C28}. With fifths of education, the difference in life expectancy still grew by about three years {C25}.
- **"A rank is the better measure in every case."** Ask what a rank says about a country in which everybody learns more {C11}.
- **"Years are more exact than certificates."** Ask what a repeated class does to the number {C10}. Years are finer, and they assume equal steps. The third task of the practice shows a line that does not fit.
- **"The difference from the bottom to the top is too large, because nobody stands at 0 or 1."** Ask what the 22.5 points of the first example leave out. The number describes the whole row, as if the line went on to both ends. It is an estimate, and it can be compared between years.
- **"ISCED makes countries comparable."** Ask how large the low group is in Portugal and in Lithuania {C7}. The certificates are comparable, and the groups still differ in size.

## Other explanations

- **Three carriages.** The passengers of a train are sorted into three carriages by height. If the border between the first two moves, the average height in both carriages changes, and nobody has grown.
- **A race.** The time of a runner is the certificate, the place is the rank. If everybody runs faster, the times improve and the places stay.
- **From the figure.** The gap between certificates is the difference between two bars. The other number is the difference between the two ends of the line. Bars change if their borders move. The line does not.
- **With the size of the group in between.** On a straight line, the outer bars lie a half plus half of the group in between apart. With 50 per cent in between, this is 0.75 of the row.

- **Where a German certificate belongs.** Low (ISCED 0 to 2): no certificate, Hauptschule or Realschule without training. Medium (3 and 4): dual training, Abitur, schools for nursing. High (5 to 8): Meister, Techniker, kindergarten teachers, bachelor, master, doctorate {C5}.
- **The list of standard years.** Hauptschule 9, Realschule 10, Abitur 13, plus 3 for a training or 5 for a degree. The list is invented, and every study has to print its own.

## Toy example

`low` and `high` are the shares with low and high education in per cent. `bottom` and `top` give poor health at both ends of the row, if nobody had more than low education. `gain` holds the points that each level takes away (at most half of the lower end, so that no share falls below zero), and `two` is 1 for two groups in place of three.

Experiments: 1. Low 40 to 10 and high 10 to 40: both outer groups look 6 points less healthy, and the gap stays at 30. 2. School helps by 6 points per level: the country goes from 31.4 to 28.4, the low group from 45 to 51, bottom to top from 55.1 to 55.9. 3. Two groups: the gap falls from 28 to 20, bottom to top stays at 40.

Challenges, with a solution each: 10 per cent in both outer groups (gap 36). Gain 7, low 10, high 40 (country 25.9, low group 53). Bottom 60, top 10, low 45, high 45 (bottom to top 50, gap 27.5).

In the second experiment, the number from the bottom to the top changes a little. With a gain from school, the averages of the groups no longer lie on one straight line. The people fall in steps from 55 to 3 per cent, and the number follows one line through the three groups.

## Real-world example

The composite index is the average distance to the highest group. Let the learner say why it falls if more people belong to the highest group. With the shares without unknown answers, it can be calculated: for the women in 2011, 0.401 × 4.58 + 0.301 × 1.81 = 2.38 years.

The common error is to ask which of the two numbers is right. Both are, and they answer different questions. From the bottom to the top, the gaps become 8.05 and 9.05 years (men) and 6.0 and 7.0 years (women). The borders alone would raise the gap of the men from 5.19 to 5.4: 8.05 × 0.6705.

The article mentions a Danish study in which inequality still grew with relative classes of education. If the learner thinks that the Belgian trend is an artefact, say that this is open {C11}.

## Quiz

- **Q3:** the place is the middle of a range. If 0.58 comes out, the learner stopped at a border.
- **Q13:** let the learner write down both gaps with and without the missing people. The first one is too small by more than the second.
- **Q4:** 14 points belong to 0.70 of the row. Ask for the whole row.
- **Q6:** a good answer names the smaller group and leaves the campaign open. "The rise is an illusion" goes too far.
- **Q7:** many name only people with too low a group. Ask for somebody with the Abitur who never finished anything after it.
- **Q8:** let the learner write down the ranks: 0.05 and 0.95 against 0.20 and 0.80.
- **Q12:** the average of the group lies at 0.15, because the line is straight.
- **Q17:** 10 against 16 years. If 4.5 comes out, three of the six years are missing.

## R practice

- **The guided result for men:** between certificates 28.6 and 34.3 points. The borders account for about half a point, because the ranks of the outer levels lie 0.855 and 0.871 apart. By hand, bottom to top is 33.5 and 39.4. Through all four levels, it is 35.4 and 36.0. Both are right: primary education lies 2.5 points below its line in the early period and 3 above it in the late one, and it holds only 10 to 14 per cent of the men. Vocational education moves from 0.9 above to 0.9 below, and it holds almost half of them, so it takes back a large part of the rise at the bottom. The two changes differ by 5.2 points (about 0 to 11, or −1 to 11 with 3,000 samples).
- **women:** certificates 6.5 and 19.1 points, 0.16 of the growth from the borders (6.49 ÷ 0.798 × 0.818 − 6.49), bottom to top 12.1 and 20.3. The limits of the change are about 0 and 16 and differ a little with every seed. If both limits are 8.17, the same women were calculated 200 times. If an error speaks of `rank`, the table was made before the ranks were joined. At the tertiary level, smoking fell from 26.9 to 17.5 per cent. With the mixture of short and long schooling of the early period, it would be 18.6, so about 1 of these 9 points comes from other women in the level.
- **lowest-fifth:** 0.083 from primary and 0.117 from vocational education give 49.8 per cent, with an interval from about 44 to 56.
- **years:** −3.44 points per year (−4.0 to −2.8). The misfit is +5.0, +0.8, −4.6 and +2.4 points. If the numbers do not fit, seven men without a value in `school` may still be in the table.
- **The objects:** `poland` (22,932 rows), `sizes`, `men`, `by_level`, `one` (four rows), `ranks` (48 rows), `outer`, `between`, `four`, the functions `add_rank()`, `changes_of()` and `new_sample()`, and `draws`.
- **Own data:** the levels have to stand in `my_levels` in their order, and the periods in `my_periods` in the order of time. If a level is empty in one cohort, the script still runs, because it only uses the levels that occur.

## Limits

The primer treats education as a measure of social position. It does not ask what schools do for health, nor how skills are tested. For intervals in surveys with strata and clusters, the primer on the [slope and relative index of inequality](primer:slope-and-relative-index-of-inequality) goes further. The country of the first table is invented.
