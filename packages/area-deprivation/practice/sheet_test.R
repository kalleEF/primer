# Runs the lines of the cheat sheet with the data of the practice

## ---- before ----
# Four indicators of the 400 districts, turned so that high values mean deprivation
library(data.table)
districts <- fread("data/districts.csv", colClasses = c(district = "character"))
dt <- districts[, .(low_income = -household_income, debt, unemployment, low_earnings = -earnings)]

## ---- after ----
# The same score in base R, one step after the other
z <- function(x) (x - mean(x)) / sd(x)
income <- z(-districts$household_income) + z(districts$debt)
work <- z(districts$unemployment) + z(-districts$earnings)
total <- (income - min(income)) / diff(range(income)) + (work - min(work)) / diff(range(work))
by_hand <- (total - min(total)) / diff(range(total))

# Largest difference between both routes, areas in each fifth, and mean score of the 80 areas with
# the highest scores
results <- data.table(
  quantity = c("largest difference", "smallest fifth", "largest fifth", "score of fifth 5"),
  value = c(max(abs(dt$score - by_hand)), range(fifths$areas), fifths[fifth == 5, score]),
  expected = c(0, 80, 80, mean(sort(by_hand, decreasing = TRUE)[1:80]))
)
