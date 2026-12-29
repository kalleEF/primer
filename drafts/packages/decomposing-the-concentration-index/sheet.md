## Question

How much of a concentration index goes along with each of several characteristics?

## You need

Rows of people with an outcome, a variable for the ranking such as income, and the characteristics, with at least 10 people in each category.

## You get

[A contribution of each characteristic in units of the index, and a rest.]{C3} Together they give the index. The same in per cent.

## Another method

A gap between two groups: [Oaxaca-Blinder decomposition](primer:oaxaca-blinder-decomposition). [If the characteristics also change the ranking: regression with the recentred influence function.]{C24}

## Formula

$$C = \sum_j \frac{b_j \bar x_j}{\mu}\, C_j + \text{rest}$$

$b_j$ coefficient, $\bar x_j$ mean and $C_j$ concentration index of the characteristic $j$, $\mu$ mean of the outcome.

## In R

```r
# dt: rows of people with outcome (yes/no as 1/0, or a number), weight, your
# variables, and income for the ranking: a low value = worse off
library(data.table); x <- c("x1", "x2") # your variables
stopifnot(!anyNA(dt), dt$weight > 0, dt$outcome >= 0, is.numeric(dt$income),
  uniqueN(dt$outcome) > 2 || all(dt$outcome %in% 0:1))
X <- model.matrix(reformulate(x), dt)
# Number of columns of each variable: 1, or the categories minus 1
k <- sapply(x, function(v) ncol(model.matrix(reformulate(v), dt)) - 1)
parts <- function(r) {
  y <- dt$outcome[r]; w <- dt$weight[r]; income <- dt$income[r]
  # Rank: middle of the stretch that people with the same income cover
  g <- data.table(income, w)[, .(w = sum(w)), keyby = income]
  R <- ((cumsum(g$w) - g$w / 2) / sum(g$w))[match(income, g$income)]
  # Index of a column, divided by the mean of the outcome
  index <- function(v) 2 * sum(w * v * (R - 0.5)) / sum(w * y)
  each <- lm.wfit(X[r, ], y, w)$coefficients * apply(X[r, ], 2, index)
  # One number for each variable, then the same in per cent of the index
  part <- c(tapply(each[-1], factor(rep(x, k), x), sum),
    rest = index(y) - sum(each[-1]))
  c(C = index(y), part, per_cent = 100 * part / index(y))
}
# Intervals from 500 new samples of people (with clusters: whole clusters)
n <- nrow(dt); draws <- replicate(500, parts(sample(n, replace = TRUE)))
cbind(result = parts(1:n), t(apply(draws, 1, quantile, c(0.025, 0.975))))
```

## Reading the result

"[Characteristic] goes along with *part* of the index of *C*, in a model with [all characteristics]. If it were spread evenly over the incomes, with the same total, the index would be *C − part*."

## Typical mistakes

- [Income or the rank as a characteristic, and then praise for a small rest.]{C6}
- Single categories read alone. Add up the rows of a variable.
- Index and contributions from two versions of the index.
- [Contributions read as effects]{C7}, or as the change if the characteristic disappeared.

## In a paper

We decomposed the relative concentration index of [outcome] (Wagstaff et al. 2003, *Journal of Econometrics* 112:207–223) with a weighted linear model that contained [characteristics]. [For yes/no outcomes, a binomial model with identity link is an alternative.]{C5} Contributions are products of the share of the outcome and the concentration index of each characteristic. Income was not part of the model. Intervals come from a bootstrap (500 new samples of [people, or of the primary units of the survey]).

## References

S12 S2 S3 S6
