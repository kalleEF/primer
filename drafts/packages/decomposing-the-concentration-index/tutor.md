## Misunderstandings

- **"The characteristic with the largest coefficient contributes most."** Ask how unequally it is spread. In the first experiment, 30 points contribute nothing.
- **"If we remove the characteristic, the index falls by its contribution."** Go to the second experiment: −0.105 and not −0.08. Ask what happens to the mean.
- **"A small rest shows a good model."** Ask whether income is in the table {C6}.
- **"Education explains 42 per cent of the inequality, so education policy would remove 42 per cent."** Let the learner name what else differs with education. Then ask who would move up in the ranking {C7 C8}.
- **"A negative percentage is an error."** The product of the two ingredients can point against the inequality. Let the learner find the signs of both.
- **"The index of the characteristic is negative, so it makes the inequality larger."** Only if its link with the outcome has the matching sign.
- **"One row of a variable tells something of its own."** In the practice, medium education goes from +3 to −4 per cent if another level is left out. Only the sum stays {C5}.
- **"An index near zero has no parts."** The second challenge shows two parts that cancel each other out.

## Other explanations

- **The weighing.** Two boxes have the same weight. One is large and filled loosely, the other small and dense. Size is the share of the outcome, density the own index.
- **Two questions about each characteristic.** Does it go along with health? Do poorer people have more of it? Only two times yes gives a contribution.
- **With Oaxaca-Blinder.** There, a contribution is the difference between two means times a coefficient. Here, the absolute index takes the place of the difference: it is the difference along the whole line.
- **With covariances.** The outcome is a sum of pieces. Its covariance with the rank is the sum of the covariances of the pieces.

## Toy example

The state holds the shares with low education (`p1` poorest, `p5` richest fifth) and without a job (`n1`, `n5`). `e1` and `e2` are the points of pain that go along with them, and `base` is the pain of everybody. `hidden` is an unmeasured gradient in points per fifth. `income` is 1 if income is in the regression.

Experiments: 1. Strong but even: education contributes 0, the index is −0.047. 2. Jobs for everybody: the index goes from −0.16 to −0.105. For the even spread, set the points of no job back to 20 and both sliders to 12 per cent: −0.08. 3. Hidden gradient: the rest is −0.058 of −0.20 without income, and 0 with income, which then contributes −0.067.

Challenges, with a solution each: education 55 to 16 per cent with 10 points against no job 15 to 2 per cent with 30 points. No job 2 to 22 per cent. Base of 1 point (index −0.229).

If the learner asks why the coefficients change in the third experiment: low education and joblessness go along with the hidden gradient, so without income they take over a piece of it. The coefficients rise from 10 and 20 to 10.8 and 20.9.

## Real-world example

The table was made from the article by adding up the rows of each variable. The authors themselves name single categories, such as the poorest fifth with 31 per cent. If the learner finds other numbers in the article, this is the reason.

The core of the case is the check of the index {C19 C20}. The five shares give −0.16 between the groups, or about −0.165 with the gradient inside them. Divided by 1 − 0.257, this is −0.222, close to the printed −0.224. The contributions, however, are products of the usual kind. The conclusion that two versions were mixed is an inference of the author of the primer. Say so if the learner asks, and mention that the article does not name its version.

A common error is to read the 6 (or 8) per cent for mental health as an effect of treatment. Ask what the coefficient of 0.33 compares: children with and without a prescription, alike in all other characteristics of the model.

For people who doubt that no parent born in Sweden is unimportant: the row says that at the same income, education and family situation, these children finish school as often. It says nothing about unequal chances behind the lower incomes.

## Quiz

- **Q1:** −0.0375 comes from coefficient times index. Ask how many adults are obese.
- **Q2:** 80 compares the two indices and leaves out the share of poor sleep. 2.4 is the contribution times 100, before it is compared with −0.10.
- **Q4:** three signs belong together: the coefficient, the own index, and the index of obesity.
- **Q5:** the answer needs both ingredients. "It has no link" is wrong, since the link is strong.
- **Q8:** the rest is a statement on the model. Ask what income does in the ranking.
- **Q11:** accept every answer that names association and the fixed ranking. Education *may* change incomes: the primer has no source for the size of this effect.

## R practice

- **whole-variable:** the rows are 38.9 and 3.3 with high education left out, 45.8 and −3.6 with low education left out. The sum is 42.2 both times.
- **even-spread:** `absolute_index(people$even) / weighted.mean(people$even, people$weight)` gives −0.104. The mean has stayed at 0.283, and the difference to −0.180 is the contribution of education.
- **smoking:** index −0.085, education −0.063 (75 per cent, about 59 to 104), born abroad +0.029 (−34 per cent). The limits of education are about −0.074 and −0.055 in units of the index and differ a little with every seed. By hand, being born abroad is −0.0941 × 0.207 ÷ 0.212 = −0.092 as share, times −0.313. People born abroad smoke less at the same education and have lower incomes. If they were spread evenly over the incomes, the index would be −0.113. This is no removal: among people born in Spain alone, the index is −0.125, and this number does not follow from the decomposition.
- **Long-term illness** is slightly more frequent among higher incomes here (own index +0.021). In a regression of illness on age and being born abroad, age goes along with 0.013 of it and being born abroad with 0.009.
- **Women and men:** education contributes −0.077 in both groups. The limits of the difference, about −0.017 and 0.019, change a little with every seed. "No clear difference" is right, "no difference" says too much.
- **A rest that is not exactly zero with income in place of the rank:** the relation with income is not a straight line in the rank.

## Limits

The primer covers the usual decomposition with linear regression. It leaves out the decomposition of changes over time and the details of the method with recentred influence functions. For versions of the index for yes/no outcomes, see the primer on the [concentration index](primer:concentration-index): the contributions in per cent are the same for the relative, the absolute and the corrected versions. Causes need other designs. The country in the example is invented.
