## Question

How much of a gap between the means of two groups goes along with their characteristics, and how much remains between people who are alike in them?

## You need

Rows of people with an outcome, the group and the characteristics. Or, for both groups, the means and the coefficients of one regression each.

## You get

[Composition part with a contribution of each variable, and remaining part, in the unit of the outcome.]{C5 C6}

## Another method

Only groups and a yes/no outcome: [Kitagawa decomposition](primer:kitagawa-decomposition), without data on single people. [Many outcomes of yes or no: a version with logistic regression.]{C13}

## Formula

$$\bar y_A - \bar y_B = \sum_j (\bar x_{Aj} - \bar x_{Bj})\, b^*_j + \text{remaining part}$$

$b^*_j$ is the coefficient of A, of B or their average, from a regression in each group.

## In R

```r
# dt: rows of people. group: 1 or 2, outcome, weight, and the variables
f <- outcome ~ x1 + x2
stopifnot(!anyNA(dt), all(dt$weight > 0))
X <- model.matrix(f, dt)
# Means and coefficients of one group
side <- function(k) {
  r <- dt$group == k
  w <- dt$weight[r]
  b <- lm.wfit(X[r, ], dt$outcome[r], w)$coefficients
  list(b = b, mean = colSums(X[r, ] * w) / sum(w))
}
one <- side(1); two <- side(2)
# Contribution of each column with average coefficients
each <- (one$mean - two$mean) * (one$b + two$b) / 2
gap <- sum(one$mean * one$b) - sum(two$mean * two$b)
c(each[-1], composition = sum(each), remaining = gap - sum(each))
# Other choices: the coefficients of group 1 or of group 2
c(sum((one$mean - two$mean) * one$b), sum((one$mean - two$mean) * two$b))
# Interval: repeat with new samples of people from both groups, 500 times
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
