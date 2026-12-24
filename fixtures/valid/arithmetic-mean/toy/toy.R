# Arithmetic mean: the toy example in R
library(data.table)

# One row for each case of the largest value
cases <- data.table(case = c("default", "extreme"), largest = c(3, 30))

# Mean and median of 1, 2 and the largest value
results <- cases[, .(
  quantity = c("mean", "median"),
  value = c(mean(c(1, 2, largest)), median(c(1, 2, largest)))
), by = case]

print(results)
