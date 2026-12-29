## Question

How do people with little and with much money differ in health, if households of different size are made comparable?

## You need

The disposable income of the household, the number of its members aged 14 or older and under 14, an outcome for each person, and weights if there are any. Members of one household need a common number.

## You get

An income that counts for each member, fifths of people, the gap in the outcome between the lowest and the highest fifth, and the same gap under a second rule.

## Another method

Without cutting the row into fifths: the [concentration index](primer:concentration-index). For poverty: the share of people [below 60 per cent of the median]{C7}.

## Formula

$$e_\text{modified} = \frac{Y}{1 + 0.5\,(A - 1) + 0.3\,K} \qquad e_\text{root} = \frac{Y}{\sqrt{A + K}}$$

$Y$ disposable income of the household, $A$ members aged 14 or older, $K$ children under 14.

## In R

```r
# dt: one row per person. household, income (net, of the household), adults (14
# or older), children (under 14), outcome (0/1 or a number), weight
library(data.table)
dt <- dt[!is.na(income)]  # report how many people this leaves out
dt[, modified := round(income / (1 + 0.5 * (adults - 1) + 0.3 * children), 2)]
dt[, root := round(income / sqrt(adults + children), 2)]
gap <- function(d, rule) {
  # Place in the row of people. Equal incomes share the middle of their range
  row <- data.table(x = d[[rule]], w = d$weight)[, .(w = sum(w)), keyby = x]
  row[, place := (cumsum(w) - w / 2) / sum(w)]
  p <- row$place[match(d[[rule]], row$x)]
  # Weighted mean of the outcome in the lowest minus the highest fifth
  m <- function(k) weighted.mean(d$outcome[k], d$weight[k], na.rm = TRUE)
  m(p <= 0.2) - m(p > 0.8)
}
both <- function(d) c(modified = gap(d, "modified"), root = gap(d, "root"))
both(dt)
# Intervals from 500 new samples of whole households
ids <- unique(dt$household)
setkey(dt, household)
new <- function() dt[.(sample(ids, replace = TRUE)), allow.cartesian = TRUE]
draws <- replicate(500, both(new()))
apply(draws, 1, quantile, c(0.025, 0.975))
```

## Reading the result

"In the lowest income fifth, [outcome] is *modified* points more frequent than in the highest. With the square root in place of the modified OECD scale, the gap is *root* points."

## Typical mistakes

- [Naming no scale, or choosing it after a look at the results.]{C5}
- Counting households in place of people when the fifths are formed.
- [Comparing numbers per 1,000 euros between two scales.]{C9}
- Leaving out people without a stated income in silence.
- [Reading the gap as what more money would do: health has an influence on income as well.]{C27}

## In a paper

We used the disposable income of the household, divided by the modified OECD scale, and formed fifths of all persons. The [N] per cent without a stated income are described separately. We report the difference between the lowest and the highest fifth with intervals from a bootstrap of households (500 samples), and repeated the analysis with the square root scale.

## References

S1 S2 S4
