## Question

How do rates of death or disease compare if all populations had the same ages?

## You need

Direct: events and people (or person-years) at each age for every population, and a standard population. Indirect: people at each age, the total number of events, and standard rates.

## You get

[Direct: a rate with the ages of the standard, for comparisons only.]{C3} [Indirect: observed ÷ expected events, the SMR. 1 means as many as expected.]{C8}

## Another method

Regression with age as a variable, which also adjusts for more than age. The difference and the ratio of two standardised rates follow the rules of [absolute and relative inequality](primer:absolute-and-relative-inequality).

## Formula

$$\text{crude} = \sum \frac{n_i}{n} \cdot \frac{d_i}{n_i} \qquad \text{direct} = \sum w_i\,\frac{d_i}{n_i} \qquad \text{SMR} = \frac{\sum d_i}{\sum n_i\, r_i}$$

$d_i$ events and $n_i$ people at age $i$, $w_i$ share of the standard population, $r_i$ standard rates. $\text{SE}_\text{direct} = \sqrt{\sum w_i^2\, d_i / n_i^2}$.

## In R

```r
# dt: one row per group and age: events, people, standard (weights, any scale)
library(data.table)
stopifnot(!anyNA(dt), all(table(dt$group, dt$age) == 1))
dt[, share := standard / sum(standard), by = group]
rates <- dt[, .(events = sum(events), crude = 1e5 * sum(events) / sum(people),
  rate = 1e5 * sum(share * events / people),
  se = 1e5 * sqrt(sum(share^2 * events / people^2))), keyby = group]
# 95% intervals (100 events or more), and ratios to the first group
rates[, `:=`(lower = rate - 1.96 * se, upper = rate + 1.96 * se)]
rates[, ratio := rate / rate[1]]
rates[, ratio_se := sqrt((se / rate)^2 + (se[1] / rate[1])^2)]
rates[-1, `:=`(ratio_lower = ratio * exp(-1.96 * ratio_se),
  ratio_upper = ratio * exp(1.96 * ratio_se))]
rates
# Indirect: events of the last group, expected with the rates of the first
first <- dt[group == rates$group[1], .(age, base = events / people)]
last <- dt[group == rates$group[nrow(rates)]][first, on = "age"]
observed <- sum(last$events); expected <- last[, sum(people * base)]
(smr <- observed / expected)
c(qchisq(0.025, 2 * observed), qchisq(0.975, 2 * observed + 2)) / 2 / expected
```

## Reading the result

"With the ages of the standard, *rate* of 100,000 people would die, *ratio* times as many as in the first group." [For planning, take the crude rate or the number of events.]{C1} Always look at the rates at each age first.

## Typical mistakes

- [Comparing rates with different standards.]{C5}
- [Comparing two SMRs with each other.]{C10}
- Hiding that the ratio changes with age, or that the rates cross.
- Too wide age groups, above all the last one.
- [Rates from fewer than 10 events.]{C7}

## In a paper

Rates were directly standardised for age with [standard] in five-year age groups up to [85 and older]. We report crude and standardised rates per 100,000 with 95 per cent confidence intervals, and rates by age in Table S1.

## References

S3 S4 S6
