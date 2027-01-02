## Question

How much does an outcome differ between groups that cross several social positions, and do the positions simply add up?

## You need

Rows of people with an outcome on the scale on which sums make sense, and two to five positions as categories. At least ten strata, better several dozen.

## You get

[The VPC]{C5}: share of the variation between strata. [The PCV]{C6}: part of the differences that follows the sums. For each stratum, its distance from the sum with an interval.

## Another method

A table of averages, if all strata are large. [Fixed products in a regression](primer:fixed-effects-regression), if one combination is the question. [Slope and relative index](primer:slope-and-relative-index-of-inequality), if the groups have one order.

## Formula

$$\text{VPC} = \frac{\tau_1^2}{\tau_1^2 + \sigma^2} \qquad \text{PCV} = \frac{\tau_1^2 - \tau_2^2}{\tau_1^2} \qquad \hat u_j = w_j(\bar y_j - s_j)$$

$\tau_1^2$, $\tau_2^2$ are the variances between strata in both models, $s_j$ is the sum of the positions, $w_j$ the weight of the observed average.

## In R

```r
# dt: rows of people with outcome, sex, education, age_group (categories)
library(data.table)
library(nlme)
positions <- c("sex", "education", "age_group")
stopifnot(!anyNA(dt[, c("outcome", positions), with = FALSE]))
dt[, stratum := .GRP, keyby = positions]
# Model 1: levels of the strata only. Model 2: with the positions
m1 <- lme(outcome ~ 1, random = ~1 | stratum, data = dt)
m2 <- lme(reformulate(positions, "outcome"), random = ~1 | stratum,
  data = dt)
b1 <- getVarCov(m1)[1, 1]
b2 <- getVarCov(m2)[1, 1]
vpc <- 100 * b1 / (b1 + sigma(m1)^2)
pcv <- 100 * (b1 - b2) / b1
# Each stratum: sum of its positions, distance from it, margin of interval
strata <- dt[, .(n = .N, observed = mean(outcome)),
  keyby = c("stratum", positions)]
strata[, sum := predict(m2, newdata = strata, level = 0)]
strata[, weight := b2 / (b2 + sigma(m2)^2 / n)]
strata[, distance := weight * (observed - sum)]
strata[, margin := 1.96 * sqrt(b2 * (1 - weight))]
strata[order(-distance)]
```

## Reading the result

"The [k] strata held [x] per cent of the variation. [y] per cent of the differences between them followed the sums of their positions. [Stratum] lay *d* points above its sum (interval)."

## Typical mistakes

- A high PCV is read as little inequality. Sums can be large.
- [A single exception hides behind a high PCV.]{C8} List the strata.
- [Small strata without a clear distance are reported as "no interaction".]{C7}
- Age is missing among the positions, although the groups differ in age.

## In a paper

We crossed [positions] into [k] strata ([n] to [N] people) and fitted two linear multilevel models (MAIHDA, R package nlme). The first had a random intercept for strata, the second also the positions as additive fixed effects. We report the variance partition coefficient, the proportional change in variance, and the distance of each stratum from the additive prediction with 95 per cent intervals.

## References

S1 S3 S4 S5
