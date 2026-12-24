# {{TITLE}}: the toy example in R
#
# This script repeats the calculations behind the interactive figure. It runs from top to bottom.
# Change the numbers in step 1 to try an example of your own.
#
# TODO replace the example about mean and median by your concept, and delete this mark.

library(data.table)

# ---- Step 1: enter the data ----------------------------------------------------------------------

# One row for each case of the figure: the starting values, the experiment and one solution of the
# challenge. All numbers are invented.
cases <- data.table(
  case    = c("default", "extreme", "challenge"),
  largest = c(        3,        30,          12)
)

# ---- Step 2: calculate ---------------------------------------------------------------------------

# The mean uses the size of every value: add them up and divide by their number
cases[, mean := (1 + 2 + largest) / 3]

# The median is the middle value after sorting
cases[, median := median(c(1, 2, largest)), by = case]

# ---- Step 3: collect the results -----------------------------------------------------------------

# One row per case and quantity. The skill compares this table with the figure.
results <- melt(
  cases,
  id.vars = "case",
  measure.vars = c("mean", "median"),
  variable.name = "quantity",
  value.name = "value"
)
print(results)
