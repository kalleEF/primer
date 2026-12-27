# Runs the lines of the cheat sheet with the data of the practice

## ---- before ----
# Four indicators of the 400 districts, turned so that high values mean deprivation
library(data.table)
districts <- fread("data/districts.csv", colClasses = c(district = "character"))
dt <- districts[, .(area = district, low_income = -household_income, debt, unemployment,
  low_earnings = -earnings)]

# Invented people: two in each district, whose outcome is the unemployment there, and one person
# with an unknown code
people <- data.table(area = c(rep(districts$district, 2), "99999"),
  outcome = c(rep(districts$unemployment, 2), 0))

## ---- after ----
# The same score in base R, one step after the other
z <- function(x) (x - mean(x)) / sd(x)
income <- z(-districts$household_income) + z(districts$debt)
work <- z(districts$unemployment) + z(-districts$earnings)
by_hand <- (income - min(income)) / diff(range(income)) / 2 +
  (work - min(work)) / diff(range(work)) / 2

# The 80 districts with the highest scores, and the mean outcome of their people
most_deprived <- order(by_hand, decreasing = TRUE)[1:80]

# The gap between the outer fifths as a difference of two means, and its standard error from one
# mean per area
means <- people[fifth %in% c(1, 5), .(outcome = mean(outcome)), by = .(area, fifth)]
by_groups <- means[, .(mean = mean(outcome), part = sum((outcome - mean(outcome))^2) / .N^2),
  keyby = fifth]
error_by_hand <- sqrt(sum(by_groups$part) * nrow(means) / (nrow(means) - 1))

# Largest difference between both routes, areas in the smallest and the largest fifth, the people
# of fifth 5, and the gap with its standard error
results <- data.table(
  quantity = c("largest difference", "smallest fifth", "largest fifth", "people in fifth 5",
    "outcome in fifth 5", "gap", "standard error of the gap"),
  value = c(max(abs(dt$score - by_hand)), range(dt[, .N, by = fifth]$N),
    people[fifth == 5, .N], people[fifth == 5, mean(outcome)], coef(gap)[[2]], SE(gap)[[2]]),
  expected = c(0, 80, 80, 160, mean(districts$unemployment[most_deprived]),
    by_groups$mean[2] - by_groups$mean[1], error_by_hand)
)
