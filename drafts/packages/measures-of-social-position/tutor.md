## Misunderstandings

- **"Education, occupation and income measure the same thing."** Ask for people who are high in one and low in another: a doctoral student, or a plumber with a firm of his own {C14}.
- **"The measure with the largest gap is the most important one."** Let the learner name the three other reasons: the size of the groups, age, errors {C16}. Then ask for the interval of the difference.
- **"The numbers of the common model are the true effects."** Each one holds the others constant. Ask what happens to the way education, job, income {C2}.
- **"Income has no role for the wives, because the odds ratio is 0.99."** Ask for the middle group: 1.36. "Highest against lowest" leaves it out {C36}.
- **"People without a value can be left out."** Let the learner say who has no occupation at the age of 24, and at the age of 80 {C4}.
- **"An index solves the choice."** It hides which side matters {C7}. Ask which of the three parts of an index would have to change in a study on dental bills.

## Other explanations

- **Three cameras.** Education, job and income are cameras that look at the same person from different sides. No picture is wrong, and none shows everything.
- **A river.** Education is close to the source, income far down. What happens at the source is still in the water below, but nothing that happens below runs back up. Illness in adult life enters the river halfway.
- **Rulers with other marks.** One ruler has a mark every centimetre, the other one three marks in all. The object is as long as before. Ranks are a ruler from 0 to 1 for all measures.
- **Two lamps in one room.** Each lamp lights a part that the other one lights as well. Switch one off, and the room gets darker only where the other does not reach. That is the number of a common model.

## Toy example

`e` and `i` are the points that education itself and income itself go along with, between the lowest and the highest fifth. `r` is the correlation of the two, `p` the share of people in each end group of education, and `w` the correlation of the stated with the true income.

Experiments: 1. With `e` = 0, `i` = 10 and `r` = 0.5, education alone shows 5 points. 2. With the outer 5 per cent, 9 points become 13.3. In this figure, poor health falls faster near both ends than along the straight line of the explainer. An even fall would give 9 / 0.80 × 0.95 = 10.7. 3. With `w` = 0.7 and `r` = 0.6, the common model gives education 3.7 points and income 5.4, although education itself goes along with nothing.

Challenges, with a solution each: `e` 0, `i` 10, `r` 0.8, `p` 0.05 (11.8 against 10). Both 4.5 with `r` 0.9 (8.6 alone, 4.5 in one model). Both 5 with `r` 0.5 and `w` 0.6 (6.8 against 2.5).

## Real-world example

The first hurdle is the column of the wives: all three measures belong to the husband. The second is the size of the end groups. Education covers 70 per cent of the ranking and income 64 per cent, among employed men with a known value.

Income among the wives is no straight line: 1 at the bottom, 1.36 in the middle, 0.99 at the top. In the article, leaving out income even costs this group most of the fit, and the authors call the differences small.

The correlation of 0.01 between education and income is striking. The article gives no reason, and the primer offers age as one possibility. Education and occupation do go together (0.37), so their rows cannot be read on their own.

## Quiz

- **Q2:** 14 comes from adding both numbers. 11.2 is the gap by income alone.
- **Q4:** the usual slip takes the outer edges of the groups in place of their middles.
- **Q5:** accept any measure of the parents with a reason that fits. Income needs a reason beyond a fee, because the check-ups are free.
- **Q9:** the order in life is the key. If it is missing, draw the line education, job, income.
- **Q6:** 15 / 0.625 = 24 and 18 / 0.80 = 22.5.
- **Q11:** accept any two reasons from the section on gaps.

## R practice

- **smoking:** the blanks are `ranks` and `smokes`. Education keeps 25 of its 33 points, income 5 of its 19.
- **The changed order in the guided part:** gaps of the outer groups 19.9 (education), 14.0, 18.5 (income). From bottom to top 20.2, 16.8, 22.5. At the same age and sex 12.9, 12.6, 20.6. The outer groups of education and income cover 81 and 80 per cent of the ranking, so the sizes are not the reason. Primary education stands far out (35 per cent, then 25, 20, 15) and holds only 9 per cent of the people. The difference without age is not certain (−1.4 to 5.7), with age it is (4.2 to 11.0).
- **left-out:** `100 * weighted.mean(education == "primary", weight, na.rm = TRUE)`. 32 against 9 per cent with primary education, 29 against 21 dissatisfied.
- **obesity:** 9.4 points by education, 2.1 by income, difference −7.3 (about −11 to −4). A common slip draws new people and keeps the old ranks.
- **An error in `coef(model)[rank]`** usually means that the name of the rank is misspelt.
- **Own data:** categories need an entry in `my_orders`. Numbers must rise from low to high, so a scale on which 1 is the best has to be turned round.

## Limits

The primer helps to choose and to compare. How to build each measure is the subject of the primers on education, income, class, status and prestige, indices, and subjective status. Whether education or income is a cause of illness is a causal question: the overview "Causal questions in social epidemiology" begins there. The three people of the first table and the country of the toy example are invented.
