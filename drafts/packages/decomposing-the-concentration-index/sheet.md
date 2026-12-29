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
# dt: rows of people. outcome, income, weight, and the characteristics
f <- outcome ~ x1 + x2
stopifnot(!anyNA(dt), all(dt$weight > 0))
# Rank: middle of the stretch that people with the same income cover
line <- dt[, .(w = sum(weight)), keyby = income]
line[, rank := (cumsum(w) - w / 2) / sum(w)]
dt[line, rank := i.rank, on = "income"]
# Index of a variable before the division by the mean of the outcome
absolute <- function(x) dt[, 2 * sum(weight * x * (rank - 0.5)) / sum(weight)]
mu <- dt[, weighted.mean(outcome, weight)]
C <- absolute(dt$outcome) / mu
# Coefficients and columns without the intercept
b <- coef(lm(f, dt, weights = weight))[-1]
part <- b * apply(model.matrix(f, dt)[, -1], 2, absolute) / mu
c(C = C, part, rest = C - sum(part))
round(100 * c(part, rest = C - sum(part)) / C)
# Interval: repeat all lines with new samples of people, 500 times
```

## Reading the result

"[Characteristic] goes along with *part* of the index of *C*, in a model with [all characteristics]. If it were spread evenly over the incomes, with the same total, the index would be *C − part*."

## Typical mistakes

- [Income or the rank as a characteristic, and then praise for a small rest.]{C6}
- Single categories read alone. Add up the rows of a variable.
- [Contributions read as effects]{C7}, or as the change if the characteristic disappeared.
- [Probit models with contributions that depend on the category left out.]{C5}

## In a paper

We decomposed the concentration index of [outcome] with a linear model that contained [characteristics]. Contributions are products of the share of the outcome and the concentration index of each characteristic. Income was not part of the model. Intervals come from a bootstrap (500 samples).

## References

S1 S2 S3
