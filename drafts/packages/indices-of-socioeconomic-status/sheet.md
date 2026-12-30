## Question

How does an outcome change along an index of socioeconomic status, and does one of its parts show a steeper gradient?

## You need

Rows of people with points from 1 to 7 for education, occupation and income, an outcome, sex, age and weights. For the points: a published version of an index.

## You get

The outcome in the low, medium and high group, [the change per standard deviation of the index and of each part]{C1}, and the index minus each part with an interval.

## Another method

[Slope index of inequality](primer:slope-and-relative-index-of-inequality) or [concentration index](primer:concentration-index) for index and parts: both allow for groups of different sizes.

## Formula

$$\text{index} = p_{\text{education}} + p_{\text{occupation}} + p_{\text{income}}, \qquad 3 \le \text{index} \le 21$$

A high score means a high position. Low status is the lowest fifth of the people, high status the highest fifth.

## In R

```r
# dt: rows of people. edu, job, inc: points from 1 (low) to 7, outcome (1/0 or
# a number), sex, age, weight, cluster
library(data.table)
dt[, index := edu + job + inc]
# People without an index: how many, and is their outcome another one?
dt[, .(people = .N, outcome = weighted.mean(outcome, weight)),
  keyby = .(no_index = is.na(index))]
full <- dt[!is.na(index)]; m <- c("index", "edu", "job", "inc")
# Distance from the weighted mean in standard deviations
z <- function(x, w) {
  d <- x - weighted.mean(x, w)
  d / sqrt(weighted.mean(d^2, w))
}
full[, (m) := lapply(.SD, z, w = weight), .SDcols = m]
compare <- function(d) {
  b <- sapply(m, function(v) coef(lm(reformulate(c(v, "sex", "age"),
    "outcome"), d, weights = weight))[[2]])
  c(b, minus = b[["index"]] - b[-1]) # index minus each part
}
# Intervals from 500 new samples of whole clusters, such as households
setkey(full, cluster); k <- unique(full$cluster)
draws <- replicate(500, compare(
  full[.(sample(k, replace = TRUE)), allow.cartesian = TRUE]))
cbind(result = compare(full), t(apply(draws, 1, quantile, c(0.025, 0.975))))
```

## Reading the result

"[Outcome] was *x* points less frequent per standard deviation of the index. Along education alone, it was *y* points, a difference of *d* (interval)."

## Typical mistakes

- [An index used to find reasons or target groups.]{C11}
- Index and parts compared among different people or with groups of different sizes.
- [People without an income left out without a word.]{C15}
- "Socioeconomic status was measured with an index", without its version and points.

## In a paper

Socioeconomic status was measured with an index of education, occupational status and net equivalent income (each 1 to 7 points, following Lampert et al. 2013). The lowest and highest fifth formed the groups of low and high status. We compared gradients per standard deviation of the index and of its parts among the same people, with bootstrap intervals. For [n] people ([x] per cent), a part was missing; the appendix compares them with the others.

## References

S1 S2 S4
