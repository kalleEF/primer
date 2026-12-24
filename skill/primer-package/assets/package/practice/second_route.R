# Second route: calculates every expected value of tasks.json in a different way, for example with a
# specialised package or another formula. TODO name the difference.
library(data.table)

# The same data, read with base R
people <- read.csv("data/example.csv")
mean_of <- tapply(people$value, people$group, mean)
rest <- people$value[people$value <= 20]

# One row for each check of tasks.json
results <- data.table(
  task = c("first-task", "first-task", "second-task"),
  # The labels of the checks
  check = c(
    "TODO name of the first result",
    "TODO name of the second result",
    "TODO name of the result"
  ),
  # The calculated values in the same order
  value = c(mean_of[["A"]], mean_of[["B"]], sum(rest) / length(rest))
)
results
