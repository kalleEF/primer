## Question

How do rates of death or disease compare if all populations had the same ages?

## You need

Direct: events and people at each age for every population, and one standard, named in the report (Europe 2013, the WHO, or the joint ages of the groups). Indirect, for small populations: people at each age, the total number of events, and standard rates.

## You get

[Direct: a rate with the ages of the standard, for comparisons only.]{C3} [Indirect: observed ÷ expected events, the SMR. 1 means as many as expected.]{C8}

## Another method

How much of a gap goes along with the ages: [Kitagawa decomposition](primer:kitagawa-decomposition). Several variables at once: [g-computation](primer:g-computation), which standardises with a regression.

## Formula

$$\text{crude} = \sum \frac{n_i}{n} \cdot \frac{d_i}{n_i} \qquad \text{direct} = \sum w_i\,\frac{d_i}{n_i} \qquad \text{SMR} = \frac{\sum d_i}{\sum n_i\, r_i}$$

$d_i$ events and $n_i$ people at age $i$, $n$ all people, $w_i$ share of the standard population, $r_i$ standard rates. $\text{SE}_\text{direct} = \sqrt{\sum w_i^2\, d_i / n_i^2}$.

## In R

```r
# dt: one row per group and age: events, people, standard (the same weights
# for all groups). The groups must not overlap.
library(data.table)
stopifnot(!anyNA(dt), all(table(dt$group, dt$age) == 1),
  dt[, uniqueN(standard) == 1, by = age]$V1)
dt[, share := standard / sum(standard), by = group]
rates <- dt[, .(events = sum(events), crude = 1e5 * sum(events) / sum(people),
  rate = 1e5 * sum(share * events / people),
  se = 1e5 * sqrt(sum(share^2 * events / people^2))), keyby = group]
# 95% intervals after Dobson (10 events or more)
ex <- function(p, d) qchisq(p, 2 * d + 2 * (p > 0.5)) / 2 - d
rates[, lower := rate + se / sqrt(events) * ex(0.025, events)]
rates[, upper := rate + se / sqrt(events) * ex(0.975, events)]
# Ratio to the first group, which has no interval itself
rates[, ratio := rate / rate[1]]
rates[, f := exp(1.96 * sqrt((se / rate)^2 + (se[1] / rate[1])^2))]
rates[-1, `:=`(ratio_lower = ratio / f, ratio_upper = ratio * f)][]
# Indirect: events of the last group, expected with the rates of the first
first <- dt[group == rates$group[1], .(age, base = events / people)]
last <- dt[group == rates$group[nrow(rates)]][first, on = "age"]
o <- sum(last$events); e <- last[, sum(people * base)]
c(smr = o, lower = o + ex(0.025, o), upper = o + ex(0.975, o)) / e
```

## Reading the result

"With the ages of the standard, *rate* of 100,000 people would die, *ratio* times as many as in the first group." For planning, take the crude rate or the number of events. Always look at the rates at each age first.

## Typical mistakes

- [Comparing rates with different standards.]{C5}
- [Comparing two SMRs with each other.]{C10}
- Hiding that the ratio changes with age, or that the rates cross.
- Too wide age groups, above all the last one.
- [Rates from fewer than 10 events.]{C7}

## In a paper

Rates were directly standardised for age with [standard] in five-year age groups up to [85 and older]. We report crude and standardised rates per 100,000 with 95 per cent confidence intervals after Dobson, and compare groups by the ratio of standardised rates, with intervals from the logarithmic scale. Rates by age stand in Table S1. (Indirect: we report standardised mortality ratios with exact Poisson limits.)

## References

S3 S4 S6
