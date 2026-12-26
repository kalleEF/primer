## Question

How far apart are the top and the bottom of a social ranking, in points and as a ratio?

## You need

Three or more groups in a natural order (education, income, deprivation), with their shares of the population. One row per person with the outcome, the group and, if there are any, sample weights and clusters.

## You get

SII: the gap between both ends of the ranking, in the unit of the outcome, 0 without a gradient. RII: the ratio of both ends, 1 without a gradient.

## Another method

[Groups without an order need other measures.]{C20} Two groups need only difference and ratio. For a ranking with a place for everybody, such as income, the concentration index is the relative.

## Formula

$$x_j = \text{share of people in front} + \tfrac{1}{2}\,p_j \qquad \text{SII} = v_1 - v_0 \qquad \text{RII} = \frac{v_1}{v_0}$$

[$p_j$ is the share of group $j$ and $x_j$ its rank]{C2}, here from the top (0) to the bottom (1). $v_0$ and $v_1$ are the values of a regression model at the ranks 0 and 1.

| Model | SII | RII |
| :-- | :-- | :-- |
| Linear | coefficient $b$ | [$v_1/v_0$]{C4} |
| Log scale | $v_1 - v_0$ | [$e^b$]{C6} |
| Logistic | $v_1 - v_0$ | $v_1/v_0$ |

[Some texts call SII divided by the mean the RII.]{C5} It is 0 without a gradient.

## In R

```r
# dt: data.table, one row per person, nothing missing. outcome is 0/1, group a
# factor from the top to the bottom, weight 1 if there is none
library(survey)
groups <- dt[, .(w = sum(weight), value = weighted.mean(outcome, weight)),
  keyby = group]
groups[, rank := (cumsum(w) - w / 2) / sum(w)]
dt[groups, on = "group", rank := i.rank]
design <- svydesign(ids = ~cluster, strata = ~stratum, weights = ~weight,
  data = dt, nest = TRUE)  # no clusters: ids = ~1, no strata
line <- svyglm(outcome ~ rank, design)
curve <- svyglm(outcome ~ rank, design, family = quasipoisson())
# Points with interval, then the ratio with interval. Look at the groups first
100 * c(SII = coef(line)[["rank"]], confint(line)["rank", ])
exp(c(RII = coef(curve)[["rank"]], confint(curve)["rank", ]))
groups[, .(group, share = w / sum(w), rank, value)]
```

## Reading the result

"At the very bottom, the share is SII points higher and RII times as high as at the very top." [If the ranking starts at the bottom, the sign turns round, and the ratio becomes its reciprocal.]{C3} [If an outcome becomes rarer, the SII can fall while the RII rises.]{C13} Say how both moved. [The RII can also rise because more people have a high education, without a change in any group.]{C17} So give the sizes.

## Typical mistakes

- Comparing two reports without checking where the ranking starts and which RII they use.
- [Reading $e^b$ of a logistic model as a ratio of shares.]{C10} It is an odds ratio.
- [Dividing the ends of a line close to zero.]{C7} Take a model on a log scale or a logistic one.
- Showing the indices alone. [A gap at one end looks like an even gradient.]{C21}

## In a paper

We ranked adults by education from the highest (0) to the lowest level (1) and gave each group the middle of its range. The slope index of inequality comes from a linear model, the relative index from a Poisson model with a log scale, both with the sample weights and with standard errors that respect strata and clusters. They compare the bottom with the top of the ranking. We report the share of smokers and the size of each group beside them.

## References

S2 S1 S5 S4
