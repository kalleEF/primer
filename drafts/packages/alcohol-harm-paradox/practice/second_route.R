# The same results on a second way: tables of counts, a test of two shares, a table of rates with
# matrices, a model for the interval, and Newton steps in place of glm()
library(data.table)
spain <- fread("data/spain.csv")
scotland <- fread("data/scotland.csv")

# ---- Task 1: women ---
women <- spain[sex == "female"]
groups <- split(women, women$education)
abstain <- 100 - 100 * sapply(groups, function(g) sum(g$drinker == "current") / nrow(g))
average <- sapply(groups, function(g) sum(g$grams) / nrow(g))

# Difference of two shares and its interval from the test of two shares, in points
yes <- sapply(groups, function(g) sum(g$binge))
test <- prop.test(yes[2:1], sapply(groups, nrow)[2:1], correct = FALSE)
difference <- 100 * (test$estimate[[1]] - test$estimate[[2]])

# ---- Task 2: education ---
# Two matrices, events and years: levels in rows, higher and lower group in columns
names_in_order <- c("none", "light", "moderate", "heavy", "excessive")
edu <- scotland[position == "education"][order(group, match(drinking, names_in_order))]
events <- matrix(edu$events, 5)
years <- matrix(edu$person_years, 5)
rates <- 1000 * events / years

# Gap from the sums, and expected events of the lower group with the shares of the higher one
gap_now <- 1000 * diff(colSums(events) / colSums(years))
gap_equal <- 1000 * (sum(prop.table(years[, 1]) * events[, 2] / years[, 2]) -
  sum(events[, 1]) / sum(years[, 1]))

# ---- Task 3: interval of a ratio ---
# The coefficient of a Poisson model with two rows, and its standard error
fit <- glm(events[1, ] ~ c(0, 1), family = poisson, offset = log(years[1, ]))
s <- summary(fit)$coefficients[2, 1:2]
limits <- exp(s[1] + c(-1.96, 1.96) * s[2])

# ---- Task 4: hidden drinking ---
# Newton steps for the same Poisson model, written with matrices
y <- c(events[2:5, ])
x <- cbind(1, rep(c(5, 14, 28, 60), 2), rep(0:1, each = 4))
n <- c(years[2:5, ])
b <- c(log(sum(y) / sum(n)), 0, 0)
for (i in 1:50) {
  expected <- n * exp(drop(x %*% b))
  b <- b + solve(crossprod(x, expected * x), crossprod(x, y - expected))[, 1]
}

# ---- All values in one table ---
results <- data.table(
  # Names of the tasks and of their checks
  task = rep(c("women", "education", "ratio", "hidden"), c(4, 3, 2, 2)),
  check = c("No alcohol, low education", "Average, low education", "Difference in heavy sessions",
    "Lower limit", "Ratio among excessive drinkers", "Gap now", "Gap with equal drinking",
    "Lower limit", "Upper limit", "Units for a doubling", "Hidden units"),

  # Results of the second calculation
  value = c(abstain[["low"]], average[["low"]], difference, 100 * test$conf.int[1],
    rates[5, 2] / rates[5, 1], gap_now, gap_equal, limits, log(2) / b[2], b[3] / b[2])
)
results
