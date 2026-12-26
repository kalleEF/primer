## Question

How far apart are the top and the bottom of a social ranking, in points and as a ratio?

## You need

A yes/no outcome, three or more ordered groups with their sizes, such as education, or a rank for every person, as with income. For intervals: one row per person, with weights, clusters and strata.

## You get

SII: the gap between both ends of the ranking, in the unit of the outcome (0: no gradient). RII: their ratio (1: no gradient).

## Another method

Two groups: difference and ratio. [Groups without an order: for example the mean difference from the population average.]{C51} [Economists often prefer the concentration index.]{C57}

## Formula

$$x_j = \text{share of people in front} + \tfrac{1}{2}\,p_j \qquad \text{SII} = \text{bottom} - \text{top} \qquad \text{RII} = \frac{\text{bottom}}{\text{top}}$$

[$p_j$ is the share of group $j$ in the population, $x_j$ its rank]{C2}, here from the top (0) to the bottom (1). A regression on the rank gives top and bottom, its predictions for 0 and 1. Each group counts with its share $p_j$: with a table of groups, use `lm(value ~ rank, weights = share)`. $b$ is the coefficient of the rank.

| Model | SII | RII | Suits |
| :-- | :-- | :-- | :-- |
| Linear | $b$ | [bottom ÷ top]{C4} | SII: possible ends; RII: ends far from 0% |
| Log scale (Poisson) | bottom − top | [$e^b$]{C6} | rare to medium outcomes |
| Logistic | bottom − top | bottom ÷ top | any outcome |

[After Pamuk, some texts call SII ÷ mean the RII]{C5} (0 without a gradient).

## In R

```r
# dt: a data.table of people. outcome: 0 or 1. group: a factor, top level first.
library(data.table); library(survey)  # missing values: script of the practice
stopifnot(is.factor(dt$group), dt$outcome %in% 0:1, !anyNA(dt))  # one year only
groups <- dt[, .(share = sum(weight), value = weighted.mean(outcome, weight)),
  keyby = group][, share := share / sum(share)]  # no weights: dt[, weight := 1]
groups[, rank := cumsum(share) - share / 2][]  # look at the groups first
dt[groups, on = "group", rank := i.rank]
design <- svydesign(ids = ~cluster, strata = ~stratum, weights = ~weight,
  data = dt, nest = TRUE)  # no clusters: ids = ~1, delete strata = ~stratum
line <- svyglm(outcome ~ rank, design)  # adjusted: + age in all three models
curve_model <- svyglm(outcome ~ rank, design, family = quasipoisson())
logistic <- svyglm(outcome ~ rank, design, family = quasibinomial())
100 * c(SII = coef(line)[["rank"]], confint(line)["rank", ])
exp(c(RII = coef(curve_model)[["rank"]], confint(curve_model)["rank", ]))
sapply(list(line, curve_model, logistic), predict, data.frame(rank = 0:1),
  type = "response")  # unadjusted: top and bottom of each model
```

## Reading the result

"At the very bottom, the share is SII points higher and RII times as high as at the very top." [SII below 0 or RII below 1: the outcome is rarer at the bottom, or the ranking starts there.]{C3} [Counting the opposite, such as not smoking, changes the RII]{C56}, so name the side. [When an outcome becomes rarer, the SII can fall while the RII rises]{C13}: report both. [The RII can also rise because more people have a high education.]{C17} To check, give both years the group sizes of the first, then of the second. [Draw ratios on a logarithmic axis.]{C50}

## Typical mistakes

- Comparing reports with another direction or definition of the indices.
- [Reading $e^b$ of a logistic model as a ratio of shares.]{C10} It is an odds ratio, [and some articles call it RII.]{C11}
- Trusting a model without checking both ends. [A line can pass 0 or 100 per cent]{C7}, [the log scale 100.]{C48}
- Showing the indices alone. [A gap at one end looks like an even gradient.]{C21}
- Dropping a small group at the end. [It pulls hard on the line.]{C52}

## In a paper

We ranked adults by education from the highest (0) to the lowest level (1), each group at the midpoint of its share in the population. The slope index of inequality (in percentage points) comes from a linear model, the relative index from a Poisson model with a log link, both with sample weights and design-based standard errors [and adjusted for age and sex]. Both compare the bottom with the top, with 95 per cent confidence intervals. Table 1 gives value and size of each group.

## References

S2 S10 S16 S5
