## Question

How much of a gap between the means of two groups goes along with their characteristics, and how much remains between people who are alike in them?

## You need

Rows of people with an outcome, the group and the characteristics, at least 10 people of both groups in each category. Or, for both groups, the means and the coefficients of one regression each.

## You get

[Composition part with a contribution of each variable, and remaining part, in the unit of the outcome.]{C5 C6}

## Another method

Only groups and a yes/no outcome: [Kitagawa decomposition](primer:kitagawa-decomposition), without data on single people. [Outcomes of yes or no that are rare or very frequent: a version with logistic regression.]{C13}

## Formula

$$\bar y_A - \bar y_B = \sum_j (\bar x_{Aj} - \bar x_{Bj})\, b^*_j + \text{remaining part}$$

$b^*_j$ comes from a regression in each group. Coefficients of A: what would A gain or lose with the means of B? Of B: the reverse. Average: no direction. [Pooled: only with a variable for the group.]{C9}

## In R

```r
# dt: rows of people. group: 1 or 2, outcome, weight, and the variables
x <- c("x1", "x2")  # your variables
stopifnot(!anyNA(dt), all(dt$weight > 0))
X <- model.matrix(reformulate(x), dt)
# Number of columns of each variable: 1, or the categories minus 1
k <- sapply(x, function(v) ncol(model.matrix(reformulate(v), dt)) - 1)
# Means and coefficients for the row numbers r
side <- function(r) list(
  mean = colSums(X[r, ] * dt$weight[r]) / sum(dt$weight[r]),
  b = lm.wfit(X[r, ], dt$outcome[r], dt$weight[r])$coefficients)
parts <- function(r1, r2) {
  a <- side(r1); b <- side(r2); d <- a$mean - b$mean
  # Average coefficients. One contribution for each variable
  each <- d * (a$b + b$b) / 2
  gap <- sum(a$mean * a$b) - sum(b$mean * b$b)
  c(tapply(each[-1], factor(rep(x, k), x), sum), composition = sum(each),
    remaining = gap - sum(each),
    with_1 = sum(d * a$b), with_2 = sum(d * b$b)) # coefficients of 1 or of 2
}
r1 <- which(dt$group == 1); r2 <- which(dt$group == 2)
# Intervals from 500 new samples of people (with clusters: whole clusters)
draws <- replicate(500,
  parts(sample(r1, replace = TRUE), sample(r2, replace = TRUE)))
cbind(result = parts(r1, r2), t(apply(draws, 1, quantile, c(0.025, 0.975))))
```

## Reading the result

"*Composition* of the *gap* points go along with different [characteristics], [variable] contributes *each*. *Remaining* points are left between people who are alike in them."

## Typical mistakes

- [Reading single rows of the remaining part.]{C7}
- [Reading single categories. Add up the rows of a variable.]{C8}
- [A pooled regression without a variable for the group.]{C9}
- [Calling the composition part an effect]{C11}, or the remaining part discrimination.
- Variables that are a consequence of the outcome.

## In a paper

We decomposed the gap in [outcome] between A and B with the Oaxaca-Blinder method. The composition part uses average coefficients of both groups. Intervals come from a bootstrap (500 samples), and the appendix shows other coefficients.

## References

S1 S2 S6
