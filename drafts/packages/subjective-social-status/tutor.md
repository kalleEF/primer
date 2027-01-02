## Misunderstandings

- **"The ladder measures income in a cheaper way."** It correlates with income at 0.45 in Germany {C5}. Ask which rung a student with rich parents and a pensioner with a paid-off house would choose, both on 1,000 euros. People think of other things as well {C7}, and a part is noise {C9}.
- **"What is left is the effect of feeling low."** Go through the four readings one by one, and ask what each would predict. The name of a variable is no evidence.
- **"Mood in the model solves the problem."** Ask what the table would look like if the low place came first and the low mood after it. In the two towns of the section on mood, the numbers are the same, and only the order of events differs.
- **"The experiment shows that mood plays no role."** It shows that a short sad memory hardly moves the rung {C16}. Ask how long such a mood lasts, and how long a depression does. A lasting low mood was not assigned by chance.
- **"A low correlation between two years proves a bad question."** Ask what can happen in the life of a person within two years. Two answers cannot separate noise from a true change {C11}. The answers after one or two weeks are the clearer test {C9}.
- **"Präg and Nobles contradict each other."** Ask which numbers they disagree on. Both find a link beside the objective measures. They differ in how far they go in naming a direction {C19} {C20}.
- **"Rung 6 is the middle."** Ask how many rungs lie below 6 and how many above it. On a scale from 1 to 10, the middle lies at 5.5. Many people choose a rung just above it.

## Other explanations

- **A thermometer in the hall.** It shows whether the heating works in the other rooms. If the remainder is only a summary, the ladder is such a thermometer. Holding a match under it warms no room.
- **Two letters by the same hand.** Two answers of the same person share a handwriting. If both are gloomy, this can be the writer and not the subject.
- **Two witnesses who have talked to each other.** They agree more than two who have never met. A rating of status and a rating of health have talked to each other. A diagnosis has not.

Numbers of the explainer, for questions on them:

- **16 and 6 points in the town:** 290 of 1,000 people on the lower rungs are in fair or poor health, and 130 of 1,000 on the upper ones. Within each level of education, the gap is 6 points (34 − 28 and 14 − 8).
- **34 and 16 per cent with mood:** on the lower rungs stand 40 people in a low and 10 in a good mood (16 + 1 of 50 in fair or poor health), on the upper ones 10 and 40 (4 + 4 of 50).
- **0.20 in the formula:** (0.30 − 0.50 × 0.30) ÷ (1 − 0.25).

## Toy example

The state holds four values. `rung` and `health` are the correlations of mood with the two answers, in per cent. `caught` is the part of the position that the study knows, in per cent. `first` is 0 if mood comes before the rung and 1 if the rung comes before mood. It changes only the arrow.

Experiments: 1. A blood test: health from 50 to 0, the gradient beside the measures falls from 3.2 to 0.9 points per rung. 2. Ask for everything: known part from 64 to 100 per cent, from 3.2 to 2.7, and beside mood from 1.1 to 0.0. 3. Turn the arrow: 4.0, 3.2 and 1.1 before and after.

Challenges, with a solution each: mood 40 with the rung, 0 with health, 100 per cent known (nothing left). 12 per cent known (97 per cent left), or 70 and 70 for mood. Mood 60 with the rung, 0 with health, 40 per cent known (1.3 beside the measures, 2.2 beside mood too).

A learner may ask why the last gradient does not fall to zero at the start. The study knows only 64 per cent of the position, and the rung knows something about the rest.

## Real-world example

The special point is that the outcome is mood itself. The authors say openly that their result may be too large {C29}. If a learner calls the study bad, point to what it does well: a sample of the whole population, three objective measures, and clear words about its limits.

The comparison of men and women is a calculation by the author of the primer {C32}. In the text of the article, the indirect link for women stands without a minus sign (0.06), while the others have one. It looks like a slip, and the authors were not asked.

## Quiz

- **Q1:** the point is the group of comparison. Income of the towns is a distraction.
- **Q3:** let the learner write the four groups as a table with numbers of people first.
- **Q4:** a test has to be able to fail. Ask which other variables would be equally useless.
- **Q6:** the full answer needs the order of events, the consequence for single surveys, and "not excluded".
- **Q7:** the same steps as in the explainer with other numbers. 24 and 16 per cent.
- **Q9:** any three gaps with a reason count, if question, scale and model are covered.

## R practice

- **Rungs:** 37 per cent stand on rung 6. Fair or poor health falls from 66 per cent on rung 1 to 16 on rung 8 and is 27 on rung 10.
- **Overlap:** correlations 0.21 (school), 0.21 (prestige) and 0.27 (logarithm of income), R² 0.09.
- **Gradients:** alone −8.0 (−9.4 to −6.6), beside −4.6 (−6.0 to −3.2). In the same model, school −4.8, job −1.0, income −8.1. The change is 3.4 points (2.8 to 4.0), and 57 per cent are left (47 to 68). If a learner wonders why the interval of the change is so narrow: both gradients come from the same people and move together.
- **New samples as weights:** a cluster that is drawn twice gets twice its weight, one that is not drawn gets zero. Some areas have a single cluster. `survey` handles them by the option that was set before.
- **top-rung:** −10.7 and −6.2 without rung 10. Whoever standardises again gets −9.5 and −5.5, because the spread of the rungs is smaller without the top.
- **mood:** −4.6 falls to −3.4, a change of 1.2 points (0.8 to 1.6), and 74 per cent are left (63 to 85).
- **other-outcome:** 1,489 people in work. Rating −3.0, diagnosis −0.5, difference −2.4 (−5.8 to 0.9).
- **twice:** correlation 0.39 (0.32 to 0.45), 34 per cent on the same rung, 16.5 per cent moved by three or more. Of 55 people who marked the top in 2018, 13 were in the lower half in 2020.
- **Own data:** the most common slip is the direction. If schooling falls from the bottom to the top in the table of both ends, `my_top` is wrong.

## Limits

The primer describes a link and its readings. It does not estimate an effect of the ladder on health. How stress works in the body stands in the primer on [allostatic load](primer:allostatic-load). The data of the practice come from the United States and use the top-bottom question. The town of the toy example and all numbers without a source are invented.
