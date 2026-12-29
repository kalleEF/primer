## Question

Which measure of social position fits my question, and how do I compare gaps by different measures?

## You need

A reason why the position should matter. Rows of people with an outcome and two or more measures, each with a clear order from low to high.

## You get

A choice with a reason, the share of people without a value, and one gap from bottom to top for each measure.

## Another method

One measure alone: [slope index of inequality](primer:slope-and-relative-index-of-inequality), with intervals. No data on persons: [area deprivation](primer:area-deprivation).

## Formula

$$r_g = \text{share below group } g + \tfrac{1}{2}\,\text{share of } g, \qquad y = a - b\, r_g$$

$b$ is the gap between the bottom ($r = 0$) and the top ($r = 1$) of the ranking.

## In R

```r
# dt: rows of people. outcome (0/1 or a number), weight,
# and measures as numbers that rise from low to high
library(data.table)
m <- c("education", "income")
# People without a value, for each measure
colMeans(is.na(dt[, m, with = FALSE]))
d <- na.omit(dt[, c("outcome", "weight", m), with = FALSE])
# Middle of each group in the ranking from 0 to 1
middle <- function(x, w) {
  size <- tapply(w, x, sum) / sum(w)
  as.numeric((cumsum(size) - size / 2)[as.character(x)])
}
# Gap from bottom to top: each measure alone, then all in one model
gaps <- function(d) {
  r <- sapply(m, function(k) middle(d[[k]], d$weight))
  slope <- function(x) -lm.wfit(cbind(1, x), d$outcome, d$weight)$coef[-1]
  c(alone = apply(r, 2, slope), one_model = slope(r))
}
gaps(d)
# Intervals: 500 new samples of people
draws <- replicate(500, gaps(d[sample(.N, replace = TRUE)]))
apply(draws, 1, quantile, c(0.025, 0.975))
```

## Reading the result

"By [measure], the outcome is *gap* points more frequent at the bottom than at the top. Among people alike in [other measure], it is *gap* points."

## Typical mistakes

- [Treating the measures as if one could stand for the other.]{C13}
- Comparing ends of groups with different sizes.
- [Using occupation for people who have no job.]{C4}
- Reading the gap at the same income as the whole gap by education.
- Choosing the measure after a look at the results.

## In a paper

We measured social position by [measure], because [reason]. [Second measure] is shown for comparison. We compared both with the slope index of inequality among people with a value in both (n = …), with intervals from a bootstrap (500 samples). X per cent had no value.

## References

S1 S2 S3
