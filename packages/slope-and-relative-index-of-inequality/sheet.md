## Question

How far apart are the top and the bottom of a social ranking, in points and as a ratio?

## You need

Three or more groups in a natural order, such as education or income, and their shares of the population. For intervals: one row per person, with sample weights, clusters and strata if there are any.

## You get

SII: the gap between both ends of the ranking, in the unit of the outcome, 0 without a gradient. RII: the ratio of both ends, 1 without a gradient.

## Another method

Two groups: difference and ratio. [Groups without an order: for example the mean difference from the population average.]{C51} A rank for every person, as with income in euros: the concentration index, which is related to SII ÷ mean.

## Formula

$$x_j = \text{share of people in front} + \tfrac{1}{2}\,p_j \qquad \text{SII} = \text{bottom} - \text{top} \qquad \text{RII} = \frac{\text{bottom}}{\text{top}}$$

[$p_j$ is the share of group $j$ and $x_j$ its rank]{C2}, here from the top (0) to the bottom (1). Top and bottom are the shares that a regression on the rank predicts for 0 and 1. $b$ is the coefficient of the rank.

| Model | SII | RII | Suits |
| :-- | :-- | :-- | :-- |
| Linear | $b$ | [bottom ÷ top]{C4} | shares far from 0 and 100% |
| Log scale (Poisson) | bottom − top | [$e^b$]{C6} | rare to medium outcomes |
| Logistic | bottom − top | bottom ÷ top | any outcome |

[After Pamuk, some texts call SII ÷ mean the RII]{C5} (0 without a gradient). Intervals for the logistic model: second task of the practice.

## In R

```r
# dt: one row per person, one year or country. outcome 0/1, group a factor from
# the top to the bottom, weight (1 if there is none), cluster, stratum
library(survey)
stopifnot(is.factor(dt$group), !anyNA(dt[, .(outcome, group, weight)]))
groups <- dt[, .(share = sum(weight), value = weighted.mean(outcome, weight)),
  keyby = group][, share := share / sum(share)]
groups[, rank := cumsum(share) - share / 2][]  # look at the groups first
dt[groups, on = "group", rank := i.rank]
design <- svydesign(ids = ~cluster, strata = ~stratum, weights = ~weight,
  data = dt, nest = TRUE)  # no clusters: ids = ~1, delete strata = ~stratum
line <- svyglm(outcome ~ rank, design)  # adjusted: outcome ~ rank + age
curve_model <- svyglm(outcome ~ rank, design, family = quasipoisson())
100 * c(SII = coef(line)[["rank"]], confint(line)["rank", ])
exp(c(RII = coef(curve_model)[["rank"]], confint(curve_model)["rank", ]))
logistic <- svyglm(outcome ~ rank, design, family = quasibinomial())
predict(logistic, data.frame(rank = 0:1), type = "response")  # top, bottom
```

## Reading the result

"At the very bottom, the share is SII points higher and RII times as high as at the very top." [SII below 0 or RII below 1: the outcome is rarer at the bottom, or the ranking starts there.]{C3} [If an outcome becomes rarer, the SII can fall while the RII rises.]{C13} Say how both moved. [The RII can also rise because more people have a high education.]{C17} So give the sizes. [Draw ratios on a logarithmic axis.]{C50}

## Typical mistakes

- Comparing reports without a look at the start of the ranking and the definition of the RII.
- [Reading $e^b$ of a logistic model as a ratio of shares.]{C10} It is an odds ratio.
- Trusting a model without a look at top and bottom. [A line can pass 0 or 100 per cent]{C7}, [the log scale 100.]{C48}
- Showing the indices alone. [A gap at one end looks like an even gradient.]{C21}
- Dropping a small group at the end. [It pulls hard on the line.]{C52}

## In a paper

We ranked adults by education from the highest (0) to the lowest level (1) and gave each group the midpoint of its share in the cumulative distribution of the population. The slope index of inequality (in percentage points) comes from a linear model, the relative index from a Poisson model with a log link, both with sample weights, design-based standard errors and adjustment for age and sex. Both compare the bottom with the top and have 95 per cent confidence intervals. We report the share of smokers and the size of each group.

## References

S2 S10 S16 S5
