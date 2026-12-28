## Question

How strongly is an outcome concentrated among poorer or richer people, over the whole social ranking?

## You need

One row per person, or per group with its size: outcome, ranking from worst to best off (income, education, [area deprivation](primer:area-deprivation)), sample weights. For intervals: strata and sampled areas. [The outcome needs a true zero and no negative values.]{C65}

## You get

One number, in general [between −1 and 1]{C11}: [negative if the outcome is concentrated among poorer people, positive if among richer people]{C43}.

## Another method

[A difference or a ratio compares only two groups. Groups without a natural order, such as regions, need other measures.]{C59} [The [slope index](primer:slope-and-relative-index-of-inequality) reads the same gradient in points.]{C79} [Some reports rank from the top there, and the sign turns round.]{C82}

## Formula

$$C = \frac{1}{n}\sum_{i=1}^{n} \frac{h_i}{\mu}\,(2R_i - 1)$$

$h_i$ is the outcome of person $i$, $\mu$ the mean, and $R_i$ the rank from 0 (worst off) to 1: [the share of people below, plus half of those in the same place]{C5 C57}. With groups or sample weights, shares of people replace $1/n$. For a yes/no outcome, $\mu$ is the share with a yes. Choose the version that ignores a change that you call neutral:

| Version | Formula | Ignores | [Largest size]{C58} |
| :-- | :-- | :-- | :-- |
| Standard, C (RCI) | as above | [all shares × 1.1]{C8} | 1 − μ |
| C of the others | −GC / (1 − μ) | their shares × 1.1 | μ |
| Generalised, GC (ACI) | C × μ | [all shares + 0.1]{C9} | μ(1 − μ) |
| Erreygers, E (CIc) | [4 × GC for shares]{C15} | [all shares + 0.1]{C19} | 4μ(1 − μ) |
| Wagstaff, W (CIw) | [C / (1 − μ)]{C16} | [none of these]{C20} | 1 |

## In R

```r
# dt: one row per person, nothing missing. outcome: 0/1 or a share. weight: 1 if
# none. income: low = worse off. stratum, cluster: sampled areas. sex: 2 groups
library(data.table); library(survey)  # costs: delete outcome <= 1, use GC and C
stopifnot(!anyNA(dt), is.numeric(dt$income), dt$outcome >= 0, dt$outcome <= 1)
indices <- function(w, data) {
  s <- data.table(x = data$income, y = data$outcome, w)[w > 0,
    .(w = sum(w), y = sum(w * y)), keyby = x]
  s[, rank := (cumsum(w) - w / 2) / sum(w)]  # people below + half of the own
  mu <- s[, sum(y) / sum(w)]
  GC <- s[, sum(y * (2 * rank - 1)) / sum(w)]
  c(mean = mu, GC = GC, C = GC / mu, others = -GC / (1 - mu), E = 4 * GC,
    W = GC / mu / (1 - mu))
}
indices(dt$weight, dt)  # also for a table of groups: weight = size of the group
design <- svydesign(~cluster, strata = ~stratum, weights = ~weight, data = dt,
  nest = TRUE)
areas <- as.svrepdesign(design)  # jackknife: leaves out one area at a time
# No areas: ~1, no strata, as.svrepdesign(design, "bootstrap", replicates = 500)
confint(withReplicates(areas, indices), df = degf(design))
sexes <- withReplicates(areas, function(w, data) {  # difference between groups
  b <- data$sex == "male"
  indices(w[b], data[b, ]) - indices(w[!b], data[!b, ])
})
cbind(coef(sexes), confint(sexes, df = degf(design)))
```

## Reading the result

Say what was counted, disease or good health. [To reach zero, 75 × |C| per cent of the outcome would have to move to the other half, more from people further from the middle (redistributive interpretation, doi 10.1002/hec.884).]{C7} [Zero can also mean that deviations in both directions cancel]{C6}, so look at the groups.

## Typical mistakes

- Comparing different versions, rankings or groups. [Each version has its own scale]{C61}, and [another ranking or other groups change the index.]{C74 C76}
- Judging a difference by two overlapping intervals. [Only the interval of the difference decides.]{C87}
- [Letting the order of the rows decide between people with the same income.]{C28}
- Ranking places with different means by C alone. [The order can turn round if one counts the people without the outcome.]{C12} [If both ways of counting agree, GC and E agree with them.]{C26}
- Reporting the index without the mean and the values of the groups.

## In a paper

We ranked adults by family income relative to the poverty line, with one rank for equal incomes. We ask who carries the burden, so we report the standard concentration index of smoking, a relative measure, with sample weights and without adjustment for age. We add the Erreygers index as an absolute measure, and the share of smokers overall and in each income fifth. The 95 per cent confidence intervals, also of differences, come from a jackknife over the sampled areas.

## References

S2 S4 S7
