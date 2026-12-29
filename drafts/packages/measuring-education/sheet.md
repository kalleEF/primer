## Question

How do people with little and with much education differ, and has this changed between years or generations?

## You need

The highest certificate from school and from training, sorted into levels, the year of birth, an outcome, and weights if there are any. Adults from the age of 25 or 30 on. For children, the education of the parents.

## You get

The size of each level, the gap between the lowest and the highest level, and the gap from the bottom to the top of the birth cohorts.

## Another method

Years of schooling, [if the outcome changes evenly from year to year]{C9}. All rankings, relative gaps and intervals for complex samples: [slope and relative index of inequality](primer:slope-and-relative-index-of-inequality).

## Formula

$$\text{place}_k = \sum_{j<k} s_j + \frac{s_k}{2} \qquad \text{bottom to top} = \hat y(0) - \hat y(1)$$

$s_k$ share of the level $k$ in its birth cohort, sorted from the lowest level, $\hat y$ the line of the outcome over the place.

## In R

```r
# dt: people of one sex. outcome (0/1 or a number), group (level of education as
# a factor, lowest first), cohort (years of birth), weight
library(data.table)
stopifnot(is.factor(dt$group), !anyNA(dt), all(dt$weight > 0))
gaps <- function(d) {
  # Place: middle of the range that a level covers in its cohort
  p <- d[, .(w = sum(weight)), keyby = .(cohort, group)]
  p[, place := (cumsum(w) - w / 2) / sum(w), by = cohort]
  x <- p$place[match(paste(d$cohort, d$group), paste(p$cohort, p$group))]
  # Average of each level, then the size of the lowest level and both gaps
  y <- tapply(d$weight * d$outcome, d$group, sum) /
    tapply(d$weight, d$group, sum)
  c(share_lowest = d[, sum(weight[group == levels(group)[1]]) / sum(weight)],
    certificates = y[[1]] - y[[length(y)]],
    bottom_to_top = -lm.wfit(cbind(1, x), d$outcome, d$weight)$coef[[2]])
}
gaps(dt)
# Intervals from 500 new samples of people (with clusters: whole clusters)
draws <- replicate(500, gaps(dt[sample(.N, replace = TRUE)]))
apply(draws, 1, quantile, c(0.025, 0.975))
# Two periods: gaps() and new samples in each of them, then the difference
```

## Reading the result

"Between low and high education, [outcome] differs by *certificates* points. *Share* per cent have low education. From the bottom to the top of the birth cohorts, the difference is *bottom to top* points."

## Typical mistakes

- [Comparing certificates over time without their sizes.]{C3}
- Ranking all ages together: older people have lower certificates and more illness.
- [Reading a rank as if the people behind it had stayed the same.]{C11}
- Asking for the school certificate only.
- [Reporting low against high education across countries, although the groups differ in size.]{C7}

## In a paper

Education was measured by the highest certificate from school and training and grouped by ISCED 2011 into [levels]. We ranked people within five-year birth cohorts and sex, and report the difference between the lowest and the highest level with the size of each level, and the difference from the bottom to the top of the ranking. Intervals come from a bootstrap (500 samples).

## References

S1 S2 S3
