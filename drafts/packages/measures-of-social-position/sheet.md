## Question

Which measure of social position fits my question, and how do I compare gaps by different measures?

## You need

A reason, because it leads to the measure: education for knowledge, income of the household for money, class for the relations at work, area deprivation for the place. Illness can change job and income. Data: one row per person, with two measures whose values run from low to high.

## You get

A choice with a reason, the share of people without a value, one gap from bottom to top for each measure, and the difference of two gaps with its interval.

## Another method

One measure alone: [slope index of inequality](primer:slope-and-relative-index-of-inequality). No data on persons: [area deprivation](primer:area-deprivation), which [describes the place and tells little about a single person]{C6}. People without a job: their last job, the job of the partner, or education.

## Formula

$$r_g = \text{share below group } g + \tfrac{1}{2}\,\text{share of } g, \qquad y = a - b\, r_g$$

$y$ is the outcome, $a$ its value at the bottom ($r = 0$), and $b$ the gap between bottom and top ($r = 1$). [The ranks take the size of the groups into account.]{C16}

## In R

```r
# dt: people with outcome, weight, age, female (1/0) and measures,
# all as numbers, rising from low to high, NA for no answer
library(data.table)
m <- c("education", "income")
used <- c("outcome", "weight", "age", "female", m)
stopifnot(sapply(dt[, used, with = FALSE], is.numeric))
d <- na.omit(dt[, used, with = FALSE])
c(people = nrow(d), left_out = nrow(dt) - nrow(d))
# Middle of each group in the ranking from 0 to 1
middle <- function(x, w) {
  size <- tapply(w, x, sum) / sum(w)
  as.numeric((cumsum(size) - size / 2)[as.character(x)])
}
# Gaps in points (times 100) at the same age and sex
gaps <- function(d) {
  r <- sapply(m, function(k) middle(d[[k]], d$weight))
  b <- function(x) -100 * lm.wfit(cbind(1, x, d$age, d$female),
    d$outcome, d$weight)$coef[1 + seq_len(NCOL(x))]
  a <- apply(r, 2, b)
  c(alone = a, second_minus_first = a[[2]] - a[[1]], one_model = b(r))
}
# Intervals from new samples of people: 1,000 for a paper
draws <- replicate(500, gaps(d[sample(.N, replace = TRUE)]))
cbind(gaps(d), t(apply(draws, 1, quantile, c(0.025, 0.975))))
```

## Reading the result

"At the same age and sex, the outcome is *gap* points more frequent at the bottom than at the top by [measure]. By [other measure], the gap is *x* points larger (95 per cent interval *from* to *to*)."

## Typical mistakes

- [Treating the measures as if one could stand for the other]{C13}, or choosing one after a look at the results.
- Comparing outer groups of different sizes, or people of different ages.
- Trusting the line alone. If a small group stands far out, show all groups. [Classes may have no order.]{C39}
- [Using occupation for people who have no job.]{C4}
- [Reading the gap at the same income as the whole gap by education.]{C32}

## In a paper

We measured social position by [measure], because [reason], and show [second measure] for comparison. We compared both with the slope index of inequality at the same age and sex among n people with a value in both. The interval of the difference comes from a bootstrap (1,000 samples). X per cent had no value.

## References

S1 S2 S11
