## Who gets a call? {#question}

After discharge from hospital, some patients are back within 30 days. A nurse could prevent a part of these readmissions with a phone call, but she cannot call everyone. A university hospital has published a model that gives each patient a risk of readmission. Both hospitals have tried it on 1,000 patients of last year, when nobody was called (invented numbers):

| Predicted risk | Patients | Expected readmissions | University hospital: readmitted | Your hospital: readmitted |
| --: | --: | --: | --: | --: |
| 5% | 400 | 20 | 20 | 10 |
| 10% | 300 | 30 | 30 | 15 |
| 25% | 200 | 50 | 50 | 25 |
| 50% | 100 | 50 | 50 | 25 |
| All | 1,000 | 150 | 150 | 75 |

"The model tells high from low risk almost as well as at home," says the director. "Let us call everybody with a risk of 20 per cent or more." Would you agree? Note your answer.

## What a prediction model is for {#purpose}

[A clinical prediction model combines several characteristics of a person, the predictors, into the probability of an outcome. The outcome can be present now (a diagnosis) or lie in the future (a prognosis).]{C1}

Its question is: "How likely is this for this person?" Research on causes asks: "What would happen if we changed something?" [A predictor does not have to be a cause, so its coefficient does not tell what a change would bring.]{C2} Patients with ten medicines at discharge are readmitted more often, because they have more illnesses. Taking medicines away would prevent nothing. [The two questions are often mixed up: in 46 of 180 articles from leading medical journals.]{C3}

:::formal From predictors to a risk (optional, 2 minutes)
Many models use logistic regression. It adds up the predictors $x_1, x_2, \dots$ with their coefficients:

$$\ln\frac{p}{1-p} = b_0 + b_1 x_1 + b_2 x_2 + \dots$$

On the left stand the log odds: $p$ is the risk, and $p/(1-p)$ are its odds. With $L$ for the sum on the right, the risk is $p = 1 / (1 + e^{-L})$.

An invented example: $b_0 = -4$, 0.5 for each admission in the last year, and 1 for living alone. A patient with two admissions who lives alone has $L = -4 + 1 + 1 = -2$ and a risk of $1/(1 + e^{2}) = 0.12$.
:::

:::check
In a model for falls in nursing homes, a walking frame raises the predicted risk. A manager wants to take the frames away. What do you answer?

+++

The frame shows who walks unsteadily, and therefore it helps to predict. The model finds people at risk. What happens without frames is a question about causes, and the model does not answer it.
:::

A model is judged in three steps: does it put people into the right **order**, do its risks have the right **size**, and does its **use** lead to better decisions?

## Order: discrimination {#order}

[The C statistic is the probability that a randomly chosen person with the outcome has a higher predicted risk than a randomly chosen person without it. The value 0.5 is as good as chance, 1 is a perfect order. For yes/no outcomes, it equals the AUC, the area under the ROC curve.]{C4}

:::example Five patients
Two were readmitted, with predicted risks of 50 and 25 per cent. Three were not, with 25, 10 and 5 per cent. Compare each of the two with each of the three, six pairs in all:

- 50 is higher than 25, 10 and 5: three pairs in the right order.
- 25 equals 25: a tie counts one half. It is higher than 10 and 5: two more.

C = (3 + 0.5 + 2) / 6 = 0.92.
:::

In the university hospital, C is 0.76, in yours 0.74. The director is right about the order. How good is 0.74? [No fixed limit makes a C statistic good. It depends on the outcome and on how different the patients are: the more alike they are, the harder it is to sort them.]{C5}

C uses ranks only. If you divide all risks by ten, C stays the same.

## Size: calibration {#size}

[A model is well calibrated if predicted and observed risks agree: of 100 people with a predicted risk of 10 per cent, about 10 get the outcome.]{C6} Three looks belong together.

**Average.** [Divide the observed number of outcomes by the expected one (O/E). Below 1, the model predicts too much risk.]{C7} In your hospital, 75 / 150 = 0.5. The model expects twice as many readmissions as there are.

**Spread.** [The calibration slope is 1 if the risks have the right spread. Below 1, they are too extreme: too high for people at high risk, too low for people at low risk.]{C8} It comes from a logistic regression of the outcome on the log odds of the predicted risk.

**Picture.** The calibration plot shows the observed risk for each predicted one.

![Calibration plot. Horizontal axis: predicted risk, vertical axis: observed share of readmitted patients. The four points of the university hospital lie on the diagonal at 5, 10, 25 and 50 per cent. The points of your hospital lie at half this height, at 2.5, 5, 12.5 and 25 per cent.](figures/calibration.svg)

One number is not enough. [A model for death after a heart attack had an O/E of 1.01, and a slope of 0.72: right on average, too high for patients with high risks.]{C9} [In older articles, you meet the Hosmer-Lemeshow test. Methods papers advise against it, because its p value says nothing about direction or size of the error.]{C10}

:::check
A model predicts a risk of 12 per cent on average, and 12 per cent of the people get the outcome. Its slope is 0.6. What do you expect among people with a predicted risk of 40 per cent?

+++

Fewer than 40 per cent get the outcome. The model is right on average and too extreme: high risks are too high and low ones too low.
:::

## Why models disappoint in new people {#new}

**The model has learnt chance.** [A model that is too complex for the number of outcomes also learns the accidents of its data (overfitting). In new people, it sorts less well, and its risks are too extreme.]{C11} So [its performance in its own data is usually too good, above all in small studies.]{C12}

- *Correct for it.* [With the bootstrap, you repeat all steps of the development in samples drawn from the data, compare each new model in its own sample and in the original data, and subtract the average difference.]{C13} This is internal validation. [Splitting the data at random into two parts is advised against: in small studies, both parts are too small.]{C14}
- *Prevent it.* Plan the size of the study. [The old rule of ten outcomes per variable is too simple.]{C21} The box shows a better calculation.

:::formal How many people does a new model need? (optional, 2 minutes)
[Riley and colleagues start from the number of parameters $k$ in the model, the share of variation that it will probably explain ($R^2$ after Cox and Snell), and the shrinkage $S$ that you accept. With the usual value of 0.9, the coefficients have to be reduced by 10 per cent to fit new people.]{C20}

$$n = \frac{k}{(S - 1)\,\ln(1 - R^2 / S)}$$

For 20 parameters and $R^2 = 0.1$: $n = 20 / (-0.1 \times \ln(1 - 0.111)) = 20 / 0.01178 = 1{,}698$ people. This is one of four criteria. The R package pmsampsize calculates all of them.
:::

**The people are different.** [External validation applies the finished model to other people: from later years, other places or other settings.]{C15} [For 104 models of cardiovascular disease, the median C fell from 0.76 to 0.64.]{C16} [The size of the risks changes as well, because university hospitals treat other patients than regional ones, and treatment improves.]{C17} [EuroSCORE, a model for deaths after heart surgery, kept its C between 2001 and 2011. Observed mortality fell from 4.1 to 2.8 per cent, and the predicted risk rose from 5.6 to 7.6.]{C18}

**What helps.** [If the order is right and the size is wrong, update the model. A new intercept corrects the average. The slope corrects the spread. With enough people, estimate the coefficients again or add predictors.]{C19} In your hospital, a new intercept multiplies all odds by 0.41, so that 75 readmissions are expected. 5, 10, 25 and 50 per cent become 2.1, 4.4, 12.1 and 29.2, close to the observed 2.5, 5, 12.5 and 25.

:::check
What happens to the C statistic when your hospital replaces the intercept? And why can the slope of 0.87 stay as it is?

+++

C stays at 0.74, because all risks move in the same direction and the order remains. A new intercept shifts the log odds and leaves their spread alone. A slope of 0.87 is slightly too extreme, as you see at the highest risk: 29 per cent predicted, 25 observed.
:::

## Use: net benefit {#use}

From which risk is a call worthwhile? Your hospital accepts four calls that were not needed for one that reaches a patient who would come back. So one in five called patients has to be at risk: the threshold is 20 per cent. [A threshold expresses this weighing. Its odds, here 0.2 / 0.8 = 1/4, say how much an unneeded call counts.]{C23}

[The net benefit adds up both sides: the true positives (people who are treated and have the outcome) minus the false positives (treated without the outcome) times the odds of the threshold.]{C22} For 1,000 patients of your hospital:

| Who is called | Calls | Readmitted without a call | Unneeded calls | Net benefit |
| :-- | --: | --: | --: | --: |
| Model as published, from 20% | 300 | 50 | 250 | 50 − 250 / 4 = −12.5 |
| Model with new intercept, from 20% | 100 | 25 | 75 | 25 − 75 / 4 = 6.25 |
| Everyone | 1,000 | 75 | 925 | 75 − 925 / 4 = −156.25 |
| Nobody | 0 | 0 | 0 | 0 |

[A model has to be better than both simple strategies, everyone and nobody.]{C24} As published, it does worse than calling nobody, because it calls patients whose real risk is 12.5 per cent. The update makes it worthwhile. [The unit is true positives]{C49}: 6.25 is as good as reaching six such patients among 1,000 without a single unneeded call. In the university hospital, the same model has a net benefit of 100 − 200 / 4 = 50. Whether the calls work is a question about causes, for a trial.

Another hospital may weigh calls differently. A decision curve shows the net benefit for all thresholds that could be reasonable, here from 12.5 per cent (seven unneeded calls for one) to 25 per cent (three).

![Decision curves for 1,000 patients of your hospital. Horizontal axis: threshold, vertical axis: net benefit. From 12.5 to 25 per cent, the updated model falls from 14 to 0, and the published model from 14 to −33. At 20 per cent, they reach 6.25 and −12.5. Calling nobody is 0 everywhere, and calling everyone lies far below the figure.](figures/benefit.svg)

[The reasonable thresholds follow from the weighing of benefit and harm, before the analysis. Choosing the threshold at which a curve looks best turns the logic round.]{C25}

:::check
A text message replaces the call. Now the hospital accepts 19 unneeded messages for one that is needed. Which threshold is this, and who gets a message with the updated risks of 2.1, 4.4, 12.1 and 29.2 per cent?

+++

One in 20, so 5 per cent. The two upper groups get a message, 300 patients. 50 of them would come back: 50 − 250 / 19 = 36.8. Everyone would give 75 − 925 / 19 = 26.3.
:::

:::pitfall Success looks like failure
[If the calls work, fewer patients with a high predicted risk come back. Next year, the model seems to overestimate]{C33}, and a new intercept would lower the risks of those who need the calls. So record who was called, and check the model with this in mind.
:::

## From the question to the model {#steps}

1. Name the decision, the people and the moment of prediction. Use only what is known at this moment.
2. [Look for a model that exists. Test and update it before you develop a new one.]{C27}
3. Check the number of people and outcomes. [Impute missing values.]{C29}
4. Choose the predictors from what is known about the topic. [Selection one by one by p value gives worse predictions.]{C28}
5. Correct for optimism, then test the model in other people, [also in groups such as women and men.]{C32}
6. Report order, size and use, and publish the complete formula. [The checklist TRIPOD+AI names 27 items, also for machine learning.]{C30} [PROBAST+AI helps to judge the models of others.]{C31}

## Back to the nurse {#summary}

The director has looked at the order only. The size is wrong by a factor of two, and at a threshold of 20 per cent, the published model does more harm than good. Replace the intercept with the data of last year, call from 20 per cent, and check O/E each year.

For a methods section: "We applied the published model to 1,000 patients discharged last year. It discriminated similarly (C 0.74) and overestimated the risk (observed/expected 0.50, calibration slope 0.87). We estimated a new intercept. At a threshold of 20 per cent, the net benefit rose from −12.5 to 6.3 per 1,000 patients." A real report also gives confidence intervals: with 75 readmissions, all these numbers are uncertain. The new intercept was judged in the patients from whom it comes, so the next year is its first real test.
