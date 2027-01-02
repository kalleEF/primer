## Question

How do people with little and with much money differ in health, if households of different size are made comparable?

## You need

The disposable income of the household, for the last month or a full year. The number of its members aged 14 or older and under 14. Age, outcome and weight for each person, and a common number for each household. For older people also wealth, at least whether they own their home.

## You get

The share of people without a stated income. Then the gap in the outcome between the lowest and the highest income fifth at the same age, under two rules, and the difference of both, with intervals.

## Another method

Without cutting the row into fifths: the [concentration index](primer:concentration-index). For poverty: the share of people [below 60 per cent of the median]{C7}.

## Formula

$$e_\text{modified} = \frac{Y}{1 + 0.5\,(A - 1) + 0.3\,K} \qquad e_\text{root} = \frac{Y}{\sqrt{A + K}}$$

$e$ equivalised income of each member, $Y$ disposable income of the household, $A$ members aged 14 or older, $K$ children under 14.

## In R

```r
# dt: one row per person. household, income (net, of the household; NA if not
# stated, never a code), adults (14+), children, age, outcome (0/1), weight
library(data.table)
stopifnot(!anyNA(dt[, .(household, adults, children, age, weight)]))
dt[, 100 * sum(weight[is.na(income)]) / sum(weight)]  # per cent without income
dt <- dt[!is.na(income)][, ages := cut(age, c(-1, seq(24, 74, 10), 120))]
gap <- function(d, needs) {  # lowest minus highest fifth, by age, then averaged
  e <- round(d$income / needs, 2)  # cents, so that equal incomes share a place
  r <- data.table(e, w = d$weight)[, .(w = sum(w)), keyby = e]
  f <- (1 + floor(5 * (cumsum(r$w) - r$w / 2) / sum(r$w)))[match(e, r$e)]
  g <- data.table(d[, .(ages, outcome, weight)], f)[!is.na(outcome), .(
    w = sum(weight), gap = weighted.mean(outcome[f == 1], weight[f == 1]) -
      weighted.mean(outcome[f == 5], weight[f == 5])), by = ages]
  100 * weighted.mean(g$gap, g$w)
}
gaps <- function(d) {  # modified OECD scale, square root, and the difference
  a <- gap(d, 1 + 0.5 * (d$adults - 1) + 0.3 * d$children)
  b <- gap(d, sqrt(d$adults + d$children))
  c(modified = a, root = b, difference = b - a)
}
new <- function() dt[data.table(household = sample(unique(dt$household),
  replace = TRUE)), on = "household", allow.cartesian = TRUE]
b <- replicate(1000, gaps(new()))  # new samples of whole households
cbind(gaps(dt), t(apply(b, 1, quantile, c(0.025, 0.975))))
```

## Reading the result

"At the same age, [outcome] is *modified* points more frequent in the lowest than in the highest income fifth (*from* to *to*). With the square root in place of the modified OECD scale, the gap is *root* points, a difference of *difference* (*from* to *to*)."

## Typical mistakes

- [Naming no scale, or choosing it after a look at the results.]{C5}
- Comparing fifths with people of different ages.
- Counting households in place of people when the fifths are formed.
- [Comparing numbers per 1,000 euros between two scales.]{C9}
- [Reading the gap as what more money would do: health has an influence on income as well.]{C27}

## In a paper

We divided the disposable income of the household by the modified OECD scale and formed fifths of all persons. *No income* per cent did not state an income and are described separately. We report the difference between the lowest and the highest fifth, standardised for age, with intervals from a bootstrap of households (1,000 samples), and repeated the analysis with the square root scale.

## References

S1 S2 S4
