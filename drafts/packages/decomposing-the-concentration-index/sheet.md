## Question

How much of a concentration index goes along with each of several characteristics?

## You need

Rows of people with an outcome, a variable for the ranking such as income, and the characteristics.

## You get

[A contribution of each characteristic in units of the index, and a rest.]{C3} Together they give the index.

## Another method

A gap between two groups: [Oaxaca-Blinder decomposition](primer:oaxaca-blinder-decomposition). [If the characteristics also change the ranking: regression with the recentred influence function.]{C9}

## Formula

$$C = \sum_j \frac{b_j \bar x_j}{\mu}\, C_j + \text{rest}$$

$b_j$ coefficient, $\bar x_j$ mean and $C_j$ concentration index of the characteristic $j$, $\mu$ mean of the outcome.

## In R

```r
# dt: rows of people. outcome (yes/no as 1/0, or a number), income, weight, x
library(data.table)
stopifnot(!anyNA(dt), all(dt$weight > 0), is.numeric(dt$income),
  uniqueN(dt$outcome) > 2 || all(dt$outcome %in% 0:1))
X <- model.matrix(outcome ~ x1 + x2, dt)
parts <- function(r) {
  y <- dt$outcome[r]; w <- dt$weight[r]; income <- dt$income[r]
  # Rank: middle of the stretch that people with the same income cover
  g <- data.table(income, w)[, .(w = sum(w)), keyby = income]
  R <- ((cumsum(g$w) - g$w / 2) / sum(g$w))[match(income, g$income)]
  # Index of a column before the division by the mean of the outcome
  absolute <- function(x) 2 * sum(w * x * (R - 0.5)) / sum(w)
  mu <- sum(w * y) / sum(w); C <- absolute(y) / mu
  b <- lm.wfit(X[r, ], y, w)$coefficients[-1]
  part <- b * apply(X[r, -1, drop = FALSE], 2, absolute) / mu
  c(index = C, 100 * c(part, rest = C - sum(part)) / C)
}
n <- nrow(dt); result <- parts(1:n) # the index, then per cent of it
# Intervals from 500 new samples of people (with clusters: whole clusters)
draws <- replicate(500, parts(sample(n, replace = TRUE)))
cbind(result, t(apply(draws, 1, quantile, c(0.025, 0.975))))
```

## Reading the result

"[Characteristic] goes along with *part* of the index of *C*, in a model with [all characteristics]. If it were spread evenly over the incomes, with the same total, the index would be *C − part*."

## Typical mistakes

- [Income or the rank as a characteristic, and then praise for a small rest.]{C6}
- Single categories read alone. Add up the rows of a variable.
- Index and contributions from two versions of the index.
- [Contributions read as effects]{C7}, or as the change if the characteristic disappeared.

## In a paper

We decomposed the relative concentration index of [outcome] (Wagstaff et al. 2003) with a weighted linear model that contained [characteristics]. [For yes/no outcomes, a binomial model with identity link is an alternative.]{C5} Contributions are products of the share of the outcome and the concentration index of each characteristic. Income was not part of the model. Intervals come from a bootstrap (500 samples of the primary units of the survey).

## References

S1 S2 S3 S6
