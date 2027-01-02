## Question

How much does an outcome differ along the place that people give themselves in society, among people with the same education, job and income?

## You need

Rows of people with their answer on the ladder, the wording and the direction of the scale, objective measures of social position, an outcome, sex, age, weights and clusters.

## You get

The outcome on each rung. Then the change of the outcome per standard deviation of the ladder at the same age and sex, in percentage points: alone, [beside the objective measures]{C12}, and the difference of both, with intervals.

## Another method

[Indices of socioeconomic status](primer:indices-of-socioeconomic-status), if the question is about resources. [Fixed effects regression](primer:fixed-effects-regression), if the same people answered more than once.

## Formula

$$y = \beta_0 + \beta_1\, \text{ladder} + \beta_2\, \text{education} + \beta_3\, \text{job} + \beta_4\, \text{income} + \ldots$$

$\beta_1$ is what is left of the ladder beside the other measures in the model.

## In R

```r
# dt: rows of people. ladder (top = high number), school, job, income, outcome
# (0/1), sex, age, weight, stratum, cluster
library(data.table); library(survey); stopifnot(!anyNA(dt), dt$income > 0)
# Look at both ends first: do people at the top have many resources?
dt[, .(people = .N, school = mean(school), income = median(income + 0),
  outcome = 100 * weighted.mean(outcome, weight)), keyby = ladder]
z <- function(x, w) {  # in standard deviations
  d <- x - weighted.mean(x, w)
  d / sqrt(weighted.mean(d^2, w))
}
dt[, log_income := log(income)]
m <- c("ladder", "school", "job", "log_income")
dt[, (m) := lapply(.SD, z, w = weight), .SDcols = m]
both <- function(w, d) {  # points per standard deviation of the ladder
  slope <- function(x) 100 * coef(lm(reformulate(c(x, "sex", "age"),
    "outcome"), d, weights = w))[["ladder"]]
  c(alone = slope("ladder"), beside = slope(m), change = slope(m) - slope(m[1]))
}
# Intervals from 1,000 new samples of the clusters
s <- svydesign(~cluster, strata = ~stratum, weights = ~weight, data = dt,
  nest = TRUE)
r <- withReplicates(as.svrepdesign(s, "bootstrap", replicates = 1000), both)
cbind(coef(r), confint(r))
```

## Reading the result

"[Outcome] was *alone* points less frequent per standard deviation on the ladder (*from* to *to*). Among people with the same education, job and income, it was *beside* points (*from* to *to*), a change of *change* (*from* to *to*)."

## Typical mistakes

- [The direction of the scale is wrong, or some people have mixed it up.]{C10}
- The remainder is called "the effect of feeling low". [Mood, illness and unmeasured wealth fit as well.]{C19}
- Community ladder and society ladder are compared as if they were one.
- Two outcomes are called different without an interval of the difference.

## In a paper

Subjective social status was measured with [the MacArthur ladder, 1 = bottom to 10 = top, compared with people in the country]; [x] per cent gave no answer. We report differences in [outcome] per standard deviation of the ladder, adjusted for sex and age, before and after education, occupational prestige and income entered the model, with intervals from a bootstrap of the clusters. The data are cross-sectional, so the direction of the link stays open.

## References

S1 S3 S7 S10
