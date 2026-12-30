## Question

How far apart are two groups, in points and as a ratio, and has the gap changed?

## You need

A yes/no outcome or a rate, and two groups chosen before the analysis, with ten or more cases each. For intervals: standard errors, or single persons with weights and clusters. A rate with $D$ cases has a standard error of about rate ÷ $\sqrt{D}$.

## You get

[Difference: how many more of 100 are affected. Unit of the outcome, 0 is no inequality.]{C5} [Ratio: how many times as frequent it is. No unit, 1 is no inequality.]{C6}

## Another method

All ordered groups at once: [slope and relative index of inequality](primer:slope-and-relative-index-of-inequality), or the [concentration index](primer:concentration-index).

## Formula

$$\text{difference} = p_1 - p_0 \qquad \text{ratio} = \frac{p_1}{p_0} \qquad p_0 = \frac{\text{difference}}{\text{ratio} - 1}$$

$p_1$ is the group that is worse off, $p_0$ the other one. Standard errors: $\sqrt{\text{SE}_1^2 + \text{SE}_0^2}$ for the difference, $\sqrt{(\text{SE}_1/p_1)^2 + (\text{SE}_0/p_0)^2}$ for the logarithm of the ratio. [The interval of the ratio is calculated on the log scale.]{C14} From a published interval of a ratio: SE = (ln upper − ln lower) ÷ 3.92. [These formulas need two independent samples.]{C20} The change between two years adds the squared SE of both years.

| Both groups | Difference | Ratio |
| :-- | :-- | :-- |
| fall by the same points | stays | rises |
| fall by the same percentage | falls | stays |

## In R

```r
# dt: people. outcome: 0/1, group, year, weight, cluster (weight 1 and
# cluster .I if there are none)
library(data.table); library(survey)
stopifnot(!anyNA(dt), all(dt$outcome %in% 0:1), all(dt$weight > 0))
dt[, .(n = .N, share = weighted.mean(outcome, weight)), keyby = .(year, group)]
two <- dt[group %in% c("low", "high")]  # your two groups
two[, worse := as.numeric(group == "low")]  # 1: worse off
# The same people twice (a panel): no strata, ids = ~person or the drawn areas
design <- svydesign(ids = ~cluster, strata = ~year, weights = ~weight,
  data = two, nest = TRUE)
last <- subset(design, year == max(year))
points <- svyglm(outcome ~ worse, last)
ratio <- svyglm(outcome ~ worse, last, family = quasipoisson())
100 * c(difference = coef(points)[[2]], confint(points)[2, ])
exp(c(ratio = coef(ratio)[[2]], confint(ratio)[2, ]))
# Exactly two years: change of the difference, and ratio of both ratios
stopifnot(uniqueN(two$year) == 2)
f <- outcome ~ worse * factor(year)
m <- svyglm(f, design); r <- svyglm(f, design, family = quasipoisson())
100 * c(change = coef(m)[[4]], confint(m)[4, ])
exp(c(change = coef(r)[[4]], confint(r)[4, ]))
```

## Reading the result

"Of 100 people in the first group, *difference* more are affected, *ratio* times as many as in the second." [If an outcome becomes rarer in both groups, the difference can fall while the ratio rises.]{C8} Report both with the shares.

## Typical mistakes

- "Per cent more" for a difference in points.
- A ratio without the level, or without the side that is counted: [the healthy give another ratio]{C11}.
- [Comparing two overlapping intervals]{C15}: the change needs its own.
- Choosing groups, side or measure after the result.
- Groups of different age: [standardise both](primer:age-standardisation), or compare within age groups.

## In a paper

We compared [outcome] between people with low and high education as a difference in percentage points and as a ratio, with 95 per cent confidence intervals from linear and Poisson regression with sample weights and design-based standard errors. The product of education and year tests the change. Table 1 shows shares and sizes of all groups.

## References

S3 S4 S8
