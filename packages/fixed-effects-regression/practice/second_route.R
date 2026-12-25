# Second route: calculates every expected value of tasks.json in a different way, and the standard
# errors and intervals that the texts quote.
#
# It uses matrices in base R: indicator variables for states and years instead of deviations, and
# clustered standard errors with the formula of Cameron and Miller (2015, equations 10 to 12).
# The end of this file shows how the data file was made.
library(data.table)

# The same data, read with base R
roads <- read.csv("data/roads.csv")
rate <- roads$deaths / roads$population * 10000
state <- factor(roads$state)
year <- factor(roads$year)

# Least squares with a matrix x, for the outcome y. Rows of the same state form a cluster.
# `counted` is the number of coefficients that the small-sample correction counts, the constant
# included. Effects for states are left out, because each of them lies within one cluster.
fit <- function(x, y, counted) {
  # Coefficients and residuals
  bread <- solve(crossprod(x))
  b <- bread %*% crossprod(x, y)
  e <- (y - x %*% b)[, 1]
  # Products of x and the residuals, added up within each state
  scores <- rowsum(x * e, state)
  g <- nrow(scores)
  n <- nrow(x)
  # Variance with the small-sample correction, then the interval with g - 1 degrees of freedom
  v <- bread %*% crossprod(scores) %*% bread * g / (g - 1) * (n - 1) / (n - counted)
  half <- qt(0.975, g - 1) * sqrt(diag(v))
  cbind(slope = b[, 1], se = sqrt(diag(v)), lower = b[, 1] - half, upper = b[, 1] + half)
}

# Simple regression, effects for states, and effects for states and years
simple <- fit(cbind(1, tax = roads$beer_tax), rate, 2)["tax", ]
states_only <- fit(cbind(tax = roads$beer_tax, model.matrix(~ 0 + state)), rate, 1 + 1)["tax", ]
both <- fit(cbind(tax = roads$beer_tax, model.matrix(~ 0 + state + year)), rate, 1 + 6 + 1)["tax", ]
rbind(simple, states_only, both)

# Task two-years: a table with one column per year, and the slope as covariance divided by variance
tax <- tapply(roads$beer_tax, list(state, year), sum)
death <- tapply(rate, list(state, year), sum)
change_tax <- tax[, "1988"] - tax[, "1982"]
change_rate <- death[, "1988"] - death[, "1982"]
two_years <- cov(change_tax, change_rate) / var(change_tax)

# Its interval with the ordinary standard error of a line through 48 points
rest <- change_rate - mean(change_rate) - two_years * (change_tax - mean(change_tax))
se_two_years <- sqrt(sum(rest^2) / 46 / sum((change_tax - mean(change_tax))^2))
two_years + c(-1, 1) * qt(0.975, 46) * se_two_years

# Task realistic-change: the spread within the states from the residuals of a regression on states
typical <- sd(resid(lm(roads$beer_tax ~ state)))
effect <- both[["slope"]] * typical
c(typical = typical, effect = effect, deaths = effect * 5e6 / 1e4)

# The interval of this effect, and road deaths per year in an average state with 5 million residents
both[c("lower", "upper")] * typical
mean(rate) * 5e6 / 1e4

# Task economy
terms <- cbind(tax = roads$beer_tax, roads$unemployment, log(roads$income))
economy <- fit(cbind(terms, model.matrix(~ 0 + state + year)), rate, 3 + 6 + 1)["tax", ]
economy

# Task both-comparisons: the slope between the states from 48 means
mean_tax <- rowMeans(tax)
mean_rate <- rowMeans(death)
between <- cov(mean_tax, mean_rate) / var(mean_tax)

# Share of the variation of the tax that lies within the states
sum(resid(lm(roads$beer_tax ~ state))^2) / sum((roads$beer_tax - mean(roads$beer_tax))^2)

# Expected values of all tasks
within <- states_only[["slope"]]
results <- data.table(
  task = c("two-years", "realistic-change", "realistic-change", "economy", "both-comparisons",
    "both-comparisons"),
  # The names as in tasks.json, then the values in the same order
  check = c("Slope of the line through the changes", "Change per 10,000 residents",
    "Deaths per year in a state with 5 million residents", "Slope of the tax",
    "Slope within the states", "Slope between the states"),
  value = c(two_years, effect, effect * 5e6 / 1e4, economy[["slope"]], within, between)
)
results

# How data/roads.csv was made from the data set Fatalities of the R package AER (version 1.2-17):
#   load("Fatalities.rda")
#   d <- as.data.table(Fatalities)
#   d[, state := state.name[match(toupper(as.character(state)), state.abb)]]
#   roads <- d[, .(state, year = as.integer(as.character(year)), deaths = as.integer(fatal),
#     population = round(pop), beer_tax = round(beertax, 6), unemployment = round(unemp, 1),
#     income = round(income))]
#   setorder(roads, state, year)
