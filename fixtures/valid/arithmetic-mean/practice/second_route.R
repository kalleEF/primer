# Calculates the expected values in a second way: from sums and counts, without mean().
library(data.table)
people <- fread("data/visits.csv")

# Sums and counts for both groups and for everyone without the extreme value
groups <- people[, .(total = sum(visits), n = .N), keyby = group]
rest <- people[visits <= 20, .(total = sum(visits), n = .N)]

# One row for each check
results <- data.table(
  task = c("group-means", "group-means", "without-extreme"),
  check = c("Mean of group A", "Mean of group B", "Mean without the extreme value"),
  value = c(groups[, total / n], rest[, total / n])
)
results
