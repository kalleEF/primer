## Question

How much of a difference between two rates goes along with the mix of people, and how much with the rates within the groups?

## You need

Shares and rates of the same groups in two populations. No data on single people. For intervals: rows of people for a bootstrap.

## You get

[Composition part and rate part, in the unit of the outcome. Together they give the whole difference.]{C4}

## Another method

Many variables or outcomes on a scale: [Oaxaca-Blinder decomposition](primer:oaxaca-blinder-decomposition). [For groups and a yes/no outcome, both agree if they use the same weights.]{C6}

## Formula

$$R_A - R_B = \sum_k (s_{Ak} - s_{Bk})\,\bar r_k + \sum_k (r_{Ak} - r_{Bk})\,\bar s_k$$

$s$ shares and $r$ rates of the groups $k$, $\bar r_k$ and $\bar s_k$ averages of both populations. [The rate part is the difference of two rates that are standardised to the average composition.]{C5}

## In R

```r
# dt: people. population: "A" or "B", group, outcome (0/1 or a number), weight
library(data.table)
stopifnot(!anyNA(dt), all(table(dt$group, dt$population) > 0))
# Shares and rates of every group: look at them, and print them in the appendix
dt[, .(n = sum(weight), rate = weighted.mean(outcome, weight)),
  keyby = .(population, group)][, share := n / sum(n), by = population][]
split_gap <- function(d) {
  g <- d[, .(n = sum(weight), rate = sum(weight * outcome) / sum(weight)),
    keyby = .(population, group)]
  g[, share := n / sum(n), by = population]
  w <- dcast(g, group ~ population, value.var = c("share", "rate"))
  # Difference of one side times the average of the other side
  w[, c(total = sum(share_A * rate_A) - sum(share_B * rate_B),
    composition = sum((share_A - share_B) * (rate_A + rate_B) / 2),
    rates = sum((rate_A - rate_B) * (share_A + share_B) / 2),
    # Other weights: the composition part with the rates of A or of B
    with_A = sum((share_A - share_B) * rate_A),
    with_B = sum((share_A - share_B) * rate_B))]
}
# Intervals from 500 new samples of people (with clusters: draw whole clusters)
draws <- replicate(500,
  split_gap(dt[, .SD[sample(.N, replace = TRUE)], by = population]))
parts <- split_gap(dt)
cbind(estimate = parts, t(apply(draws, 1, quantile, c(0.025, 0.975))))
```

## Reading the result

"*Composition* of the *total* points go along with the different [education] of both populations, *rates* remain at the same [education]." With different signs, give points and no percentages.

## Typical mistakes

- "Explained by" or "because of": the parts describe.
- Reading the composition row of a single group.
- Hiding that other weights change the result.
- Coarse groups that differ inside.
- Calling the rate part by one name, such as "care" or "discrimination".

## In a paper

We decomposed the difference in [outcome] between A and B with Kitagawa's method into a part that goes along with [education] and a part within its levels. The weights are averages of both populations. Intervals come from a bootstrap (500 samples), and the appendix shows the shares and rates of all groups and other weights.

## References

S1 S2 S3
