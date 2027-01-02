# A second way to the results of the tasks: the equations of the regression, solved with matrices,
# and intervals from the residuals of whole households in place of new samples.
library(data.table)
people <- fread("data/people.csv")
scales <- fread("data/scales.csv")

# ---- 1. Scores, put on a scale of standard deviations -------------------------------------------
# match() finds the row of each job in the list
row <- match(people$job, scales$job)
w <- people$weight / sum(people$weight)
in_sd <- function(x) {
  # Weighted mean, and the average of the squares minus the square of the average
  m <- sum(w * x)
  (x - m) / sqrt(sum(w * x^2) - m^2)
}
isei_z <- in_sd(scales$isei[row])
siops_z <- in_sd(scales$siops[row])
whole_z <- in_sd(scales$isei_whole[row])

# ---- 2. Weighted regression with matrices -------------------------------------------------------
# Columns: level, score, sex, age, and more if needed
columns <- function(score, more = NULL) {
  cbind(1, score, people$sex == "male", people$age, more)
}

# Solves the normal equations for the chosen rows. Returns the coefficients and, for each row,
# its pull on the coefficient of the score.
fit <- function(x, rows = rep(TRUE, nrow(people))) {
  x <- x[rows, ]
  y <- 100 * people$dissatisfied[rows]
  inverse <- solve(crossprod(x * w[rows], x))

  # Coefficients, and what is left of the outcome
  b <- inverse %*% crossprod(x * w[rows], y)
  left <- as.vector(y - x %*% b)
  list(slope = b[2], pull = as.vector((x %*% inverse)[, 2]) * w[rows] * left)
}

# ---- 3. The tasks -------------------------------------------------------------------------------
whole <- fit(columns(whole_z))
first <- fit(columns(isei_z))

# Three columns for four levels of education
levels <- sapply(c("vocational", "secondary", "tertiary"), function(l) people$education == l)
with_levels <- fit(columns(isei_z, levels))
education <- with_levels$slope

# Error of a slope: the pulls added up within households, because their people are drawn together
error_of <- function(pull, household) sqrt(sum(tapply(pull, household, sum)^2))
limits_lists <- whole$slope - first$slope +
  c(-1.96, 1.96) * error_of(whole$pull - first$pull, people$household)
limits_education <- education + c(-1.96, 1.96) * error_of(with_levels$pull, people$household)

# Distance between two levels of education
average <- function(level) weighted.mean(isei_z[people$education == level],
  w[people$education == level])
distance <- average("tertiary") - average("primary")

# Without farmers: both gradients. The error of the difference comes from the difference of the
# two pulls.
rows <- !people$job %in% 611:613
a <- fit(columns(isei_z), rows)
b <- fit(columns(siops_z), rows)
error <- error_of(a$pull - b$pull, people$household[rows])
limits <- a$slope - b$slope + c(-1.96, 1.96) * error

# All values in one table, with the names of the tasks and of their checks
results <- data.table(
  task = c(rep("second-list", 3), rep("education", 4), rep("no-farmers", 4)),

  # Names of the checks, as in tasks.json
  check = c("Gradient with the other list", "Lower limit, this list minus the other",
    "Upper limit, this list minus the other", "Distance between primary and tertiary education",
    "Gradient among people with the same education", "Lower limit of this gradient",
    "Upper limit of this gradient", "Gradient along the status score",
    "Gradient along prestige", "Lower limit of the difference", "Upper limit of the difference"),

  # Values from the steps above
  value = c(whole$slope, limits_lists, distance, education, limits_education, a$slope, b$slope,
    limits)
)
results
