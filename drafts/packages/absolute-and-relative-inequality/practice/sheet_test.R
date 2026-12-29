# Test of the R lines on the cheat sheet: daily smoking of men by education, 2012 and 2023

## ---- before ----
library(data.table)

# The men of the practice with both answers, under the names that the lines expect. The two sampled
# files name no areas, so every person is a cluster.
dt <- fread("data/spain.csv", na.strings = "")[sex == "male" & !is.na(education) &
  !is.na(smokes_daily)]
setnames(dt, c("education", "smokes_daily"), c("group", "outcome"))
dt <- dt[, .(outcome, group, year, weight, cluster = .I)]

## ---- after ----
# Second calculation from the shares alone, with influences in place of a regression
second_way <- function(one_year) {
  here <- dt[year == one_year & group %in% c("low", "high")]
  p <- sapply(c("low", "high"), function(g) here[group == g, sum(weight * outcome) / sum(weight)])
  total <- sapply(c("low", "high"), function(g) here[group == g, sum(weight)])
  moves <- here[, weight * (outcome - p[group]) / total[group]] * ifelse(here$group == "low", 1, -1)
  n <- nrow(here)

  # Difference, ratio, and the standard error of the difference
  c(difference = p[["low"]] - p[["high"]], ratio = p[["low"]] / p[["high"]],
    error = sqrt(n / (n - 1) * sum(moves^2)))
}
first_year <- second_way(2012)
last_year <- second_way(2023)

# The lines of the sheet give the last year, and the change from the first to the last
results <- data.table(
  quantity = c("difference in points", "ratio", "standard error of the difference",
    "change of the difference", "ratio of both ratios"),
  # From the lines of the cheat sheet
  value = c(100 * coef(points)[[2]], exp(coef(ratio)[[2]]), 100 * SE(points)[[2]],
    100 * coef(m)[[4]], exp(coef(r)[[4]])),
  # From the second calculation
  expected = c(100 * last_year[["difference"]], last_year[["ratio"]], 100 * last_year[["error"]],
    100 * (last_year[["difference"]] - first_year[["difference"]]),
    last_year[["ratio"]] / first_year[["ratio"]])
)
results
