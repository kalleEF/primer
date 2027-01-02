## Question

How much does an outcome differ between groups, such as neighbourhoods, schools or clinics, and which characteristics go along with it?

## You need

Rows of people with an outcome, the group of each person and characteristics of people and groups. At least about ten groups, better thirty or more, with more than one person in most of them.

## You get

[The intraclass correlation]{C2}, shrunken averages of the groups, and coefficients with intervals that respect the groups.

## Another method

[Fixed effects regression](primer:fixed-effects-regression), if unmeasured differences between groups could distort the result, or if there are only a few groups.

## Formula

$$y_{ij} = \beta_0 + \beta_1 x_{ij} + u_j + e_{ij} \qquad \text{ICC} = \frac{\tau^2}{\tau^2 + \sigma^2} \qquad w_j = \frac{\tau^2}{\tau^2 + \sigma^2/n_j}$$

$\tau^2$ is the variance between groups, $\sigma^2$ the variance within, $w_j$ the weight of an observed average of $n_j$ people.

## In R

```r
# dt: rows of people with outcome, place, age, sex, and deprivation of the place
library(data.table)
library(nlme)
stopifnot(!anyNA(dt[, .(outcome, place, deprivation, age, sex)]))
# 1. Empty model: variances between and within places, share with interval
empty <- lme(outcome ~ 1, random = ~1 | place, data = dt)
between <- getVarCov(empty)[1, 1]
within <- sigma(empty)^2
icc <- between / (between + within)
limits <- intervals(empty, which = "var-cov")$reStruct$place^2
icc_limits <- limits / (limits + within)
# 2. Observed and shrunken averages
overall <- fixef(empty)[[1]]
places <- dt[, .(n = .N, observed = mean(outcome)), keyby = place]
places[, weight := between / (between + within / n)]
places[, estimate := overall + weight * (observed - overall)]
# 3. Design effect for a comparison of places
effect <- 1 + (nrow(dt) / nrow(places) - 1) * icc
# 4. Characteristics of people and places, with intervals
model <- lme(outcome ~ deprivation + age + sex, random = ~1 | place,
  data = dt)
intervals(model, which = "fixed")
```

## Reading the result

"[x] per cent (interval) of the variation in [outcome] lay between [places]. One unit more deprivation went along with *b* points more (interval), among people of the same age and sex."

## Typical mistakes

- [A ranking shows raw averages, so small places stand at both ends.]{C4}
- [A characteristic of places is significant, and the tiny intraclass correlation goes unmentioned.]{C7}
- A small share between places is read as "places have no influence".
- Random levels are taken as protection against unmeasured differences between places. They are none.

## In a paper

We fitted a linear multilevel model with [n] people (level 1) in [k] neighbourhoods (level 2; [smallest] to [largest] people each) and a random intercept (REML, R package nlme). The intraclass correlation was [x] per cent (95 per cent interval) in the empty model and [y] per cent with age, sex and deprivation. Averages of neighbourhoods are shrunken estimates.

## References

S12 S3 S2 S9
