## Who gets a call? {#question}

After discharge from hospital, some patients are back within 30 days. A nurse could prevent some of these readmissions with a phone call, but there is no time to call everyone. A university hospital has published a model that gives each patient a risk of readmission. Your hospital wants to use it. Both have tried it on 1,000 patients of last year, when nobody was called (invented numbers):

| Predicted risk | Patients | Expected readmissions | University hospital: readmitted | Your hospital: readmitted |
| --: | --: | --: | --: | --: |
| 5% | 400 | 20 | 20 | 10 |
| 10% | 300 | 30 | 30 | 15 |
| 25% | 200 | 50 | 50 | 25 |
| 50% | 100 | 50 | 50 | 25 |
| All | 1,000 | 150 | 150 | 75 |

"The model tells high from low risk almost as well as in the university hospital," says your director. "Let us call everybody with a risk of 20 per cent or more." Would you agree? Note your answer.

## Why predict a risk for each person? {#motivation}

Health care has to choose all the time. Who gets an appointment first? Who needs a further test? For whom does a drug bring more benefit than harm? It helps to know how likely an illness or a complication is for this person. [In England, for example, official guidance recommends calculating the ten-year risk of cardiovascular disease, such as a heart attack or a stroke, with a formula, and offering a statin from a risk of 10 per cent.]{C43}

The first idea is often a rule, such as calling everybody over 75. It is easy to use, and it misses the 50-year-old with three admissions in the last year. A clinical prediction model combines several such characteristics and gives each person a risk.

There is no lack of models. [In the first twelve months of the pandemic, at least 731 studies on models for COVID-19 appeared.]{C61} Good ones are harder to find: [a review of 363 models for cardiovascular disease found the usefulness of most of them unclear, partly because they had not been tested in other people.]{C62} So the question is often whether a model that somebody hands you can be trusted, as with your director.

You can examine this yourself. The table above is all you need, and at the end, you compare the result with your note.

## What a prediction model is for {#purpose}

:::skip
Skip this section if you can say why a predictor does not have to be a cause, and name the three steps in which a model is judged.
:::

Before we judge the model, we have to know which question it answers and which it does not. [A clinical prediction model combines several characteristics of a person, the predictors, into the probability of an outcome. The outcome can be present now (a diagnosis) or lie in the future (a prognosis).]{C1}

Its question is: "How likely is this for this person?" Research on causes, the subject of the primer on [g-computation](primer:g-computation), asks: "What would happen if we changed something?" [A predictor does not have to be a cause, so its coefficient does not tell what a change would bring.]{C2} In the model of the university hospital, ten medicines at discharge raise the predicted risk. The reason may be the illnesses, the medicines, or both. Whether fewer medicines would help, the model cannot tell. [The two questions are often mixed up: in 46 of 180 articles from leading medical journals.]{C3}

:::formal From predictors to a risk (optional, 2 minutes)
Many models use logistic regression. It adds up the predictors $x_1, x_2, \dots$ with their coefficients:

$$\ln\frac{p}{1-p} = b_0 + b_1 x_1 + b_2 x_2 + \dots$$

On the left stand the log odds: $p$ is the risk, and $p/(1-p)$ are its odds. The number $b_0$ is the intercept. With $L$ for the sum on the right, the risk is $p = 1 / (1 + e^{-L})$.

An invented example: $b_0 = -4$, 0.5 for each admission in the last year, and 1 for living alone. A patient with two admissions who lives alone has $L = -4 + 1 + 1 = -2$ and a risk of $1/(1 + e^{2}) = 0.12$.
:::

:::check
In a model for falls in nursing homes, a walking frame raises the predicted risk. A manager wants to take the frames away. What do you answer?

+++

The frame shows who walks unsteadily, and therefore it helps to predict. What happens without frames is a question about causes, and the model does not answer it.
:::

A model is judged in three steps: does it put people into the right **order**, do its risks have the right **size**, and does its **use** lead to better decisions?

## Order: discrimination {#order}

:::skip
Skip this section if you can calculate a C statistic for two people with the outcome and three without it, and say why no fixed value makes C good.
:::

The first step is the one that your director has looked at: does the model put people in the right order? [The C statistic is the probability that a randomly chosen person with the outcome has a higher predicted risk than a randomly chosen person without it. The value 0.5 is as good as chance, 1 is a perfect order. For yes/no outcomes, it equals the AUC, the area under the ROC curve.]{C4} To draw this curve, choose a limit and count every risk above it as high. For each limit, it shows how many of the people with the outcome have a high risk, and how many of the others.

:::check
Two of five patients were readmitted, with predicted risks of 50 and 25 per cent. The three others had 25, 10 and 5 per cent. Compare each of the two with each of the three, and calculate C. A tie counts one half.

+++

There are six pairs:

- 50 is higher than 25, 10 and 5: three pairs in the right order.
- 25 equals 25: a tie counts one half. It is higher than 10 and 5: two more.

C = (3 + 0.5 + 2) / 6 = 0.92.
:::

In the university hospital, C is 0.76, in yours 0.74. The director is right about the order. How good is 0.74? [No fixed limit makes a C statistic good. It depends on the outcome and on how different the patients are: the more alike, the harder it is to sort them.]{C5}

C uses ranks only. If you divide all risks by ten, C stays the same.

## Size: calibration {#size}

:::skip
Skip this section if you can read a calibration plot, and say what O/E = 0.5 and a calibration slope of 0.7 mean.
:::

The nurse is to call from a risk of 20 per cent, so the size of the risks matters as well as their order. [A model is well calibrated if predicted and observed risks agree: of 100 people with a predicted risk of 10 per cent, about 10 get the outcome.]{C6} A calibration plot shows this for all risks. The points of the university hospital lie on the diagonal, where both agree. Yours do not:

![Two calibration plots, predicted risk on the horizontal axis and observed share on the vertical axis. Left, your hospital: for predicted risks of 5, 10, 25 and 50 per cent, 2.5, 5, 12.5 and 25 per cent were observed. All points lie below the diagonal. O/E is 0.50 and the slope 0.87. Right, another model: 8, 12, 22.5 and 37 per cent were observed. The points cross the diagonal. O/E is 1.00 and the slope 0.65.](figures/calibration.svg)

**Is the average right?** On the left, all points lie on one side of the diagonal, so all risks are too high. [Divide the observed number of outcomes by the expected one, the sum of all predicted risks (O/E). Below 1, the model predicts too much risk.]{C7} Here, 75 / 150 = 0.5: the model expects twice as many as there are.

**Is the spread right?** On the right, the points cross the diagonal: low risks are too low, high ones too high, and the average is right. [The calibration slope measures the spread. It is right at 1. Below 1, the risks are too extreme. It comes from a logistic regression of the outcome on the log odds of the predicted risk,]{C8} so you cannot read it from the steepness of the line. In your hospital, the line is half as steep as the diagonal, and the slope is 0.87.

Report both: [a model for death after a heart attack had an O/E of 1.01 and a slope of 0.72.]{C9}

:::check
A model predicts a risk of 12 per cent on average, and 12 per cent of the people get the outcome. Its slope is 0.6. What do you expect among people with a predicted risk of 40 per cent?

+++

Fewer than 40 per cent get the outcome. The model is right on average and too extreme: high risks are too high and low ones too low.
:::

## Why models disappoint in new people {#new}

:::skip
Skip this section if you can explain optimism and the bootstrap, and say when a new intercept, a new slope or a new model is needed.
:::

Your hospital is no exception: [many models do worse in new patients than in the data from which they came.]{C16} One reason is quickly told: [predictors or outcomes can be measured in another way than in the study, for example with other devices.]{C63} Two others need more room.

**The model has learnt chance.** [A model that is too complex for the number of outcomes also learns chance patterns in its data (overfitting). In new people, it sorts less well, and its risks are too extreme.]{C11} So [its performance in its own data is usually too good, above all in small studies.]{C12} [A random split into one part for the development and one for the test is advised against: in small studies, both are too small.]{C14} The bootstrap uses all data:

1. [Draw a sample from the data, with replacement, and repeat the whole development in it.]{C13}
2. [Measure this new model twice: in its own sample and in the original data.]{C13}
3. [Repeat this many times. The average difference is the optimism. Subtract it from the performance of your model in the original data.]{C13}

This works because a sample stands to your data as your data stand to the population. With invented numbers: your model has a C of 0.82. In 200 repetitions, new models reach 0.86 on average in their own samples and 0.77 in the original data. The optimism is 0.09, the corrected C 0.73.

To prevent overfitting, plan the size of the study. [The old rule of ten outcomes per variable is too simple]{C21}, and the box shows a better one.

:::formal How many people does a new model need? (optional, 2 minutes)
[Riley and colleagues start from the number of parameters $k$ of all candidate predictors, the share of variation that it will probably explain ($R^2$ after Cox and Snell), and the shrinkage $S$ that you accept. With the usual value of 0.9, the coefficients have to be reduced by 10 per cent to fit new people.]{C20}

$$n = \frac{k}{(S - 1)\,\ln(1 - R^2 / S)}$$

For 20 parameters and $R^2 = 0.1$: $n = 20 / (-0.1 \times \ln(1 - 0.111)) = 20 / 0.01178 = 1{,}698$ people. [This is one of four criteria, and the largest number counts. The R package pmsampsize calculates three of them. For the fourth, the mean error of the risks, the authors name a web tool.]{C20}
:::

:::check
"Our model reaches a C of 0.85 in the 300 patients from whom it was developed." What do you ask?

+++

How many of them had the outcome, and for how many predictors? What is C after the correction for optimism, and in other patients? Are the risks right?
:::

**The people are different.** [External validation applies the finished model to other people: from later years, other places or settings.]{C15} [For 104 models of cardiovascular disease, the median C fell from 0.76 to 0.64, about a third of it because patients were more alike.]{C16} [The size of the risks changes as well, because university hospitals treat other patients than regional ones, and treatment improves.]{C17} [EuroSCORE, a model for deaths after heart surgery, kept its C between 2001 and 2011. Patients became older, so their average predicted risk rose from 5.6 to 7.6 per cent. Observed mortality fell from 4.1 to 2.8.]{C18}

**What helps.** Update the model before you think of a new one:

| What you find in your people | What you can do |
| :-- | :-- |
| The average is wrong | [Replace the intercept]{C19} |
| The spread is wrong | [Multiply the coefficients by the slope]{C19}, and replace the intercept |
| The order is much worse, although your people differ as much as those of the study | [With enough outcomes, estimate the coefficients again, or add predictors]{C19} |
| There is no model for your decision, or the existing ones need what you do not know yet | [Develop a new one]{C27} |

Your hospital needs a new intercept. A regression that estimates only this number finds one factor for all odds, here 0.4123. A risk of 25 per cent has odds of 1/3. Times 0.4123, this is 0.1374, and 0.1374 / 1.1374 gives a risk of 12.1 per cent. In all, 5, 10, 25 and 50 per cent become 2.1, 4.4, 12.1 and 29.2, close to the observed 2.5, 5, 12.5 and 25.

:::formal Why not simply halve all risks? (optional, 1 minute)
Halving means multiplying every risk by O/E, here 0.5. This fits, because the numbers were invented that way. In general, it is no safe rule: with an O/E of 2, multiplying would turn a risk of 60 per cent into 120.

Odds have no upper limit, so a factor for the odds keeps every risk between 0 and 100 per cent. A new intercept $b_0$ does this, because it moves all log odds by the same step.

The factor is smaller than O/E here, since halving the odds lowers a high risk by less than half: 50 per cent becomes 33.
:::

:::check
What happens to the C statistic and to the slope of 0.87 when your hospital replaces the intercept? Would you correct the slope as well?

+++

Both stay, because all log odds move by the same step. Correcting the slope would lower the highest risk from 29 to 26 per cent and change nobody's call. With 75 readmissions, it is also uncertain (95% interval 0.64 to 1.10).
:::

## Use: net benefit {#use}

:::skip
Skip this section if you can calculate a net benefit at a threshold of 20 per cent, and say how thresholds are chosen and why a model in use can seem to overestimate.
:::

Order and size describe the model. In the end, its use has to lead to better decisions. From which risk is a call worthwhile? Your hospital accepts four calls that were not needed for one that reaches a patient who would come back. So a call is worthwhile for a patient whose risk is at least one in five: the threshold is 20 per cent. [A threshold expresses this weighing. Its odds, here 0.2 / 0.8 = 1/4, say how much an unneeded call counts.]{C23}

[The net benefit adds up both sides: the true positives (people who are treated and have the outcome) minus the false positives (treated without the outcome) times the odds of the threshold.]{C22} For 1,000 patients of your hospital:

| Who is called | Calls | Needed: would come back | Unneeded | Net benefit |
| :-- | --: | --: | --: | --: |
| Model as published, from 20% | 300 | 50 | 250 | 50 − 250 / 4 = −12.5 |
| Model with new intercept, from 20% | 100 | 25 | 75 | 25 − 75 / 4 = 6.25 |
| Everyone | 1,000 | 75 | 925 | 75 − 925 / 4 = −156.25 |
| Nobody | 0 | 0 | 0 | 0 |

[A model has to be better than both simple strategies, everyone and nobody.]{C24} As published, it does worse than calling nobody, because it calls patients whose real risk is 12.5 per cent. [The unit is true positives]{C49}: 6.25 is as good as reaching six such patients without a single unneeded call. Whether the calls work is a question about causes.

Other hospitals may weigh calls differently, so a decision curve shows the net benefit for all reasonable thresholds, here from 12.5 per cent (seven unneeded calls for one) to 25 per cent (three).

![Decision curves for 1,000 patients of your hospital. Horizontal axis: threshold, vertical axis: net benefit. From 12.5 to 25 per cent, the updated model falls from 14 to 0, and the published model from 14 to −33. At 20 per cent, they reach 6.25 and −12.5. Calling nobody is 0 everywhere. Calling everyone lies below the figure, at −156 for a threshold of 20 per cent.](figures/benefit.svg)

[The reasonable thresholds follow from the weighing of benefit and harm, before the analysis. Choosing the threshold where a curve looks best turns the logic round.]{C25}

:::check
A text message replaces the call. Now the hospital accepts 19 unneeded messages for one that is needed. Which threshold is this, and who gets a message with the updated risks of 2.1, 4.4, 12.1 and 29.2 per cent?

+++

One in 20, so 5 per cent. The two upper groups get a message, 300 patients. 50 of them would come back: 50 − 250 / 19 = 36.8. Everyone would give 75 − 925 / 19 = 26.3.
:::

:::pitfall Success looks like failure
[If the calls work, fewer patients with a high predicted risk come back. Next year, the model seems to overestimate]{C33}, and a new intercept would lower the risks of those who need the calls. So test the new intercept in another year before the calls start. Later, look at O/E separately for patients with and without a call.
:::

:::formal From the question to the model, in six steps (optional, 2 minutes)
1. Name the decision, the people and the moment of prediction. Use only what is known at this moment.
2. [Look for a model that exists. Test and update it before you develop a new one.]{C27}
3. Plan the number of people and outcomes. If many people have missing values, [fill them in with several plausible values (multiple imputation).]{C29}
4. Choose the predictors from what is known about the topic. [Selection one by one by p value can lose useful information, and stepwise selection can lead to worse predictions.]{C28}
5. Correct the performance for optimism, then test the model in other people, [also in groups such as women and men.]{C32}
6. Report order, size and use, and publish the complete formula. [The checklist TRIPOD+AI names 27 items, also for machine learning.]{C30} [PROBAST+AI helps to judge the models of others.]{C31}
:::

:::formal The words in articles (optional, 1 minute)
| Here | In articles |
| :-- | :-- |
| Order | Discrimination, C statistic, AUC or AUROC |
| Average | Calibration in the large, calibration intercept |
| Spread | Calibration slope |
| New intercept or slope | Recalibration, updating |
| People who are more or less alike | Case mix |
| An alternative to the bootstrap | Cross-validation: [each part of the data tests a model that was developed in the other parts]{C55} |
| Smaller coefficients from the start | Penalised regression, such as ridge or lasso: [it can reduce overfitting, but is no remedy for small data]{C56} |
| Net benefit of 6.25 per 1,000 people | 0.00625, because articles usually give a share of all people |

In older articles, you also meet the Hosmer-Lemeshow test of calibration. [Methods papers advise against it, because its p value says nothing about direction or size of the error.]{C10}
:::

## Back to the nurse {#summary}

The director has looked at the order only. The size is wrong by a factor of two, and from 20 per cent, the published model does more harm than good. Replace the intercept with the data of last year, test it in this year, and then call from 20 per cent. Compare this with your note: which of the three steps was missing?

For an abstract: "We applied the published model to 1,000 patients discharged last year. It discriminated similarly (C 0.74) and overestimated the risk (observed/expected 0.50, calibration slope 0.87). We estimated a new intercept. At a threshold of 20 per cent, the net benefit rose from −12.5 to 6.3 per 1,000 patients." A real report adds confidence intervals: with 75 readmissions, all numbers are uncertain.
