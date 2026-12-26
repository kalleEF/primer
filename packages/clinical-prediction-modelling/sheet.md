## Question

How high is a person's risk, and does a model give risks of the right order and size in my patients?

## You need

A published model with its complete formula, and people from your own setting with all predictors and the known outcome.

## You get

Order: [the C statistic, from 0.5 (chance) to 1 (perfect)]{C4}. Size: [observed divided by expected outcomes]{C7} and [the calibration slope]{C8}, both right at 1. Use: [the net benefit, counted in true positives]{C49}.

## Another method

[A predictor does not have to be a cause, so the coefficients do not tell what a change would bring.]{C2} That is a causal question, for example for g-computation.

## Formula

$$\text{O/E} = \frac{\sum_i y_i}{\sum_i p_i} \qquad \text{net benefit} = \frac{TP}{n} - \frac{FP}{n}\cdot\frac{t}{1-t}$$

$y_i$ is 1 if person $i$ has the outcome and 0 otherwise, and $p_i$ is the predicted risk. $TP$ and $FP$ count the people with a risk of at least $t$ who have the outcome and who do not. $t$ is the threshold, and $n$ the number of all people. [The calibration slope is the coefficient of the log odds of $p_i$ in a logistic regression of the outcome.]{C8}

## In R

```r
# dt: one row per person with outcome (0/1) and risk, the prediction (0 to 1)
library(survival)
dt[, log_odds := qlogis(risk)]
# Order, then size: average and spread
C <- concordance(outcome ~ risk, data = dt)$concordance
OE <- dt[, sum(outcome) / sum(risk)]
slope <- coef(glm(outcome ~ log_odds, binomial, data = dt))[["log_odds"]]
# Update of the average: a new intercept moves all log odds by one step
shift <- coef(glm(outcome ~ 1 + offset(log_odds), binomial, data = dt))[[1]]
dt[, corrected := plogis(log_odds + shift)]
# Use: net benefit per person at a threshold, before and after the update
limit <- 0.2
dt[, value := outcome - (1 - outcome) * limit / (1 - limit)]
before <- dt[, mean((risk >= limit) * value)]
after <- dt[, mean((corrected >= limit) * value)]
c(C = C, OE = OE, slope = slope, before = before, after = after)
```

## Reading the result

[No fixed value makes C good. It depends on the outcome and on how different the people are.]{C5} [O/E below 1: the risks are too high on average.]{C7} [Slope below 1: they are too extreme, too high for people at high risk and too low for people at low risk.]{C8} [Use a model only if its net benefit is higher than that of an intervention for everyone and for nobody, at all reasonable thresholds.]{C24}

## Typical mistakes

- Judging by C alone. [A model can order people well and still do harm.]{C26}
- Reporting how a model does in the data of its development. [This is usually too good.]{C12} Correct it for optimism, then test the model in other people.
- Developing a new model at once. [First test and update one that exists.]{C27}
- [Choosing the threshold at which the curve looks best.]{C25}

## In a paper

We applied the published model to all patients of one year. We report discrimination (C statistic), calibration (observed/expected, slope, smoothed curve) and net benefit for thresholds that were fixed before the analysis. Then we estimated a new intercept and repeated the analysis. All results have 95 per cent confidence intervals, and the report follows TRIPOD+AI.

## References

S2 S3 S4 S10
