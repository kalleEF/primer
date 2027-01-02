## Question

How does an outcome change along the status or the prestige of occupations, and does the choice of the scale change the result?

## You need

People with a job code (without work: the last job), an outcome, sex, age, weights, cluster. The scores: ISEI, made from schooling and income in an occupation, or SIOPS, from ratings of its standing. Both stand in data/scales.csv of the practice, from iscogen.

## You get

[The change of the outcome per standard deviation of a scale]{C11} at the same age and sex, in percentage points, for two scales, and the difference between both gradients, each with an interval.

## Another method

Which scale? For questions on schooling and money, ISEI. For respect, SIOPS. [Occupational class](primer:occupational-class): groups by employment relations, without an order.

## Formula

$$z = \frac{x - \bar x}{s}, \qquad \text{per 10 points} = 10 \cdot \frac{\text{gradient per } s}{s}$$

$x$ is the score of the job, $\bar x$ its weighted mean and $s$ its standard deviation among the people. A high score means a high position.

## In R

```r
# dt: rows of people. job: ISCO-08, 3 digits, outcome (0/1), sex, age, weight,
# cluster (household). scales: one row per job code with isei and siops
library(data.table)
stopifnot(dt$job %in% scales$job, !anyNA(dt), dt$weight > 0)
dt[scales, `:=`(isei = i.isei, siops = i.siops), on = "job"]
# Distance from the weighted mean in standard deviations
z <- function(x, w) {
  d <- x - weighted.mean(x, w)
  d / sqrt(weighted.mean(d^2, w))
}
dt[, `:=`(isei_z = z(isei, weight), siops_z = z(siops, weight))]
# Gradients in percentage points per standard deviation, and their difference
gradients <- function(d) {
  b <- function(score) 100 * coef(lm(reformulate(c(score, "sex", "age"),
    "outcome"), d, weights = weight))[[score]]
  g <- c(b("isei_z"), b("siops_z"))
  c(isei = g[1], siops = g[2], difference = g[1] - g[2])
}
# Intervals from 1,000 new samples of whole clusters
setkey(dt, cluster); k <- unique(dt$cluster)
draws <- replicate(1000, gradients(
  dt[.(sample(k, replace = TRUE)), allow.cartesian = TRUE]))
cbind(result = gradients(dt), t(apply(draws, 1, quantile, c(0.025, 0.975))))
```

## Reading the result

"Per standard deviation of ISEI (*s* points), [outcome] was *isei* percentage points less frequent among people of the same sex and age (*from* to *to*). With SIOPS, it was *siops*, a difference of *difference* (*from* to *to*)."

This is for negative gradients: write them without the minus sign. A positive one means more frequent. A negative difference means a steeper fall along ISEI.

## Typical mistakes

- Gradients per 10 points compared between scales that spread differently.
- [ISEI-08 without the name of the list]{C10}, or a list for another version of the job code.
- [A gradient adjusted for education or income read as the size of the inequality.]{C15}
- Farmers not looked at. They stand in the middle of SIOPS and near the bottom of ISEI.

## In a paper

Occupational status was measured with the ISEI-08 (Ganzeboom, list with decimals) and prestige with the SIOPS-08, both assigned by three-digit ISCO-08 codes of the present or last job. Scores were standardised with the weighted mean and standard deviation of the sample. We report the change per standard deviation, adjusted for sex and age, and the difference between both gradients with a bootstrap interval of households. For [n] people, no job was known.

## References

S3 S4 S7
