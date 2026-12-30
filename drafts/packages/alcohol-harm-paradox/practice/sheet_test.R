# Test of the R lines on the cheat sheet: drinking and harm in Scotland, by area

## ---- before ----
library(data.table)

# The table of the practice under the names that the lines expect
dt <- fread("data/scotland.csv")[position == "area",
  .(events, years = person_years, level = drinking, lower = as.integer(group == "lower"))]

## ---- after ----
# Second calculation with matrices: levels in rows, higher and lower group in columns
setorder(dt, lower, level)
events <- matrix(dt$events, 5)
years <- matrix(dt$years, 5)
rate <- 1000 * events / years
share <- prop.table(years, 2)

# The lines of the sheet against the second calculation
results <- data.table(
  quantity = c("gap now", "gap with equal exposure", "ratio at the first level"),
  value = c(gaps(w$events_0, w$events_1), w$ratio[1]),
  expected = c(sum(rate[, 2] * share[, 2]) - sum(rate[, 1] * share[, 1]),
    sum((rate[, 2] - rate[, 1]) * share[, 1]), rate[1, 2] / rate[1, 1])
)
results
