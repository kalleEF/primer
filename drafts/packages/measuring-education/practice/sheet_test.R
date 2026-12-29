# Test of the R lines on the cheat sheet: smoking among men in Poland, rounds of 2013 and 2015

## ---- before ----
library(data.table)

# The people of the practice under the names that the lines expect
dt <- fread("data/poland.csv")[sex == "male" & year > 2010, .(outcome = smokes,
  group = factor(education, levels = c("primary", "vocational", "secondary", "tertiary")),
  cohort = 5 * (born %/% 5), weight)]

## ---- after ----
# Second calculation: the share of the weight below each person, plus half of the own level
second <- copy(dt)[, level := as.integer(group)]
second[, below := sapply(level, function(k) sum(weight[level < k])), by = cohort]
second[, own := sum(weight), by = .(cohort, level)]
second[, place := (below + own / 2) / sum(weight), by = cohort]
line <- lm(outcome ~ place, second, weights = weight)

# The lines of the sheet against the second calculation
result <- gaps(dt)
results <- data.table(
  quantity = c("share of the lowest level", "between certificates", "bottom to top"),
  # From the lines of the cheat sheet
  value = unname(result),
  # From the second calculation. The gap is the prediction at 0 minus the one at 1.
  expected = c(second[level == 1, sum(weight)] / second[, sum(weight)],
    second[level == 1, weighted.mean(outcome, weight)] -
      second[level == 4, weighted.mean(outcome, weight)],
    -diff(predict(line, data.table(place = 0:1))))
)
results
