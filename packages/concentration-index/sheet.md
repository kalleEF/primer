## Question

How strongly is an outcome concentrated among poorer or richer people, over the whole income ranking?

## You need

One row per person, or per group with its share of people: the outcome, a variable that ranks from poor to rich, and sample weights if there are any. [The outcome needs a true zero and no negative values.]{C65}

## You get

One number, in general [between −1 and 1]{C11}. [It is negative if the outcome is concentrated among poorer people and positive if it is concentrated among richer people.]{C1}

## Another method

[A difference or a ratio compares only two groups, usually the poorest and the richest. Groups without a natural order, such as regions, need other measures.]{C59}

## Formula

$$C = \frac{1}{n}\sum_{i=1}^{n} \frac{h_i}{\mu}\,(2R_i - 1)$$

$h_i$ is the outcome of person $i$, and $\mu$ its mean. $R_i$ is the rank from 0 (poorest) to 1 (richest), [in the middle of the stretch that a person or an income group covers]{C5 C57}. For a yes/no outcome, $\mu$ is the share of people with a yes, and these versions are in use:

| Version | Formula | Stays the same after |
| :-- | :-- | :-- |
| Standard, C | as above | [the same percentage more for all]{C8} |
| Generalised, GC | C × μ | [the same amount more for all]{C9} |
| Erreygers, E | [4 × GC for shares]{C15} | [the same amount more for all]{C19} |
| Wagstaff, W | [C / (1 − μ)]{C16} | [neither of the two]{C20} |

## In R

```r
# dt: one row per person with outcome (0/1), income and weight, nothing missing
steps <- dt[, .(w = sum(weight), h = sum(weight * outcome) / sum(weight)),
  keyby = income]
steps[, share := w / sum(w)]
# Rank: everyone with a lower income plus half of those with the same income
steps[, rank := cumsum(share) - share / 2]
# Mean, generalised index and standard index
mu <- steps[, sum(share * h)]
GC <- steps[, sum(share * h * (2 * rank - 1))]
C <- GC / mu
# Yes/no outcome: index of the people without it, Erreygers, Wagstaff
versions <- c(C = C, others = -GC / (1 - mu), E = 4 * GC, W = C / (1 - mu))
versions
```

## Reading the result

Say what was counted, disease or good health. [To reach zero, 75 × C per cent of the outcome (without the sign) would have to move to the other half of the ranking]{C7}, more from people further from the middle. [Zero can also mean that the curve crosses the diagonal]{C6}, so look at the groups as well. [For a yes/no outcome, the size of C cannot exceed 1 − μ.]{C11}

## Typical mistakes

- Comparing values of different versions. [Each rests on another view of inequality.]{C61}
- [Letting the order of the rows decide between people with the same income.]{C28}
- Ranking places with different means by C alone. [The order can turn round if one counts the people without the outcome.]{C12} [If both ways of counting agree, the absolute order is the same.]{C26}
- Reporting the index without the mean and the values of the groups.

## In a paper

We ranked adults by family income relative to the poverty line and measured inequality in smoking with the standard concentration index, a relative measure. People with the same income share one rank. We also report the share of smokers in each income fifth, and the Erreygers index as an absolute measure. The 95 per cent confidence intervals respect the survey design.

## References

S2 S4 S7
