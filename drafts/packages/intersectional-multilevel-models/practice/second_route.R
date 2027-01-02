# The same results on a second way: the likelihood of the model written out with sums for each
# stratum, in place of nlme
library(data.table)
adults <- fread("data/adults.csv")

# Fits a model with a level for each group. y: outcome, x: matrix of characteristics with a column
# of ones, group: numbers of the strata. The search runs over the ratio of both variances.
fit <- function(y, x, group) {
  # Sums within each stratum, and sums of squares and products over all people
  n <- as.numeric(table(group))
  sum_x <- rowsum(x, group)
  sum_y <- rowsum(y, group)[, 1]
  xx <- crossprod(x)
  xy <- crossprod(x, y)[, 1]
  yy <- sum(y^2)

  # Everything the model needs for one ratio of the variance between to the variance within
  parts <- function(ratio) {
    k <- ratio / (1 + n * ratio)
    a <- xx - crossprod(sum_x, k * sum_x)
    b <- solve(a, xy - crossprod(sum_x, k * sum_y)[, 1])

    # Sum of squares that the model leaves
    rest <- yy - sum(k * sum_y^2) - sum(b * (xy - crossprod(sum_x, k * sum_y)[, 1]))
    list(a = a, b = b, within = rest / (length(y) - ncol(x)))
  }

  # Restricted likelihood (REML), the criterion that lme() uses as well
  criterion <- function(ratio) {
    p <- parts(ratio)
    free <- length(y) - ncol(x)
    free * log(p$within) + sum(log(1 + n * ratio)) + as.numeric(determinant(p$a)$modulus)
  }

  # Variances, coefficients and standard errors for the best ratio
  ratio <- optimize(criterion, c(0, 1), tol = 1e-12)$minimum
  p <- parts(ratio)
  list(between = ratio * p$within, within = p$within, b = p$b,
    se = sqrt(diag(solve(p$a)) * p$within))
}

# Columns for the positions, and numbers for the strata
one <- matrix(1, nrow(adults), 1)
age <- sapply(c("40-54", "55-64", "65-79"), function(a) adults$age_group == a)
school <- cbind(adults$education == "low", adults$education == "medium")
others <- cbind(adults$sex == "male", adults$born == "Spain")
x <- cbind(one, others, age, school)
stratum <- as.numeric(factor(paste(adults$sex, adults$age_group, adults$education, adults$born)))

# ---- Task 1: exercise ---------------------------------------------------------------------------
y <- 100 * adults$inactive
e1 <- fit(y, one, stratum)
e2 <- fit(y, x, stratum)

# ---- Task 2: the smallest stratum ---------------------------------------------------------------
smoke <- 100 * adults$smoker
m1 <- fit(smoke, one, stratum)
m2 <- fit(smoke, x, stratum)
rows <- which(stratum == which(table(stratum) == 21))

# The estimate as a weighted average of the observed share and of the point of the pull
observed <- mean(smoke[rows])
sum_s <- sum(x[rows[1], ] * m2$b)
pull <- function(m, to) {
  own <- length(rows) / m$within
  (own * observed + to / m$between) / (own + 1 / m$between)
}
margin <- 1.96 / sqrt(length(rows) / m2$within + 1 / m2$between)

# ---- Task 3: age and education ------------------------------------------------------------------
# Products of the three columns of age with the two columns of education
products <- cbind(age * school[, 1], age * school[, 2])
m3 <- fit(smoke, cbind(x, products), stratum)
share <- function(a, e) mean(smoke[adults$age_group == a & adults$education == e])

# Upper limit for the third product, the oldest with low education. Degrees of freedom: strata
# minus coefficients
last <- ncol(x) + 3
upper <- m3$b[last] + qt(0.975, 48 - length(m3$b)) * m3$se[last]

# ---- Task 4: without age ------------------------------------------------------------------------
three <- as.numeric(factor(paste(adults$sex, adults$education, adults$born)))
t1 <- fit(smoke, one, three)
t2 <- fit(smoke, cbind(one, others, school), three)

# ---- All values in one table ---------------------------------------------------------------------
vpc <- function(m) 100 * m$between / (m$between + m$within)
pcv <- function(a, b) 100 * (1 - b$between / a$between)
results <- data.table(
  # Names of the tasks and of their checks
  task = rep(c("exercise", "smallest", "pair", "without-age"), c(2, 3, 4, 2)),
  check = c("VPC in per cent", "PCV in per cent",
    "Estimate of model 1", "Estimate of model 2", "Margin of the distance",
    "PCV with the pair", "Gap among the youngest", "Gap among the oldest",
    "Upper limit of the change",
    "VPC without age", "PCV without age"),

  # Results of the second calculation
  value = c(vpc(e1), pcv(e1, e2), pull(m1, m1$b), pull(m2, sum_s), margin,
    pcv(m1, m3), share("25-39", "low") - share("25-39", "high"),
    share("65-79", "low") - share("65-79", "high"), upper, vpc(t1), pcv(t1, t2))
)
results
