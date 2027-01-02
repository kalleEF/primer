## Question

How do people with little and with much education differ, and has this changed between two periods?

## You need

The highest certificate from school and training, sorted into levels: low (ISCED 0 to 2), medium (3 and 4: dual training, Abitur), high (5 to 8: Meister, bachelor). The year of birth, an outcome, weights, a number for each person. Adults from 25 on. For children, the parents.

## You get

For each period: the average of all, the size of the lowest level, the gap between the outer levels, and the slope index of inequality with ranks inside birth cohorts. Then the changes with intervals.

## Another method

Years of schooling, [if the outcome changes evenly from year to year]{C9}. Relative gaps and complex samples: [slope and relative index of inequality](primer:slope-and-relative-index-of-inequality).

## Formula

$$\text{rank}_k = \sum_{j<k} s_j + \frac{s_k}{2} \qquad \text{bottom to top} = \hat y(0) - \hat y(1)$$

[$s_k$ is the share of the level $k$ in its birth cohort, sorted from the lowest level.]{C30} $\hat y$ is the line of the outcome over the rank.

## In R

```r
# dt: people of one sex. outcome (0/1), level (factor, lowest first), weight,
# period (2004 and 2014), cohort (5 * (born %/% 5)), id (person or cluster)
library(data.table); stopifnot(!anyNA(dt), is.numeric(dt$period))
stopifnot(uniqueN(dt$period) == 2, table(dt$period, dt$level) > 0)
gaps <- function(d) {
  # Rank: middle of the range that a level covers in its cohort
  p <- d[, .(w = sum(weight)), keyby = .(cohort, level)]
  p[, rank := (cumsum(w) - w / 2) / sum(w), by = cohort]
  d <- p[d, on = .(cohort, level)][, k := as.integer(level)]
  g <- d[, .(average = weighted.mean(outcome, weight),
    share_lowest = weighted.mean(k == 1, weight),
    certificates = weighted.mean(outcome[k == 1], weight[k == 1]) -
      weighted.mean(outcome[k == max(k)], weight[k == max(k)]),
    # Slope index of inequality: the line at 0 minus the line at 1
    bottom_to_top = -lm.wfit(cbind(1, rank), outcome, weight)$coef[[2]]),
    keyby = period]
  m <- 100 * as.matrix(g, rownames = "period")
  rbind(m, later_minus_earlier = m[2, ] - m[1, ])
}
gaps(dt)
# Interval of the change: samples of persons (or clusters), all rows
one <- function() gaps(dt[.(id = sample(unique(dt$id), replace = TRUE)),
  on = "id", allow.cartesian = TRUE])["later_minus_earlier", ]
apply(replicate(1000, one()), 1, quantile, c(0.025, 0.975))
```

## Reading the result

"The gap in [outcome] between the lowest and the highest level grew by *certificates* points (*from* to *to*). The share of the lowest level fell from *x* to *y* per cent. From the bottom to the top, the change was *bottom_to_top* points (*from* to *to*)."

## Typical mistakes

- [Comparing certificates over time without their sizes.]{C3}
- Ranking all ages together without age in the model: older people have lower certificates and more illness.
- Trusting the line alone. If a small group stands far off, show all levels.
- [Reading a rank as if the people behind it had stayed the same.]{C11}
- Asking for the school certificate only.

## In a paper

Education was the highest certificate from school and training, in [levels] of ISCED 2011. We ranked people within five-year birth cohorts and sex. We report all levels with their sizes, the gap between the outer levels, and the slope index of inequality, with bootstrap intervals (1,000 samples of persons).

## References

S1 S11 S15
