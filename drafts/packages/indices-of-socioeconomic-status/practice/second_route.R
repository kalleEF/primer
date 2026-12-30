# A second way to the results of the tasks: regressions solved with matrices in base R, places in
# the line of incomes counted person by person, and intervals from the pull of whole households.
library(data.table)
people <- read.csv("data/people.csv")
w <- people$weight

# ---- 1. The points ------------------------------------------------------------------------------
# Education: average income of each level, put between 1 and 7
known <- !is.na(people$income)
average <- tapply((people$income * w)[known], people$education[known], sum) /
  tapply(w[known], people$education[known], sum)
edu <- 1 + 6 * (average[people$education] - min(average)) / (max(average) - min(average))
job <- 1 + 6 * (people$isei - 11) / 78

# Income: share of the people below, plus half of those with the same income
sorted <- sort(unique(people$income))
per_income <- sapply(sorted, function(x) sum(w[which(people$income == x)]))
below <- c(0, cumsum(per_income)[-length(per_income)])
place <- ((below + per_income / 2) / sum(per_income))[match(people$income, sorted)]
income <- 1 + floor(13 * place - 1e-12) / 2

# ---- 2. Weighted regression with matrices -------------------------------------------------------
# Slope of an outcome per standard deviation of a score, with sex and age, and the pull of each
# person on this slope
fit <- function(score, outcome, rows) {
  s <- score[rows]
  v <- w[rows] / sum(w[rows])
  z <- (s - sum(v * s)) / sqrt(sum(v * s^2) - sum(v * s)^2)

  # The normal equations of the regression
  x <- cbind(1, z, people$sex[rows] == "male", people$age[rows])
  y <- 100 * outcome[rows]
  inverse <- solve(crossprod(x * v, x))
  b <- inverse %*% crossprod(x * v, y)

  # People outside the rows pull with zero
  pull <- numeric(length(score))
  pull[rows] <- (x %*% inverse)[, 2] * v * as.vector(y - x %*% b)
  list(slope = b[2], pull = pull)
}

# ---- 3. The tasks -------------------------------------------------------------------------------
index <- edu + job + income
has <- !is.na(index)
weights_smokes <- fit(2 * edu + job + income, people$smokes, has)$slope
weights_health <- fit(2 * edu + job + income, people$dissatisfied, has)$slope

# Smokers among people without an income
no_income <- 100 * sum((w * people$smokes)[!known]) / sum(w[!known])

# Education among everybody, and among people with an index in the same unit
everybody <- fit(edu, people$smokes, rep(TRUE, nrow(people)))$slope
sd_of <- function(x, v) sqrt(sum(v * x^2) / sum(v) - (sum(v * x) / sum(v))^2)
with_index <- fit(edu, people$smokes, has)$slope * sd_of(edu, w) / sd_of(edu[has], w[has])

# Filled index, and the interval of its difference from the complete cases
filled <- edu + job + ifelse(is.na(income), (edu + job) / 2, income)
a <- fit(filled, people$smokes, !is.na(job))
b <- fit(index, people$smokes, has)
error <- sqrt(sum(tapply(a$pull - b$pull, people$household, sum)^2))

# 1.96 standard errors to each side
limits <- a$slope - b$slope + c(-1.96, 1.96) * error

# The checks of the tasks, with the same names
checks <- c("Smoking along the new index", "Dissatisfaction with health along the new index",
  "Smokers among people without an income", "Gradient along education, everybody",
  "Gradient along education, people with an index", "Gradient of the filled index",
  "Lower limit, filled minus complete", "Upper limit, filled minus complete")

# All values in one table
results <- data.table(
  task = c("weights", "weights", rep("no-income", 3), rep("fill-in", 3)),
  check = checks,
  value = c(weights_smokes, weights_health, no_income, everybody, with_index, a$slope, limits)
)
results
