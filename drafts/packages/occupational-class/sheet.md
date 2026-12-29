## Question

Does health differ between occupational classes, and does the gap change if people without work are counted?

## You need

Rows of people with a job code (ISCO-08, three digits; without work the last job), own business or employee, number of people led, an outcome, weights, and a key from codes to classes.

## You get

[The class of ESeC for each person]{C7}, and the difference in the outcome from managers and professionals, among people at work and among everybody.

## Another method

A number for each occupation: [occupational status and prestige](primer:occupational-status-and-prestige). [Without supervision: ESeG.]{C11}

## Formula

$$\text{gap} = \bar y_{\text{working class}} - \bar y_{\text{salariat}}$$

$\bar y$ is the weighted mean of the outcome. Calculate it twice: with people at work, and with everybody by the last job.

## In R

```r
# dt: rows of people. job: ISCO-08, 3 digits (without work: the last job),
# leads: people led, kind: "employee", "own" (business), "none"; outcome, weight
# key: one row per job code, and one column with the class for each position
library(data.table)
stopifnot(dt$job %in% key$job, !anyNA(dt$outcome), dt$weight > 0)
dt[, position := fcase(kind == "own" & leads >= 10, "large_firm",
  kind == "own" & leads >= 1, "small_firm", kind == "own", "alone",
  kind == "employee", fifelse(leads >= 3, "supervisor", "employee"))]
long <- melt(key, id.vars = "job", variable.name = "position",
  value.name = "class", variable.factor = FALSE)
dt[long, class := i.class, on = c("job", "position")]
# Short rule for everybody: like an employee, and farmers (611 to 613) in 5
dt[key, simple := i.employee, on = "job"][job %in% 611:613, simple := 5L]
dt[, three := cut(simple, c(0, 2, 6, 9),
  c("salariat", "intermediate", "working"))]
# Differences from the salariat: among people at work, and among everybody
minus_top <- function(d) d[, sapply(c("intermediate", "working"), function(g)
  weighted.mean(outcome[three == g], weight[three == g]) -
    weighted.mean(outcome[three == "salariat"], weight[three == "salariat"]))]
both <- function(d)
  c(at_work = minus_top(d[kind != "none"]), all = minus_top(d))
# Intervals from 500 new samples of people (with clusters: whole clusters)
draws <- replicate(500, both(dt[sample(.N, replace = TRUE)]))
cbind(gap = both(dt), t(apply(draws, 1, quantile, c(0.025, 0.975))))
```

## Reading the result

"Counted by the last job, [outcome] was *x* points more frequent in the working class than among managers and professionals. Among people at work, it was *y* points."

## Typical mistakes

- [People without work left out without a word]{C14}, or without the number of people whose job is unknown.
- [Class numbers used as a scale.]{C17} Compare each class with a named one.
- A key for ISCO-88 used with codes of ISCO-08.
- Farmers treated as employees because only the job code is known.

## In a paper

We derived the European Socio-economic Classification (Harrison and Rose 2006) from three-digit ISCO-08 codes, employment status, size of the firm and supervision (three or more people), with the key by Harrison as distributed in iscogen (Jann 2019). People without work were classified by their last job; for [n] people ([x] per cent), no job was known. Classes were compared with managers and professionals (classes 1 and 2).

## References

S2 S8 S1
