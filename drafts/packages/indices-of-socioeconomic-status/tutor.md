## Misunderstandings

- **"The same score means the same position."** Go back to Anna and Ben. Ask what they could buy, and what they know about health.
- **"An index is better because it uses more information."** It uses more questions and then forces them into one number. For a single outcome, a part can show more. The practice shows this twice.
- **"The points are natural."** Somebody chose them. Ask what 4 points of income would have to do for health to make up for 4 points of education. In the German index, the points for education follow earnings {C2}, those for occupation follow ISEI {C3}, and those for income follow the ranks of the incomes {C4}.
- **"A flat index means no inequality."** Go to the second experiment of the toy example and ask for the shares in the two corners. Two gradients in opposite directions cancel out in the sum.
- **"The makers of the index and its critics contradict each other."** Less than it seems. Ask for which question each of them speaks. Lampert and colleagues recommend the parts for reasons and target groups themselves {C11}.
- **"If 88 per cent have an index, the rest does not matter."** It depends on who they are. Ask what would happen if all twelve missing per cent smoked. Compare them with the others in the outcome and in education.
- **"The part with the steepest gradient is the cause."** It goes along with the outcome most closely. Ask what else people with a high income have. Parts borrow gradients from each other, as the third challenge shows.

## Other explanations

- **A decathlon.** Two athletes have the same number of points. One runs fast, the other throws far. For the relay team, the sum is of little use.
- **A school report.** An average mark of 2.5 can come from even marks or from a 1 in music and a 4 in mathematics. Parents ask for the single marks.
- **An exchange office.** The points are the exchange rate between education, work and money. Somebody has fixed the rate, and with another one, people change their place.

Numbers of the explainer, for questions on them:

- **11.9 points twice:** Anna 7.0 + 2.4 + 2.5, Ben 3.0 + 2.4 + 6.5.
- **Mara:** 3.6 + 3.6 + 4.0 = 11.2, and 9.4 with the 1.8 points of her partner.
- **40, 30 and 20 per cent in the town:** the 30 is the average of 100 people with little education and high income (40 per cent smoke) and 100 with much education and low income (20 per cent).
- **From 20 to 17 points:** 120 of 600 people with much education smoke. Without the 100 people who give no income (5 of them smoke), 115 of 500 smoke, or 23 per cent, against 40 per cent of those with little education.

## Toy example

The state holds three values. `edu` tells how many points more frequent the outcome is with each step less education, among people with the same income, and `inc` the same for income. `close` tells how closely both parts go together, in per cent.

Experiments: 1. Another outcome: from education only to income only, the gradient along the index stays at −6.8. The ones along education and income change places (−8.2 and −3.3). 2. No gradient?: with 8 and −8 points, the index shows 0.0, education −3.9 and income +3.9. The groups run from 14 to 46 per cent. 3. Closer together: at 90 per cent, the index has −8.0 and education −8.2.

Challenges, with a solution each: 10 points for both parts and 20 per cent closeness (index −12.6, both parts −9.8). 10 and −6 points (46 and 14 per cent at 4 points). 11 and 0 points with 70 per cent closeness (income −6.3).

A learner may ask why income has a gradient of −3.3 in the first town although it plays no role. People with a higher income have more education there. This is the point of the third challenge.

## Real-world example

The puzzle is the comparison of measures with different numbers of free values. The rule 1 ÷ (n − 1) for each free number is an average for measures without any link. It is an approximation, and the calculation is by the author of the primer {C19}. An adjusted R² corrects for the same thing.

The text and the table of the article exchange two values (0.02 and 0.01) {C20}. The reason is not known. The authors were not asked.

If a learner asks for a better design, name three things: more people with little education and with manual work, an interval for the differences between the measures, and the income of the household.

## Quiz

- **Q2:** the exchange is point against point, so the difference in one part has to be made up by the others.
- **Q5:** let the learner write down both groups of people with their numbers before dividing.
- **Q7:** a good answer names the mixture in the middle group and asks for the table by the parts.
- **Q9:** the answer needs both: who is missing, and what this does to the gradient.
- **Q11:** other groups, other people and chance are three separate reasons.

## R practice

- **Points for education:** 1, 2.24, 3.79 and 7.00, from average incomes of 1,247, 1,537, 1,900 and 2,653 zloty.
- **Who has an index:** 12,623 of 14,331 people (88 per cent). 582 have no job code, 1,173 no income, 47 lack both.
- **Groups:** smokers 42.2, 29.2 and 15.3 per cent, dissatisfied with health 30.1, 19.3 and 12.8.
- **Same score (10 to 12 points):** even profiles 25.9 and 14.8 per cent, more education 15.0 and 24.7, more income 32.5 and 15.6. The second group has 201 people. Men are 49, 34 and 66 per cent. At the same age and sex, the differences from the even profile are −9.1 and +4.5 points for smoking, +11.0 and −0.8 for health. More income minus more education: 13.6 points (5.9 to 20.5) for smoking and −11.8 (−20.8 to −3.3) for health.
- **Gradients:** smoking −8.73 (index), −9.50 (education), −6.91, −5.26. Health −4.49, −3.10, −2.43, −5.45 (income). In the primer on status and prestige, the same survey gives −2.22 for health along ISEI. The difference comes from the people without an income, who are missing here. With all three parts in one model, education keeps −8.3 for smoking and the other two have −0.7 and −1.4. For health, income keeps −5.3, and the other two have −1.1 and +0.7.
- **weights:** −9.22 and −4.19. Education twice brings the index closer to education. The change for smoking is −0.5 points (about −0.6 to −0.3).
- **no-income:** 24.4 per cent of people without an income smoke, against 28.8, a difference of −4.4 points (about −8 to −0.5). Along education, −9.08 for everybody and −9.54 with an index, a difference of −0.5 (about −0.9 to −0.1).
- **fill-in:** −8.54, limits of the difference about −0.1 and 0.5. Zero points in place of the average give −8.04, because an empty income is then treated like the lowest one.
- **Own data:** the most common stop is a level of education without points in `my_points`.

## Limits

The primer explains one national index in detail. Principal components as a way to weights are the topic of the primer on [area deprivation](primer:area-deprivation). It does not say which part causes an outcome. Methods for missing data are only named. The town of the toy example and all numbers without a source are invented.
