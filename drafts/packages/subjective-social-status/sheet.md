## Question

How much does an outcome differ along the place that people give themselves in society, among people with the same education, job and income?

## You need

Rows of people with their answer on the ladder, the wording and the direction of the scale, objective measures of social position, an outcome, sex, age, weights and clusters.

## You get

The change of the outcome per standard deviation of the ladder, alone and [beside the objective measures]{C12}, each with an interval.

## Another method

[Indices of socioeconomic status](primer:indices-of-socioeconomic-status), if the question is about resources. [Fixed effects regression](primer:fixed-effects-regression), if the same people answered more than once.

## Formula

$$y = \beta_0 + \beta_1\, \text{ladder} + \beta_2\, \text{education} + \beta_3\, \text{job} + \beta_4\, \text{income} + \ldots$$

$\beta_1$ is what is left of the ladder beside the other measures in the model.

## In R

```r
# dt: rows of people. ladder (top = high number), school, job, income, outcome
# (1/0 or a number), sex, age, weight, stratum, cluster
library(data.table)
library(survey)
# Look at both ends first: do people at the top have many resources?
dt[, .(people = .N, school = mean(school), income = median(income + 0),
  outcome = weighted.mean(outcome, weight)), keyby = ladder]
z <- function(x, w) {
  d <- x - weighted.mean(x, w)
  d / sqrt(weighted.mean(d^2, w)) # in standard deviations
}
dt[, log_income := log(income)]
m <- c("ladder", "school", "job", "log_income")
dt[, (m) := lapply(.SD, z, w = weight), .SDcols = m]
options(survey.lonely.psu = "adjust")
s <- svydesign(ids = ~cluster, strata = ~stratum, weights = ~weight,
  data = dt, nest = TRUE)
alone <- svyglm(outcome ~ ladder + sex + age, s)
# The coefficient of the ladder is the remainder
beside <- svyglm(outcome ~ ladder + school + job + log_income + sex + age, s)
rbind(alone = c(coef(alone)[2], confint(alone)[2, ]),
  beside = c(coef(beside)[2], confint(beside)[2, ]))
```

## Reading the result

"[Outcome] was *x* points less frequent per standard deviation on the ladder. Among people with the same education, job and income, it was *y* points (interval)."

## Typical mistakes

- [The direction of the scale is wrong, or some people have mixed it up.]{C10}
- The remainder is called "the effect of feeling low". [Mood, illness and unmeasured wealth fit as well.]{C19}
- Community ladder and society ladder are compared as if they were one.
- Two outcomes are called different without an interval of the difference.

## In a paper

Subjective social status was measured with [the MacArthur ladder, 1 = bottom to 10 = top, compared with people in the country]; [x] per cent gave no answer. We report differences in [outcome] per standard deviation of the ladder, adjusted for sex and age, before and after education, occupational prestige and income entered the model. The data are cross-sectional, so the direction of the link stays open.

## References

S1 S3 S7 S10
