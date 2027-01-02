## Question

Does health differ between occupational classes, and does the gap change if people without work are counted?

## You need

Rows of people with a job code (ISCO-08, three digits; without work the last job), own business or employee, number of people led, sex, age, an outcome, weights, cluster, and a key from codes to classes.

## You get

[The class of ESeC for each person]{C7}. Then the gap in the outcome between workers and managers at the same age and sex, among people at work and among everybody, and the difference of both, with intervals.

## Another method

A number for each occupation: [occupational status and prestige](primer:occupational-status-and-prestige). [Without supervision: ESeG.]{C11}

## Formula

$$\text{gap} = \sum_c s_c\,(\bar y_{c,\text{workers}} - \bar y_{c,\text{managers}})$$

$c$ is a cell of sex and age, $s_c$ its share of all people, and $\bar y$ the weighted mean of the outcome. Calculate it twice: with people at work, and with everybody by the last job.

## In R

```r
# dt: people with job (ISCO-08, 3 digits; without work: the last one), kind
# ("employee", "own", "none"), leads, sex, age, outcome (0/1), weight, cluster
# key: one row per job code, and one column with the class for each position
library(data.table); stopifnot(dt$job %in% key$job, !anyNA(dt[, !"leads"]))
dt[, position := fcase(kind == "own" & leads >= 10, "large_firm",
  kind == "own" & leads >= 1, "small_firm", kind == "own", "alone",
  kind == "employee", fifelse(leads >= 3, "supervisor", "employee"))]
long <- melt(key, "job", variable.name = "position", value.name = "class")
dt[long, class := i.class, on = c("job", "position")]
# Short rule for everybody: like an employee, and farmers (611 to 613) in 5
dt[key, simple := i.employee, on = "job"][job %in% 611:613, simple := 5L]
dt[, cell := paste(sex, cut(age, seq(24, 64, 10)))]
gaps <- function(d) {  # workers (7 to 9) minus managers (1, 2), in points
  size <- d[, .(w = sum(weight)), keyby = cell]$w
  y <- function(p, k) p[simple %in% k, .(y = 100 * weighted.mean(outcome,
    weight)), keyby = cell]$y  # per cent in each cell
  gap <- function(p) weighted.mean(y(p, 7:9) - y(p, 1:2), size)
  g <- c(at_work = gap(d[kind != "none"]), everybody = gap(d))
  c(g, difference = g[[2]] - g[[1]])
}
setkey(dt, cluster); k <- unique(dt$cluster)  # 1,000 new samples of clusters
b <- replicate(1000, gaps(
  dt[.(sample(k, replace = TRUE)), allow.cartesian = TRUE]))
cbind(estimate = gaps(dt), t(apply(b, 1, quantile, c(0.025, 0.975))))
```

## Reading the result

"Counted by the last job, [outcome] was *everybody* points more frequent among workers than among managers and professionals of the same age and sex (*from* to *to*). Among people at work, it was *at_work* points, a difference of *difference* (*from* to *to*)."

## Typical mistakes

- [People without work left out without a word]{C14}, or without the number of people whose job is unknown.
- [Class numbers used as a scale.]{C17} Compare each class with a named one.
- A key for ISCO-88 used with codes of ISCO-08.
- Farmers treated as employees because only the job code is known.
- Comparing people with and without work of different ages.

## In a paper

We derived the European Socio-economic Classification (Harrison and Rose 2006) from three-digit ISCO-08 codes, employment status, size of the firm and supervision (three or more people), with the key by Harrison as distributed in iscogen (Jann 2019). People without work were classified by their last job; for [n] people ([x] per cent), no job was known. We compared workers (classes 7 to 9) with managers and professionals (1 and 2) within ten-year age groups and sex, and give intervals from a bootstrap of households.

## References

S2 S8 S1
