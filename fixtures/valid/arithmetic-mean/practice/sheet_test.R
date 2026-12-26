# Runs the lines of the cheat sheet with the data of the practice

## ---- before ----
# The lines expect a table dt with the column value
library(data.table)
dt <- fread("data/visits.csv")[, .(value = visits)]

## ---- after ----
# The same numbers from the sorted list
sorted <- sort(dt$value)
middle <- (length(sorted) + 1) / 2
results <- data.table(
  quantity = c("mean", "median"),
  value = c(mean_value, median_value),
  expected = c(mean(sorted), mean(sorted[c(floor(middle), ceiling(middle))]))
)
