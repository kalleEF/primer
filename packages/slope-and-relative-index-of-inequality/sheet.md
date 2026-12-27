## Question

How far apart are top and bottom of a social ranking, in points and as a ratio?

## You need

A yes/no outcome, and three or more ordered groups with their sizes, such as education, or a rank for every person, as with income. For intervals: single persons, weights, clusters, strata.

## You get

SII: the gap between both ends of the ranking, in the unit of the outcome (0: no gradient). RII: their ratio (1: no gradient).

## Another method

Two groups: difference and ratio. [Groups without an order: mean difference from the population average.]{C51} [Economists often prefer the concentration index.]{C57} It starts with the worst off, so its sign turns round.

## Formula

$$x_j = \text{share of people in front} + \tfrac{1}{2}\,p_j \qquad \text{SII} = \text{bottom} - \text{top} \qquad \text{RII} = \frac{\text{bottom}}{\text{top}}$$

[$p_j$ is the share of group $j$ in the population, $x_j$ its rank]{C2}, from the top (0) to the bottom (1). Top and bottom are predictions of a regression for 0 and 1, $b$ is the coefficient of the rank. From a table of groups: `lm(value ~ rank, data = groups, weights = size)`.

| Model | SII | RII | Suits |
| :-- | :-- | :-- | :-- |
| Linear | $b$ | [bottom ÷ top]{C4} | SII: both ends within 0 to 100%; RII: also far from 0% |
| Poisson (log) | bottom − top | [$e^b$]{C6} | rare to medium outcomes |
| Logistic | bottom − top | bottom ÷ top | any outcome |

[After Pamuk, some texts call SII ÷ mean the RII]{C5} (0 without a gradient). Adjusted: `+ age`, logistic with `svypredmeans()` (explainer, box on age).

## In R

```r
# dt: people, nothing missing. outcome: 0/1. group: factor, top level first (for
# income: factor(-income)). weight: 1 if none. year: 1 if there is only one
library(data.table); library(survey)  # no clusters: ids = ~1, delete strata
stopifnot(is.factor(dt$group), dt$outcome %in% 0:1, !anyNA(dt))
groups <- dt[, .(size = sum(as.numeric(weight)),
  value = weighted.mean(outcome, weight)), keyby = .(year, group)]
groups[, rank := (cumsum(size) - size / 2) / sum(size), by = year]
dt[groups, on = c("year", "group"), rank := i.rank]; groups
design <- svydesign(ids = ~cluster, strata = ~paste(year, stratum), nest = TRUE,
  weights = ~weight, data = dt)  # same places in both years: strata = ~stratum
one <- subset(design, year == max(year)); dof <- degf(one) - 1  # one year
fit <- list(line = svyglm(outcome ~ rank, one),  # + age in each: skip ends
  log = svyglm(outcome ~ rank, one, family = quasipoisson()),
  logistic = svyglm(outcome ~ rank, one, family = quasibinomial()))
100 * c(SII = coef(fit$line)[["rank"]], confint(fit$line)["rank", ])
exp(c(RII = coef(fit$log)[["rank"]], confint(fit$log)["rank", ]))
# Exactly two years: change of the SII, the last coefficient (year times rank)
both <- if (uniqueN(dt$year) == 2) svyglm(outcome ~ factor(year) * rank, design)
if (!is.null(both)) print(100 * tail(cbind(coef(both), confint(both)), 1))
(ends <- lapply(fit, predict, type = "response", vcov = TRUE,
  data.frame(rank = 0:1, row.names = c("top", "bottom"))))
result <- function(x) c(coef(x), confint(x, df = dof))
100 * result(svycontrast(ends$logistic, quote(bottom - top)))  # SII
exp(result(svycontrast(ends$logistic, quote(log(bottom / top)))))  # RII
```

## Reading the result

"At the very bottom, the share is SII points higher and RII times as high as at the very top." [SII below 0 or RII below 1: the outcome is rarer at the bottom, or the ranking starts there.]{C3} [Counting the opposite changes the RII.]{C56} [When an outcome becomes rarer, the SII can fall while the RII rises]{C13}: report both. [More people with a high education can also raise the RII]{C17}: calculate with the group sizes of either year, and give both results.

## Typical mistakes

- Comparing reports with another direction or definition, or [two overlapping intervals.]{C69} [The product of year and rank tests the difference]{C59}, in the Poisson model with `exp()` as the ratio of both RIIs.
- [Reading $e^b$ of a logistic model as a ratio of shares: it is an odds ratio]{C10}, [which some articles call RII.]{C11}
- Not checking both ends of a model. [A line can pass 0 or 100 per cent]{C7}, [the log scale 100.]{C48}
- Showing the indices alone. [A gap at one end looks like an even gradient.]{C21}
- Dropping a small group at the end. [It pulls hard on the line.]{C52}

## In a paper

We ranked adults by education from the highest (0) to the lowest level (1), each group at the midpoint of its range. The slope index of inequality (percentage points) comes from a linear model, the relative index from a Poisson model with a log link, both with sample weights and design-based 95 per cent confidence intervals [and adjusted for age and sex]. Both compare the bottom with the top. Table 1 gives value and size per group.

## References

S2 S10 S16
