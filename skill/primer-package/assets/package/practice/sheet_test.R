# Runs the lines of the cheat sheet with the data of the practice

## ---- before ----
# The objects that the lines expect, with the names of the cheat sheet
library(data.table)
dt <- fread("data/example.csv")

## ---- after ----
# The same result from another calculation. TODO name the difference
results <- data.table(
  quantity = "TODO name of the result",
  value = result,
  expected = sum(dt$value) / nrow(dt)
)
