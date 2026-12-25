## Misunderstandings

- **A strong predictor is a cause.** Ask: "Who would fall less often if we took the walking frames away?" The model tells who is at risk today. What a change would bring needs another study {C2}.
- **A high C statistic means that the risks are right.** Ask what happens to C if all risks are divided by ten. Nothing, because C uses ranks {C4}. What helps: the first task under "Your turn", where C is 0.94 and the calls do harm {C26}.
- **A predicted risk of 30 per cent was wrong, because the patient stayed healthy.** Ask what the learner expects among 100 patients with this risk. One person cannot show whether a risk is right, a group can {C6}.
- **There is a limit above which C is good.** Ask how old the people are. Among people from 30 to 84, age alone sorts many pairs. On a ward with similar patients, a good model has a lower C {C5}.
- **A lower C in new people always means overfitting.** Ask for the slope. If it is far below 1, the model has learnt chance or people react differently. If it is about 1 and the patients resemble each other, there was less to sort {C16}. What helps: experiment 3.
- **A validated model is validated for good.** Ask where and when. Average risks differ between places and change over time {C17 C18}.
- **A random split is the honest test.** Ask what the two halves have in common: hospital, years, staff. In a small study, the split costs people for the development as well {C14}. What helps: Q14.
- **A new intercept repairs a model.** It repairs the average. The order stays, and single groups can still be wrong {C19 C32}. In the practice, people in their forties are such a group.
- **The best threshold is found in the data.** Ask: "How many unneeded calls would you accept for one that is needed?" The answer comes from people who know benefit and harm {C23 C25}.
- **Net benefit shows that the calls work.** It shows whether the right people are called. Whether a call prevents a readmission is a question for a trial.
- **Machine learning needs other rules.** The questions on order, size, use and sample are the same {C30}. Flexible methods usually need more people.

## Other explanations

- **Weather forecast.** "Rain with 30 per cent" is well calibrated if it rains on 30 of 100 such days. Someone who announces the average of the year every day is calibrated as well, and useless, because the forecast never tells one day from another.
- **Bathroom scales.** Scales that show five kilograms too much still tell who is heavier. Turning the zero back is the new intercept. If heavy people weigh too much and light ones too little, the spring is wrong: this is the slope.
- **Old exam papers.** Whoever learns the answers by heart does very well in the old paper and badly in the next one. This is overfitting, and the bootstrap is a set of slightly different papers.
- **Exchange rate.** The odds of the threshold turn unneeded calls into the currency of patients who are reached. At 20 per cent, four calls buy one patient.
- **C as a game.** Draw one patient who came back and one who did not. How often does the model point at the right one?

## Toy example

At the start, 400, 300, 200 and 100 patients have predicted risks of 5, 10, 25 and 50 per cent. 20, 30, 50 and 50 of them are readmitted, exactly as predicted. C is 0.76, and at 20 per cent, the net benefit is 50.0.

The state holds the patients (`n1` to `n4`), the readmitted ones (`r1` to `r4`), `threshold` in per cent, and `update`: `none`, `average` (new intercept) or `spread` (intercept and slope).

1. A small study: O/E 1.00, slope 0.42, C 0.61, net benefit 8.8. The average hides that the risks are too extreme.
2. A new average: C stays at 0.74, the calls fall from 300 to 100, and the net benefit rises from 0.0 to 12.5.
3. Similar patients: C falls to 0.63 with O/E and slope of 1.00.
4. A cheap message: at 4 per cent, the model selects everyone, so both strategies have 114.6.

Further tasks: enter the hospital of the explainer (10, 15, 25 and 25 readmitted) and correct first the average, then the spread. The net benefit is 6.25 both times. Ask why: no group crosses the threshold. Or keep the patients of the start and move the threshold from 25 to 26 per cent: the third group is no longer called. This is why curves from few groups have steps.

If the learner is stuck in the first task under "Your turn": "Where do the readmitted patients have to be, if the model is to sort well? And how many may there be, if 300 calls are to be a waste?" In the second: "What does a model look like that knows the average only?"

## Real-world example

- **What the learner calculates.** 77 of 100 pairs against 75. 191 men above 15 per cent with QRISK2, 206 above 20 per cent with Framingham, with 27 events each {C50}. Five cases × 4 = 20 unneeded treatments.
- **Why the 27 are few.** Half of the patients were observed for less than 5.75 years {C40}, so this is no ten-year risk. The article calculates the net benefit with a method that allows for it. Do not work it out from the table.
- **Where the reading is open to debate.** Treatment during the study may have prevented events, and then every score looks too high. The authors developed neither score. Their records (THIN) come from another database than the one in which QRISK2 was developed, and both hold British practices. So this is a test in other patients, and no test in another country.
- **What the numbers cannot show.** Whether statins help, and which threshold is right. These need trials, prices and a judgement.
- **Why NICE changed the threshold.** Learners often answer "because the score became better". Ask what a threshold of 10 per cent says about unneeded treatments: nine for one {C23}. The reasons named are effect, safety and price {C42}.

## Quiz

- **Families who moved.** Often the answer only says "correlation is not causation". Ask for one reason why families who have moved miss an appointment, and for what the office can do with the list.
- **C by hand.** If the tie is lost: "Which of them would you pick, if both have 30 per cent?" A coin decides, so it counts one half.
- **Rural districts.** Someone may suggest estimating all coefficients again. Ask what 900 people can tell about each of them, and what the slope of 1.0 says. An answer that also asks whether fewer rural people need care or fewer get it goes beyond the model answer.
- **Net benefit of the examination.** Typical is to forget that the 90 are among the 500. Ask for the false positives first.
- **Melanoma.** If the learner wants to move the threshold: "Who loses if you do that?"
- **The offer with an AUC of 0.86.** If the answer only asks for "more data": which of order, size and use does the company show?

## R practice

The objects follow each other: `old`, `new`, `model`, then the columns `risk`, `log_odds` and `corrected` of `new`. If R cannot find one, an earlier step has not run yet.

- **C below 0.5.** Outcome and risk have changed places, or the sign of a variable is turned round.
- **Risks below 0 or above 1.** These are log odds. `type = "response"` asks for risks.
- **C did not change after the new intercept.** This is right. Ask why.
- **The expected deaths are exactly 1,980.** The intercept was estimated so that both sums agree. This proves nothing about single groups.
- **A slope of 1.** The model was judged in its own data, where the slope of a logistic model is always 1.
- **Other numbers in the small study.** `set.seed(42)` has to run directly before the draw. Without it, everybody gets other people.
- **Own data.** You receive neither code nor output of this step. Ask for the text of an error message, never for rows of data. `factor ... has new levels` or `contrasts`: a rare category was not drawn, so combine it with another one. A warning about fitted probabilities of 0 or 1: too many predictors for too few outcomes, or one category without any outcome. A corrected slope far below 0.9 is a result and no error.

## Limits

- Not covered: survival times and competing risks (QRISK is such a model), outcomes with more than two categories, clustered data, how machine learning works, and trials of the use of a model.
- The package gives no advice on treatment, and the scores of the example belong to the United Kingdom of their time. For current rules, look for the guideline and say that you did.
- The risks of the practice describe people in the United States around 1990 and 2000. Nobody should calculate a personal risk with them.
- The open points of the package name the texts that were read in part.
