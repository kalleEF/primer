## Question

How high is a person's risk, and does a model give risks of the right order and size in my patients?

## You need

A published model with its complete formula, and people from your own setting with all predictors and the known outcome [(rule of thumb: 200 with and 200 without it, better: pmvalsampsize)]{C59}. For a new model: [as many as pmsampsize calculates]{C20 C21}.

## You get

Order: [the C statistic (AUC), the share of pairs in which the person with the outcome has the higher risk]{C4}, 0.5 for chance. Size: [observed divided by expected outcomes]{C7} and [the calibration slope]{C8}, both right at 1. Use: [the net benefit, counted in true positives]{C49}.

## Another method

[A predictor does not have to be a cause, so the coefficients do not tell what a change would bring.]{C2} For this causal question: [g-computation](primer:g-computation). People observed for different times: a survival model.

## Formula

$$\text{O/E} = \frac{\sum_i y_i}{\sum_i p_i} \qquad \text{net benefit} = \frac{TP}{n} - \frac{FP}{n}\cdot\frac{t}{1-t}$$

$y_i$ is 1 if person $i$ has the outcome and 0 otherwise, $p_i$ is the predicted risk, and $n$ the number of all people. $t$ is the threshold: at 0.2, you accept four unneeded interventions for one that is needed. $TP$ counts the people with a risk of at least $t$ who have the outcome, $FP$ those who do not. [The calibration slope is the coefficient of the log odds of $p_i$ in a logistic regression of the outcome.]{C8}

## In R

```r
# dt: a data.table, no gaps. outcome: 0/1. risk: above 0, below 1, for example
# dt[, risk := plogis(b0 + b1 * age + b2 * (sex == "women"))]
library(data.table); library(survival)
z <- c(estimate = 0, lower = -1.96, upper = 1.96)  # 95 per cent intervals
dt[, log_odds := qlogis(risk)]
C <- concordance(outcome ~ risk, data = dt)  # order
C$concordance + z * sqrt(C$var)
OE <- dt[, sum(outcome) / sum(risk)]  # size: average
OE * exp(z * dt[, sqrt((1 - mean(outcome)) / sum(outcome))])
spread <- glm(outcome ~ log_odds, binomial, data = dt)  # size: slope
coef(spread)[[2]] + z * sqrt(vcov(spread)[2, 2])
dt[, tenth := cut(rank(risk), 10, labels = FALSE)]  # same risk, same group
plot(dt[, .(risk = mean(risk), observed = mean(outcome)), by = tenth][, 2:3])
abline(0, 1)  # calibration plot: tenths of the people, and the diagonal
# Update of the average: one step for all log odds. Test it in other people
shift <- coef(glm(outcome ~ 1 + offset(log_odds), binomial, data = dt))[[1]]
dt[, updated := plogis(log_odds + shift)]
threshold <- 0.2  # net benefit per person. For nobody, it is 0
value <- dt[, outcome - (1 - outcome) * threshold / (1 - threshold)]
net <- dt[, data.table(model = (risk >= threshold) * value, everyone = value,
  updated = (updated >= threshold) * value)]
sapply(net, function(x) mean(x) + z * sd(x) / sqrt(length(x)))
# Update of the spread, smooth curve: script for own data in the practice
```

## Reading the result

[No fixed value makes C good: it depends on the outcome and the mix of people.]{C5} Calibration plot: points below the diagonal mean risks that are too high. [O/E below 1: the risks are too high on average.]{C7} [Slope below 1: they are too extreme. If the average is right, high ones are too high and low ones too low.]{C8} [Wrong average: replace the intercept. Wrong spread: multiply the coefficients by the slope, then replace the intercept. Much worse order, although your people differ as much: estimate them again, with enough people.]{C19} [Use a model only if its net benefit is higher than for everyone and for nobody, at all reasonable thresholds.]{C24}

## Typical mistakes

- Judging by C alone. [A model can order people well and still do harm.]{C26}
- Reporting how a model does in the data of its development. [This is usually too good.]{C12} Correct it with the bootstrap, then test the model in other people.
- Developing a new model at once. [First test and update one that exists.]{C27}
- [Choosing the threshold at which the curve looks best.]{C25} Fix it before the analysis.

## In a paper

We applied the published model to all patients of one year. We report discrimination (C statistic), calibration (observed/expected, slope, plot) and net benefit, compared with an intervention for everyone and for nobody, for thresholds that were fixed before the analysis. All numbers have 95 per cent confidence intervals. We estimated a new intercept and tested it in the patients of the next year. The report follows TRIPOD+AI.

## References

S2 S4 S10
