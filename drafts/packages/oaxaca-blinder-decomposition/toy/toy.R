# Oaxaca-Blinder decomposition: the toy example in R
# Run it from top to bottom. Two groups of parents, one characteristic, three choices of coefficients.
library(data.table)

# ---- 1. The cases -------------------------------------------------------------------------------
# xS, xC: average income in 1,000 euros of single parents and couples. hS, hC: score of each line at
# 2,000 euros. bS, bC: points per 1,000 euros. ref: 0 average coefficient, 1 of the single parents,
# 2 of the couples. zero: the income from which the counting starts.
cases <- data.table(
  case = c("default", "other groups", "same income", "zero at 1.5", "crossing lines", "both at 1.0",
    "coefficients of single parents", "coefficients of couples", "zero at the average",
    "large choice", "lower income of couples"),
  xS = c(1.6, 1.2, 1.2, 1.2, 1.6, 1.0, 1.6, 1.6, 1.6, 1.6, 1.6),
  hS = c(62.4, 60, 60, 60, 62.4, 62.4, 62.4, 62.4, 62.4, 62.4, 62.4),
  bS = c(6, 7, 7, 7, 8, 8, 6, 6, 6, 9, 6),
  xC = c(2.8, 2.6, 1.2, 2.6, 2.8, 1.0, 2.8, 2.8, 2.8, 2.8, 1.4),
  hC = c(66.8, 64, 64, 64, 63.6, 63.6, 66.8, 66.8, 66.8, 66.8, 66.8),
  bC = c(4, 3, 3, 3, 2, 2, 4, 4, 4, 4, 4),
  ref = c(0, 0, 0, 0, 0, 0, 1, 2, 0, 1, 0),
  zero = c(0, 0, 0, 1.5, 0, 0, 0, 0, 2.2, 0, 0)
)

# ---- 2. The average scores ----------------------------------------------------------------------
# Each regression line passes through the means of its group
cases[, single := hS + bS * (xS - 2)]
cases[, couples := hC + bC * (xC - 2)]
cases[, gap := couples - single]

# ---- 3. The composition part --------------------------------------------------------------------
# Difference of the incomes times the chosen coefficient
cases[, coefficient := fcase(ref == 0, (bS + bC) / 2, ref == 1, bS, ref == 2, bC)]
cases[, composition := (xC - xS) * coefficient]
cases[, remaining := gap - composition]

# ---- 4. The two rows of the remaining part ------------------------------------------------------
# The lines are compared at this income: the average, or the income of the other group
cases[, place := fcase(ref == 0, (xS + xC) / 2, ref == 1, xC, ref == 2, xS)]
cases[, level := (hC + bC * (zero - 2)) - (hS + bS * (zero - 2))]
cases[, slope := (bC - bS) * (place - zero)]
cases[, .(case, composition, remaining, level, slope, check = level + slope)]

# ---- 5. All values in one table -----------------------------------------------------------------
# melt() turns the columns of results into rows
results <- melt(cases, id.vars = "case", variable.name = "quantity", value.name = "value",
  measure.vars = c("single", "couples", "gap", "composition", "remaining", "level", "slope"))
results
