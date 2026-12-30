# Absolute and relative inequality: the toy example in R
# Run it from top to bottom. Each step adds columns to the table of cases.
library(data.table)

# ---- 1. The cases -------------------------------------------------------------------------------
# Share of ill people in the groups with high and with low education, in per cent
cases <- data.table(
  case = c("default", "town A", "town B", "same per cent", "same points", "frequent, before",
    "frequent, after", "in the wedge", "small ratio, large gap", "large ratio, small gap"),
  high = c(20, 2, 30, 15, 15, 50, 70, 8, 75, 0.5),
  low = c(40, 6, 45, 22.5, 30, 70, 90, 24, 95, 4.5)
)

# ---- 2. Absolute inequality ---------------------------------------------------------------------
# How many more of 100 people are ill in the group with low education? The unit is the point.
cases[, difference := low - high]

# ---- 3. Relative inequality ---------------------------------------------------------------------
# How many times as frequent is the illness in the group with low education?
cases[, ratio := low / high]

# The same question for the healthy people. Both sides describe the same groups.
cases[, healthy := (100 - low) / (100 - high)]
cases

# ---- 4. What has changed? -----------------------------------------------------------------------
# From 30 and 45 per cent (town B) to a decline by the same per cent, and by the same points.
# A ratio changes by a factor, so its change is a ratio as well.
start <- cases[case == "town B"]
cases[case %in% c("same per cent", "same points"), .(case,
  change_of_difference = difference - start$difference,
  factor_of_ratio = ratio / start$ratio
)]

# ---- 5. The same from data on people ------------------------------------------------------------
# In a survey, each person is a row. 100 people per group make the shares of the start.
people <- data.table(
  education = rep(c("high", "low"), each = 100),
  ill = c(rep(1, 20), rep(0, 80), rep(1, 40), rep(0, 60))
)

# The mean of 0 and 1 is the share of ill people. .() names the columns of the new table.
shares <- people[, .(share = 100 * mean(ill)), by = education]
shares

# ---- 6. All values in one table -----------------------------------------------------------------
# melt() turns the three columns of results into rows
results <- melt(cases, id.vars = "case", measure.vars = c("difference", "ratio", "healthy"),
  variable.name = "quantity", value.name = "value")
results
