## Misunderstandings

- **A strong predictor is a cause.** Ask: "Who would fall less often if we took the walking frames away?" The model tells who is at risk today. What a change would bring needs another study {C2}.
- **A high C statistic means that the risks are right.** Ask what happens to C if all risks are divided by ten. Nothing, because C uses ranks {C4}. The first task under "Your turn" helps: C is 0.94, and the calls do harm {C26}.
- **A line that is flatter than the diagonal means a slope below 1.** Ask on which side of the diagonal the points lie. If all lie on one side, the average is wrong. If they cross it, the spread is. Nobody can read the slope from the steepness, because it compares log odds: 0.87 in the hospital of the explainer, where the line is half as steep as the diagonal {C8}.
- **A predicted risk of 30 per cent was wrong, because the patient stayed healthy.** Ask what the learner expects among 100 patients with this risk. One person cannot show whether a risk is right, a group can {C6}.
- **There is a limit above which C is good.** Ask which C age alone would reach: 0.76 in the practice, against 0.77 for the model. On a ward with similar patients, a good model has a lower C {C5}.
- **A lower C in new people always means overfitting.** Ask for the slope. Far below 1, the model has learnt chance or people react differently. If it is about 1 and the patients resemble each other, there was less to sort {C16}. Experiment 3 helps.
- **A validated model is validated for good.** Ask where and when. Average risks differ between places and change over time {C17 C18}.
- **When may I develop a new model?** If none fits the decision, needs only predictors that are known in time, or sorts well enough, and if there are enough outcomes {C19 C27}. A poor O/E alone is no reason.
- **A random split is the honest test.** Ask what the two halves have in common: hospital, years, staff. In a small study, the development loses people as well {C14}. Q14 helps.
- **A new intercept repairs a model.** Ask: "What can still be wrong when O/E is exactly 1?" It repairs the average. The order stays, and single groups can still be wrong {C19 C32}, such as people in their forties in the practice.
- **Why not simply halve all risks?** Ask what happens to a risk of 60 per cent if O/E is 2. A factor for the odds keeps every risk below 100 per cent.
- **The best threshold is found in the data.** Ask: "How many unneeded calls would you accept for one that is needed?" The answer comes from people who know benefit and harm {C23 C25}.
- **Net benefit shows that the calls work.** Ask: "What would the table look like if a call never helped anybody?" Exactly the same. Whether a call prevents a readmission is a question for a trial.
- **Machine learning needs other rules.** Ask which of the three steps would be superfluous. None {C30}. The more complex a model, the more outcomes it needs {C11}.

## Other explanations

- **Weather forecast.** "Rain with 30 per cent" is well calibrated if it rains on 30 of 100 such days. Whoever announces the yearly average every day is calibrated as well, and useless.
- **Bathroom scales.** Scales that show five kilograms too much still tell who is heavier. Turning the zero back is the new intercept. If heavy people weigh too much and light ones too little, the spring is wrong: the slope.
- **Exchange rate.** The odds of the threshold turn unneeded calls into patients who are reached: at 20 per cent, four calls buy one patient.
- **Old exam papers.** Whoever learns the answers by heart does very well in the old paper and badly in the next one. This is overfitting. The bootstrap is a set of slightly different papers.

## Toy example

At the start, 400, 300, 200 and 100 patients have predicted risks of 5, 10, 25 and 50 per cent. 20, 30, 50 and 50 of them are readmitted, exactly as predicted. C is 0.76, and at 20 per cent, the net benefit is 50.0.

The state holds the patients (`n1` to `n4`), the readmitted ones (`r1` to `r4`), `threshold` in per cent, and `update`: `none`, `average` (new intercept) or `spread` (intercept and slope).

1. A small study: O/E 1.00, slope 0.42, C 0.61, net benefit 8.8. The average hides that the risks are too extreme. A new intercept changes nothing, intercept and slope give 100 calls and 13.8.
2. A new average: C stays at 0.74, the calls fall from 300 to 100, and the net benefit rises from 0.0 to 12.5.
3. Similar patients: C falls to 0.63 with O/E and slope of 1.00.
4. A cheap message: at 4 per cent, the model selects everyone, so both strategies have 114.6.

Further tasks: enter the hospital of the explainer (10, 15, 25 and 25 readmitted) and correct first the average, then the spread. The net benefit is 6.25 both times. Ask why: no group crosses the threshold. Or keep the patients of the start and move the threshold from 25 to 26 per cent: the third group drops out.

Help for the first task under "Your turn": "Where do the readmitted patients have to be, if the model is to sort well? And how many may there be, if 300 calls are to be a waste?" For the second: "What does a model look like that knows the average only?"

## Real-world example

- **What the learner calculates.** 77 of 100 pairs against 75. 191 men above 15 per cent with QRISK2, 206 above 20 per cent with Framingham, with 27 events each {C50}. Five cases × 4 = 20 treatments.
- **A new average for Framingham.** Tempting is to take five points off every risk. Ask what a man with a risk of 3 per cent would then get. A new intercept multiplies all odds by one factor, here 0.71, so 10, 20 and 30 per cent become 7, 15 and 23. Five points less everywhere would also stretch the log odds by a factor of about 1.4. If only the average was wrong, such risks are too extreme.
- **Why the 27 are few.** Half of the patients were observed for less than 5.75 years {C40}. The article calculates the net benefit with a method that allows for it.
- **Where the reading is open to debate.** Treatment during the study may have prevented events, and then every score looks too high. Ask what it means if 78 per cent of the values of a factor that both scores use are imputed. A good answer: the results then rest on the assumption that people without a measurement resemble measured people with the same other data. The authors filled gaps with the help of the outcome {C40}, which a practice does not know. So the study shows how the scores do where the cholesterol is known. Elsewhere, they can do worse. The records (THIN) come from another database than those of QRISK2, but both hold British practices. So this is no test for other countries.
- **What the numbers cannot show.** Whether statins help, and which threshold is right.
- **Why NICE changed the threshold.** Learners often answer "because the score became better". Ask what 10 per cent says about unneeded treatments: nine for one {C23}. The reasons named are effect, safety and price {C42}.

## Quiz

- **Families who moved.** "No doctor yet" and "letter to the old address" follow from the move, so they say how it acts. Ask what could lead both to a move and to a missed appointment.
- **C by hand.** If the tie is lost: "Which of them would you pick, if both have 30 per cent?" A coin decides, so it counts one half.
- **Rural districts.** To the idea of estimating all coefficients again: what can 60 cases tell about 15 of them, and what does the slope of 1.0 say?
- **Net benefit of the examination.** Typical is to forget that the 90 are among the 500. Ask for the false positives first.
- **Melanoma.** If the learner wants to move the threshold: "Who loses if you do that?"
- **The offer with an AUC of 0.86.** If the answer only asks for "more data": which of order, size and use does the company show?

## R practice

The objects follow each other: `old`, `new`, `model`, the columns `risk`, `log_odds` and `corrected` of `new`, the values `brings` of the step "Use", and in the second part `few`, `small_model`, `rotterdam`, `germany` and `rotterdam_model`. If R cannot find one, an earlier step has not run yet.

- **C of 0.57 in the first task.** Outcome and risk have changed places. Below 0.5, high values go along with fewer deaths, for example because 0 and 1 are exchanged.
- **Risks below 0 or above 1.** These are log odds. `type = "response"` asks for risks.
- **The expected deaths are exactly 1,980.** The intercept was estimated for this.
- **Why does the plot leave the diagonal if the slope is 0.95?** All odds are too high by the same factor. This is 0.4 points at a risk of 2 per cent and 5.7 at 50.
- **0.79 after the bootstrap, 0.75 in new people.** Ask how precise a C from 26 deaths can be: 0.76 to 0.94 in the study. In other people of the same survey, it is 0.76, so the later years explain only 0.01.
- **Other numbers in the small study.** `set.seed(42)` has to run directly before the draw. Without it, everybody gets other people.
- **From Rotterdam to Germany.** The model stays as it is, so the German women give their risks and nothing else. 0.83 as O/E means that the women with an unknown outcome are in the expected number. If the learner is disappointed by a test without a surprise: the result is a good one, and its intervals show how much a test with 165 events leaves open. The women were treated between 1978 and 1993, so nobody should use these risks today. An O/E of 0.80 means that the model expects 1 / 0.80 = 1.25 times as many events as occur.
- **Own data.** Part 1 tests a published model, part 2 develops one. You receive neither code nor output of this step. Ask for the text of an error message, never for rows of data. "Fitted probabilities 0 or 1": too many predictors for too few outcomes, or a category without any outcome. A corrected slope far below 0.9 is a result and no error.

## Limits

- Not covered: survival times (QRISK) and competing risks (SCORE2), outcomes with more than two categories, clustered data, how machine learning works, and trials of the use of a model.
- The package gives no advice on treatment. The scores of the example belong to the United Kingdom of their time. For current rules, look for the guideline and say that you did.
- The risks of the practice describe people in the United States around 1990 and 2000, and Dutch and German women who were treated for breast cancer between 1978 and 1993. Nobody should calculate a personal risk with them, above all nobody with breast cancer.
