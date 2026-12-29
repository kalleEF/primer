## Misunderstandings

- **"Poor health rose in every group, so the country became less healthy."** Let the learner calculate the last row of the first table: 25.0 in both years.
- **"Those who move up drag the high group down, so somebody loses."** Nobody loses. The average of a group changes because other people are in it.
- **"With ranks, inequality disappears."** Go back to Hendi and colleagues: with fifths of education, the difference still grew by about three years {C25}.
- **"A rank is the better measure in every case."** Ask what a rank says about a country in which everybody learns more {C11}.
- **"Years are more exact than certificates."** They are finer, and they assume equal steps {C10}. Let the learner look at the third task of the practice.
- **"The gap from the bottom to the top is too large, because nobody stands at 0 or 1."** It describes the whole row, as if the line went on to both ends. This is an estimate, and it can be compared between years.
- **"ISCED makes countries comparable."** It makes certificates comparable. The groups still have different sizes {C7}.

## Other explanations

- **Three trains.** Passengers are sorted into three carriages by height. If the border between the first two moves, the average height in both carriages changes, and nobody has grown.
- **A race.** The time of a runner is the certificate, the place is the rank. If everybody runs faster, the times improve and the places stay.
- **From the figure.** The gap between certificates is the difference between two bars. The other number is the difference between the two ends of the line. Bars change if their borders move. The line does not.
- **With the size of the middle group.** On a straight line, the outer bars lie a half plus half of the middle group apart. With 50 per cent in the middle, this is 0.75 of the row.

## Toy example

The state holds the per cent with low and high education (`low`, `high`), the per cent in poor health at both ends of the row (`bottom`, `top`), the points that each level takes away (`gain`), and `two` for two groups in place of three.

Experiments: 1. Low 40 to 10 and high 10 to 40: both outer groups look 4.5 points less healthy, and the gap stays at 22.5. 2. School helps by 6 points per level: the country goes from 31.4 to 28.4, the low group from 42.5 to 47.0, bottom to top from 45.1 to 45.9. 3. Two groups: the gap falls from 21 to 15, bottom to top stays at 30.

Challenges, with a solution each: 10 per cent in both outer groups (gap 27). Gain 10, low 10, high 40 (country 22, low group 48.5). Bottom 60, low 50, high 45 (bottom to top 40, gap 21).

If the learner asks why the number from the bottom to the top changes a little in the second experiment: with a gain from school, the averages of the groups no longer lie on one straight line.

## Real-world example

The composite index is the average distance to the highest group. Let the learner say why it falls if more people belong to the highest group. In 2011, the shares without the unknown answers are 40.1, 30.1 and 29.8 per cent.

The common error is to ask which of the two numbers is right. Both are. The gap looks at two groups, the index at everybody.

The article mentions a Danish study in which inequality still grew with relative classes of education. If the learner thinks that the Belgian trend is an artefact, say that this is open {C11}.

## Quiz

- **Q3 and Q13:** the place is the middle of a range. If 0.58 or 0.70 comes out, the learner stopped at a border.
- **Q4:** 14 points belong to 0.70 of the row. Ask for the whole row.
- **Q6:** a good answer names the smaller group and leaves the campaign open. "The rise is an illusion" goes too far.
- **Q7:** many name only people with too low a group. Ask for somebody with the Abitur who never finished anything after it.
- **Q8:** let the learner write down the middles: 0.05 and 0.95 against 0.20 and 0.80.
- **Q12:** the average of the group lies at 0.15, because the line is straight.

## R practice

- **women:** certificates 6.5 and 19.1 points, bottom to top 12.1 and 20.3. The limits of the change are about 0 and 17 and differ with every seed. If the join returns too few rows, `allow.cartesian = TRUE` or the table `women` is missing.
- **lowest-fifth:** 0.083 from primary and 0.117 from vocational education give 49.8 per cent.
- **years:** −3.44 points per year. The misfit is +5.0, +0.8, −4.6 and +2.4 points. If the numbers do not fit, seven men without a value in `school` may still be in the table.
- **The objects:** `poland` (22,932 rows), `sizes`, `men`, `by_level`, `one` (four rows), `places` (48 rows), the function `changes_of()`, `ids`, `new_sample()`, `draws`.
- **Own data:** the levels have to stand in `my_levels` in their order. If a level is empty in one cohort, the script still runs, because it only uses the levels that occur.

## Limits

The primer treats education as a measure of social position. It does not ask what schools do for health, nor how skills are tested. For intervals in surveys with strata and clusters, the primer on the [slope and relative index of inequality](primer:slope-and-relative-index-of-inequality) goes further. The country of the first table is invented.
