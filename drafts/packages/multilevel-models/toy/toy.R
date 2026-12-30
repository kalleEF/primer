# Multilevel models: the toy example in R
# Run it from top to bottom. What a model makes of the observed average of a town.
library(data.table)

# ---- 1. The cases -------------------------------------------------------------------------------
# people, mean: how many people of town A were asked, and their average. between: standard deviation
# of the true levels of the towns.
cases <- data.table(
  case = c("default", "32 people", "towns more alike", "no difference", "pure chance", "many people",
    "towns far apart", "low average", "largest difference"),
  people = c(8, 32, 8, 8, 8, 400, 8, 2, 100),
  mean = c(74, 74, 74, 74, 74, 61, 74, 20, 80),
  between = c(8, 8, 4, 0, 1, 2, 17, 12, 20)
)

# The average of all towns, and the standard deviation of the people within a town
overall <- 50
within <- 20

# ---- 2. Shrinkage ---------------------------------------------------------------------------------
# Weight of an observed average: variance between towns, divided by itself plus the variance of the
# average of n people
weight <- function(n, between) between^2 / (between^2 + within^2 / n)
estimate <- function(n, mean, between) overall + weight(n, between) * (mean - overall)

# Town B has 150 people with an average of 62 points
cases[, icc := between^2 / (between^2 + within^2)]
results <- cases[, .(
  case,
  icc = 100 * icc,
  weight = 100 * weight(people, between),
  townA = estimate(people, mean, between),
  townB = estimate(150, 62, between),
  worth = 1000 / (1 + (25 - 1) * icc)
)]
results

# ---- 3. All values in one table -------------------------------------------------------------------
# melt() turns the columns of results into rows
results <- melt(results, id.vars = "case", variable.name = "quantity", value.name = "value")
results
