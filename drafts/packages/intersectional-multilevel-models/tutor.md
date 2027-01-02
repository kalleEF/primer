## Misunderstandings

- **"Additive means harmless."** Ask for the sum of the points of the three positions in the toy example: 16 points without any extra part.
- **"A PCV of 90 per cent means that 90 per cent of the people ..."** It is about the variance between strata. Ask what the 40 and the 10 in the example stand for.
- **"No interaction, so intersectionality is wrong."** The theory is about conditions of life and power {C9}. A model tests one outcome on one scale. Ask which conditions two women of the same stratum might share that no survey has asked for.
- **"The model invents values for small groups."** It borrows from people with the same positions. Ask what the learner would guess for a stratum that nobody belongs to.
- **"The distance from the sum is the effect of being in the group."** It describes. Nothing was assigned, and strata differ in much more than their name. Ask in what else young men with low education differ from others.
- **"The coefficient of low education is the gap by education."** It is an average over the strata. In the practice, the gap is 21 points among the youngest and gone among the oldest. Ask for whom the 10 points of the second model are right.
- **"More positions are always better."** Each further one multiplies the strata and thins them out. Ask how many people a stratum holds if ten regions join the practice.

## Other explanations

- **Recipe and dish.** Knowing the taste of tomatoes and of basil, you can guess the taste of both together. Sometimes the dish is more than that. The sum is the guess, and the distance is the surprise.
- **Two maps on top of each other.** One shows where it rains, one where it is windy. Storm damage may follow both maps, or happen only where both meet.
- **Travel by train.** Two delays of ten minutes make twenty. If the first one lets you miss the last connection, they make a night at the station. This is more than the sum.

## Toy example

The state holds three values. `people` is the number of people asked in group X, `mean` their observed average, `spread` the typical distance of the groups from their sums. Fixed: start 20, points 3 (woman), 5 (low education), 8 (low income), standard deviation within groups 20, sum of X 36, average of all sums 28.

Experiments: 1. The smallest group: 200 to 10 people, the estimate of X falls from 50.2 to 40.6, the margin grows from 2.6 to 6.6. 2. One exception: `spread` from 4 to 2, the PCV rises from 60 to 86 per cent, X keeps 10.7 points above its sum. 3. Everything adds up: observed 36, `spread` from 4 to 0, PCV 100 per cent, the gap stays at 16 points.

Challenges, with a solution each: 5 people, average 54, `spread` 10 (distance 10.0, margin 13.1). `spread` 9 (PCV 23). 400 people, average 15, `spread` 8 (X at 15.3, below the 20 points of the group with none).

The bars show variances, so their unit is points squared. The bar of the second model shows what is left.

## Real-world example

Its three critical points come from the author of the primer. So does the reason for the PCV of 78 per cent: the article compares the shares of 14.00 and 3.09 per cent in place of the variances {C17}. The first one is also discussed in the article {C19}. The calculation of the odd intervals {C21} is worth doing step by step: half of the width, then 1.96 times the square root of 43.79, then the standard error with 401 people. If a learner says that the study is worthless, point to what it does well: a clear question, both variances published, small strata named as a limit.

The article speaks of sex/gender and of a history of migration. The primer uses its categories.

## Quiz

- **Q3:** the group with the worst sleep lies below its sum. Learners often expect the opposite.
- **Q5:** the point is that need decides about a programme. Any wording is fine.
- **Q6:** 40.5 means that the 12 people were forgotten.
- **Q8:** the most frequent wrong answer is "they simply add up". Ask for the upper end of the interval.
- **Q9:** it must be named that the groups differ in age and that the disease goes along with age.
- **Q11:** large strata need no pull. MAIHDA would not be wrong, only unnecessary for this question.

## R practice

- **Strata:** 48, from 21 to 1,322 people, median 211.
- **Model 1:** 83.6 between, 1,498 within, VPC 5.3 per cent (3.5 to 8.0). Highest 46.8 (young men, low education, Spain), lowest 4.7 (young women, high education, abroad).
- **Model 2:** men +6.1, low education +10.1, abroad −7.4, 30.1 between, PCV 64 per cent.
- **Distances:** +13.0 (margin 3.7) for young men with low education born in Spain. −8.2 and −7.6 for older men and women with low education born in Spain. Twelve intervals leave out zero.
- **exercise:** VPC 6.6, PCV 93.5.
- **smallest:** 21.6 in the first, 14.4 in the second model, margin 9.0. Sum 10.4, observed 23.8.
- **pair:** PCV 73.8, gaps 21.3 and −1.2 points, change in the model −20.4 (−31.8 to −9.0). Among older women, the gap has turned round (7.7 against 12.9 per cent).
- **without-age:** 12 strata, VPC 2.4, PCV 76.0.
- **Own data:** the script stops with fewer than ten strata, with a position of one category, or if the outcome is no number. It lists strata with fewer than ten people.

## Limits

The primer covers outcomes on a scale and shares in a linear model. Logistic models and the area under the curve are named only. It describes differences between groups and gives no causes. The numbers on back pain, strain, sleep and all other examples without a source are invented.
