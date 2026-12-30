# The same results on a second way: the likelihood of the model written out with sums for each
# place, in place of nlme
library(data.table)
adults <- fread("data/adults.csv")

# Fits a model with a level for each place. y: outcome, x: matrix of characteristics with a column
# of ones, place: numbers of the places. The search runs over the ratio of both variances.
fit <- function(y, x, place) {
  # Sums within each place, and sums of squares and products over all people
  n <- as.numeric(table(place))
  sum_x <- rowsum(x, place)
  sum_y <- rowsum(y, place)[, 1]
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
  ratio <- optimize(criterion, c(0, 1), tol = 1e-12)$minimum

  # Variances, coefficients and standard errors for the best ratio
  p <- parts(ratio)
  list(between = ratio * p$within, within = p$within, b = p$b,
    se = sqrt(diag(solve(p$a)) * p$within))
}

# ---- Task 1: exercise ---------------------------------------------------------------------------
one <- matrix(1, nrow(adults), 1)
split_i <- fit(adults$inactive, one, adults$place)
icc <- split_i$between / (split_i$between + split_i$within)

# ---- Task 2: a second survey --------------------------------------------------------------------
half_1 <- adults[half == 1]
f <- fit(half_1$distress, matrix(1, nrow(half_1), 1), half_1$place)

# Averages of both halves as named vectors, for places with people in both
mean_1 <- tapply(half_1$distress, half_1$place, mean)
mean_2 <- adults[half == 2, tapply(distress, place, mean)]
people <- table(half_1$place)
both <- intersect(names(mean_1), names(mean_2))

# The guess as a weighted average: precision of the place times its average, and the rest from all
own <- people[both] / f$within
guess <- (own * mean_1[both] + f$b / f$between) / (own + 1 / f$between)
high <- both[mean_1[both] >= 5]

# ---- Task 3: what the sample is worth -----------------------------------------------------------
n <- nrow(adults) / uniqueN(adults$place)
effect <- (1 - icc) + n * icc

# Standard errors of village in both models
x <- cbind(1, adults$village, adults$sex == "male", adults$age)
two <- fit(adults$inactive, x, adults$place)

# The ordinary regression with the normal equations
b <- solve(crossprod(x), crossprod(x, adults$inactive))
s2 <- sum((adults$inactive - x %*% b)^2) / (nrow(x) - ncol(x))
ratio <- two$se[2] / sqrt(s2 * solve(crossprod(x))[2, 2])

# ---- Task 4: regions ----------------------------------------------------------------------------
regions <- sort(unique(adults$region))[-1]
x_r <- cbind(x, sapply(regions, function(r) adults$region == r))
before <- fit(adults$distress, x, adults$place)
after <- fit(adults$distress, x_r, adults$place)

# Degrees of freedom: places, minus the coefficients that belong to places (with the intercept)
limit <- qt(0.975, uniqueN(adults$place) - 2 - length(regions)) * after$se[2]

# ---- All values in one table ---------------------------------------------------------------------
results <- data.table(
  # Names of the tasks and of their checks
  task = rep(c("exercise", "second-survey", "worth", "regions"), c(2, 3, 3, 3)),
  check = c("Variance between places", "Intraclass correlation in per cent",
    "First survey", "Guess of the model", "Second survey",
    "Design effect", "Independent people", "Ratio of the standard errors",
    "Fall of the variance in per cent", "Coefficient of village", "Upper limit"),
  # Results of the second calculation
  value = c(split_i$between, 100 * icc,
    mean(mean_1[high]), mean(guess[high]), mean(mean_2[high]),
    effect, nrow(adults) / effect, ratio,
    100 * (1 - after$between / before$between), after$b[2], after$b[2] + limit)
)
results
