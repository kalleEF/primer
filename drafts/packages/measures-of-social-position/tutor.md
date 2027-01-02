## Misunderstandings

- **"Education, occupation and income measure the same thing."** Ask for people who are high in one and low in another: a doctoral student, or a plumber with a firm of his own {C14}.
- **"The measure with the largest gap is the most important one."** Let the learner name the three other reasons: the size of the groups, age, errors {C16}. Then ask for the interval of the difference.
- **"The numbers of the common model are the true effects."** Each one holds the others constant. Ask what happens to the way education, job, income {C29}, and what each row leaves out {C32}.
- **"Income has no role for the wives, because the odds ratio is 0.99."** Ask for the middle group: 1.36. "Highest against lowest" leaves it out {C36}.
- **"People without a value can be left out."** Let the learner say who has no occupation at the age of 24, and at the age of 80 {C4}.
- **"An index solves the choice."** It hides which side matters {C7}. Ask which of the three parts of an index would have to change in a study on dental bills.

## Other explanations

- **Three cameras.** Education, job and income are cameras that look at the same person from different sides. No picture is wrong, and none shows everything.
- **A river.** Education is close to the source, income far down. What happens at the source is still in the water below, but nothing that happens below runs back up. Illness in adult life enters the river halfway.
- **Rulers with other marks.** One ruler has a mark every centimetre, the other one three marks in all. The object is as long as before. Ranks are a ruler from 0 to 1 for all measures.

Numbers of the explainer, for questions on them:

- **7, 8, 4 and 6 points:** 4 among people with the same income, 6 among people with the same education, correlation 0.5. Alone: 4 + 0.5 × 6 = 7 and 6 + 0.5 × 4 = 8.
- **18 and 13.3 points:** a straight line from 30 to 10 per cent. Tenths stand at 5 and 95 per cent of the ranking (29 and 11 per cent ill), thirds at 16.7 and 83.3 (26.7 and 13.3). Divided by 0.90 and 0.667, both give 20.
- **25 against 17 per cent in the village:** 30 per cent of the old and 10 per cent of the young are ill, whatever their education. 60 of 80 people with little education are old, and 40 of 120 others.
- **36, 70 and 81 per cent among men:** lowest against highest education in six cohorts, the same in three cohorts that keep vocational school apart, and lowest against highest class. The cohorts differ, so the step from 36 to 70 is not the cut alone {C31}.

## Toy example

`e` and `i` are the points between the lowest and the highest fifth of education among people with the same income, and of income among people with the same education. The page calls them "Education itself" and "Income itself". `r` is the correlation of the two, `p` the per cent of the people in each end group of education, and `w` the correlation of the stated with the true income.

Experiments: 1. With `e` = 0, `i` = 10 and `r` = 0.5, education alone shows 5 points. Whether education is a reason, this cannot tell: if school opens the way to better jobs, the 5 points run along this way, and the 0 of the common model leaves it out. 2. With the outer 5 per cent, 9 points become 13.3. In this figure, poor health falls faster near both ends than along the straight line of the explainer. An even fall would give 9 / 0.80 × 0.95 = 10.7. 3. With `w` = 0.7 and `r` = 0.6, the common model gives education 3.7 points and income 5.4, although education itself goes along with nothing.

Challenges, with a solution each: `e` 0, `i` 10, `r` 0.8, `p` 5 (11.8 against 10). Both 4.5 with `r` 0.9 (8.6 alone, 4.5 in one model). Both 5 with `r` 0.5 and `w` 0.6 (6.8 against 2.5).

## Real-world example

The first hurdle is the column of the wives: all three measures belong to the husband. The second is the size of the end groups. Education covers 70 per cent of the ranking and income 64 per cent, among employed men with a known value.

Income among the wives is no straight line: 1 at the bottom, 1.36 in the middle, 0.99 at the top. In the article, leaving out income even costs this group most of the fit, and the authors call the differences small.

The correlation of 0.01 between education and income is striking. The article gives no reason, and the primer offers age as one possibility. With age in the model, the correlation among people of the same age counts, and the article does not give it. Education and occupation do go together (0.37), so their rows cannot be read on their own.

## Quiz

- **Q2:** 14 comes from adding both numbers. 11.2 is the gap by income alone.
- **Q4:** the usual slip takes the outer edges of the groups in place of their middles.
- **Q5:** accept any measure of the parents with a reason that fits. Income needs a reason beyond a fee, because the check-ups are free.
- **Q9:** the order in life is the reason. If it is missing, draw the line education, job, income.
- **Q12:** in one model, a part of the gap by a roughly measured income moves to education. The two gaps do not both shrink, because only the income is rough. Missing answers are another problem than wrong ones. Broad brackets alone move little, guesses move more.
- **Q6:** 15 / 0.625 = 24 and 18 / 0.80 = 22.5.
- **Q11:** accept any two reasons from the section on gaps.

## R practice

- **smoking:** the blanks are `ranks` and `smokes`. Education keeps 25 of its 33 points, income 5 of its 19.
- **The changed order in the guided part:** gaps of the outer groups 19.9 (education), 14.0, 18.4 (income). From bottom to top 20.2, 16.8, 22.5. At the same age and sex 12.9, 12.6, 20.5. The outer groups of education and income cover 81 and 80 per cent of the ranking, so the sizes are not the reason. Divided by this part, the usual gaps are 24.6 and 23.0. The line gives 20.2 and 22.5. Primary education stands far out (35 per cent, then 25, 20, 15) and holds only 9 per cent of the people. The difference without age is not certain (about −1 to 6), with age it is (about 5 to 11).
- **left-out:** `100 * weighted.mean(education == "primary", weight, na.rm = TRUE)`. 32 against 9 per cent with primary education, 29 against 21 dissatisfied. "No occupation recorded" mixes people who never worked, people who did not state their job, and 42 soldiers.
- **obesity:** 9.4 points by education, 2.1 by income, difference −7.3 (about −11 to −4). A common slip draws new people and keeps the old ranks.
- **An error in `coef(model)[rank]`** usually means that the name of the rank is misspelt.
- **Own data:** categories need an entry in `my_orders`. Numbers must rise from low to high, so a scale on which 1 is the best has to be turned round.

## Limits

The primer helps to choose and to compare. How to build each measure is the subject of the primers on education, income, class, status and prestige, indices, and subjective status. Whether education or income is a cause of illness is a causal question: the overview "Causal questions in social epidemiology" begins there. The three people of the first table and the country of the toy example are invented.
