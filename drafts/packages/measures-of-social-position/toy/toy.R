# Two measures of the same people: the toy example in R
# Run it from top to bottom. Education and income go along with each other and with poor health.
library(data.table)

# ---- 1. The cases -------------------------------------------------------------------------------
# e, i: points of poor health that education itself and income itself go along with, between the lowest
# and the highest fifth. r: correlation of both. p: share of people in the lowest and in the highest
# education group. w: correlation of the stated with the true income, 1 means no errors.
cases <- data.table(
  case = c("default", "no connection", "correlation 0.5", "fifths", "outer 5 per cent", "exact income",
    "stated income", "education ahead", "shared by both", "rough income"),
  e = c(4, 0, 0, 6, 6, 0, 0, 0, 4.5, 5),
  i = c(8, 10, 10, 6, 6, 10, 10, 10, 4.5, 5),
  r = c(0.5, 0, 0.5, 0.5, 0.5, 0.6, 0.6, 0.8, 0.9, 0.5),
  p = c(0.2, 0.2, 0.2, 0.2, 0.05, 0.2, 0.2, 0.05, 0.2, 0.2),
  w = c(1, 1, 1, 1, 1, 1, 0.7, 1, 1, 0.6)
)

# ---- 2. The cut ---------------------------------------------------------------------------------
# In a bell curve, the average of the lowest share p lies dnorm(qnorm(p)) / p below the middle.
# The stretch compares this distance with the one of fifths.
end_mean <- function(p) dnorm(qnorm(p)) / p
cases[, stretch := end_mean(p) / end_mean(0.2)]

# ---- 3. Each measure alone ----------------------------------------------------------------------
# A measure carries its own points and a part of the other one, as large as the correlation.
# Errors in the income shrink its gap.
cases[, education := stretch * (e + r * i)]
cases[, income := w * (i + r * e)]

# ---- 4. Both measures in one model --------------------------------------------------------------
# A regression with two variables, written with matrices: correlations of the variables with each
# other, and of each variable with the outcome
in_one_model <- function(e, i, r, w) {
  among_measures <- matrix(c(1, r * w, r * w, 1), nrow = 2)
  with_outcome <- c(e + r * i, w * (i + r * e))
  solve(among_measures, with_outcome)
}
both <- cases[, as.list(in_one_model(e, i, r, w)), by = case]
cases[, sameIncome := stretch * both$V1]
cases[, sameEducation := both$V2]
cases[, .(case, education, income, sameIncome, sameEducation, stretch)]

# ---- 5. All values in one table -----------------------------------------------------------------
# melt() turns the columns of results into rows
results <- melt(cases, id.vars = "case", variable.name = "quantity", value.name = "value",
  measure.vars = c("education", "income", "sameIncome", "sameEducation", "stretch"))
results
