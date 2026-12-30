## Question

A lower group has more harm from something, although it is not exposed to it more on average. How much of the gap is left when people with the same exposure are compared?

## You need

Two groups, the level of exposure, events, and time of observation. Better still: former exposure, extremes, and the pattern in time.

## You get

[Ratios of the rates at each level of exposure]{C4}, the gap now, and the gap with equal exposure, in events per 1,000 person-years.

## Another method

[Four parts of a gap](primer:differential-exposure-and-vulnerability), if the exposure is yes or no. A regression with exposure and companions, if there is one row for each person.

## Formula

$$G_{\text{equal}} = \sum_k p_{k0}\,(r_{k1} - r_{k0}) \qquad h = D \log_2 R$$

$p_{k0}$: share of level $k$ in the higher group, $r_{k1}, r_{k0}$: rates of the lower and the higher group. $h$: exposure that would have to be hidden, if harm doubles with every $D$ units and the lower group has $R$ times the harm.

## In R

```r
# dt: one row per level and group: events, years, level, lower (1/0)
library(data.table)
w <- dcast(dt, level ~ lower, value.var = c("events", "years"))
# Ratio of the rates at each level, with its 95 per cent interval
w[, ratio := (events_1 / years_1) / (events_0 / years_0)]
w[, se := sqrt(1 / events_1 + 1 / events_0)]
w[, .(level, ratio, from = ratio * exp(-1.96 * se),
  to = ratio * exp(1.96 * se))]
# Gap now, and gap with the exposure of the higher group
gaps <- function(e0, e1) {
  r0 <- 1000 * e0 / w$years_0
  r1 <- 1000 * e1 / w$years_1
  p0 <- w$years_0 / sum(w$years_0)
  p1 <- w$years_1 / sum(w$years_1)
  c(now = sum(p1 * r1) - sum(p0 * r0), equal = sum(p0 * (r1 - r0)))
}
# 95 per cent intervals: 5,000 new sets of counts
n <- nrow(w)
new <- replicate(5000, gaps(rpois(n, w$events_0), rpois(n, w$events_1)))
cbind(gaps(w$events_0, w$events_1),
  t(apply(new, 1, quantile, c(0.025, 0.975))))
```

## Reading the result

"At the same reported level, the rate was *x* to *y* times as high in the lower group. With equal exposure, a gap of *z* per 1,000 person-years would be left."

## Typical mistakes

- Two groups are compared by their average alone.
- [Former drinkers are counted with people who never drank.]{C29}
- ["Explains 4 per cent" is calculated from the whole ratio, and not from the part above 1.]{C31}
- The outcome has many other causes, and the whole gap is ascribed to alcohol.

## In a paper

We compared rates of [outcome] between [groups] within levels of reported exposure. We then standardised the lower group to the exposure of the higher group. Intervals come from 5,000 Poisson draws. Under-reporting would have to exceed [*h*] units per week in the lower group to account for the remaining difference.

## References

S1 S2 S3
