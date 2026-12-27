# Second route: calculates every expected value of tasks.json in a different way, and the standard
# errors and intervals that the texts quote.
#
# It uses matrices in base R, with indicator variables for states and years, and clustered standard
# errors with the formula of Cameron and Miller (2015, equations 10 to 12).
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

# What is left of the tax after the effects for states and years: residuals of a regression on both
left <- resid(lm(roads$beer_tax ~ state + year))

# Task realistic-change: its spread times the slope
typical <- sd(left)
effect <- both[["slope"]] * typical
c(typical = typical, effect = effect, deaths = effect * 5e6 / 1e4)

# The interval of this effect, and road deaths per year in an average state with 5 million residents
both[c("lower", "upper")] * typical
mean(rate) * 5e6 / 1e4

# Shares of the states in the sum of the squares, and the part of the 30 states whose tax fell to 81
# per cent of its value
shares <- tapply(left^2, state, sum) / sum(left^2)
round(head(sort(shares, decreasing = TRUE), 3), 3)
same <- round(tax[, "1988"] / tax[, "1982"], 2) == 0.81
c(states = sum(same), share = sum(shares[same]))

# The slope in these 30 states and in the 18 others. Each group gets its own effects for the years.
in_30 <- same[as.character(state)]
by_group <- function(rows) {
  # The effects for states and years are taken out first, then the slope and its interval follow as
  # above, with one cluster per state
  x <- resid(lm(roads$beer_tax[rows] ~ droplevels(state[rows]) + year[rows]))
  y <- resid(lm(rate[rows] ~ droplevels(state[rows]) + year[rows]))
  b <- sum(x * y) / sum(x^2)
  # Products of x and the residuals, added up within each state, then the standard error
  scores <- rowsum(x * (y - b * x), droplevels(state[rows]))
  g <- nrow(scores)
  n <- sum(rows)
  se <- sqrt(sum(scores^2) / sum(x^2)^2 * g / (g - 1) * (n - 1) / (n - 8))
  c(slope = b, lower = b - qt(0.975, g - 1) * se, upper = b + qt(0.975, g - 1) * se)
}
rbind(in_30 = by_group(in_30), in_18 = by_group(!in_30))

# Tax and deaths of both groups in the first and in the last year, and the difference in
# differences with its interval from a comparison of two means
rbind(tax_30 = colMeans(tax[same, c("1982", "1988")]),
  tax_18 = colMeans(tax[!same, c("1982", "1988")]),
  deaths_30 = colMeans(death[same, c("1982", "1988")]),
  deaths_18 = colMeans(death[!same, c("1982", "1988")]))
mean(change_rate[!same]) - mean(change_rate[same])
t.test(change_rate[!same], change_rate[same])$conf.int

# The three comparisons behind the slope of both. Within the groups, each has its own effects for
# the years. The rest is the comparison between them.
inside <- resid(lm(roads$beer_tax ~ state + year * in_30))
outside <- left - inside
part <- function(x) c(share = sum(x^2) / sum(left^2), slope = sum(x * rate) / sum(x^2))
rbind(among_30 = part(inside * in_30), among_18 = part(inside * !in_30), between = part(outside))

# Two states hold two thirds of the squares among the 30
round(head(sort(tapply((inside * in_30)^2, state, sum), decreasing = TRUE), 3) /
  sum((inside * in_30)^2), 3)

# The tax on paper, relative to 1982 and to the median path of the 30 states: two of them differ in
# single years, and all 18 others lie above 1 in 1988
paper <- tax / tax[, "1982"]
paper <- sweep(paper, 2, apply(paper[same, ], 2, median), "/")
round(paper[same & apply(abs(paper - 1), 1, max) > 0.01, ], 2)
range(paper[!same, "1988"])

# Task europe: a table with one row per country and one column per year. Subtracting the means of
# the rows takes out the effects for the countries, subtracting those of the columns the effects for
# the years. This works because the table is complete.
europe <- read.csv("data/europe.csv")
jobs <- tapply(europe$unemployment, list(europe$country, europe$year), sum)
dead <- tapply(europe$death_rate, list(europe$country, europe$year), sum)
by_country <- function(m) m - rowMeans(m)
both_ways <- function(m) sweep(by_country(m), 2, colMeans(by_country(m)))
slope_eu <- function(x, y) sum(x * y) / sum(x^2)
eu_country <- slope_eu(by_country(jobs), by_country(dead))
eu_both <- slope_eu(both_ways(jobs), both_ways(dead))

# The clustered standard error: products of exposure and residual, added up within each country.
# The correction counts the slope, ten effects for years and the constant.
rest_eu <- both_ways(dead) - eu_both * both_ways(jobs)
se_eu <- sqrt(sum(rowSums(both_ways(jobs) * rest_eu)^2)) / sum(both_ways(jobs)^2) *
  sqrt(27 / 26 * 296 / (297 - 12))
eu_upper <- eu_both + qt(0.975, 26) * se_eu

# What the text says about a typical change, about Greece, and about the average country
spread <- sqrt(sum(both_ways(jobs)^2) / 296)
c(spread = spread, effect = spread * eu_both, upper = spread * eu_upper,
  lower = spread * (eu_both - qt(0.975, 26) * se_eu))
sum(both_ways(jobs)["Greece", ]^2) / sum(both_ways(jobs)^2)
others <- rownames(jobs) != "Greece"
slope_eu(both_ways(jobs[others, ]), both_ways(dead[others, ]))
colMeans(dead)[c("2009", "2019")]

# The jackknife: the slope without one state after the other, its standard error and the interval
jackknife <- function(rows) {
  # The slope for a selection of rows, after both sets of effects have been taken out
  slope_of <- function(rows) {
    x <- resid(lm(roads$beer_tax[rows] ~ droplevels(state[rows]) + year[rows]))
    sum(x * rate[rows]) / sum(x^2)
  }
  # All states, then without one after the other
  b <- slope_of(rows)
  without <- sapply(levels(droplevels(state[rows])), function(one) slope_of(rows & state != one))
  # The scatter of these slopes gives the standard error
  g <- length(without)
  se <- sqrt((g - 1) / g * sum((without - b)^2))
  c(slope = b, se = se, lower = b - qt(0.975, g - 1) * se, upper = b + qt(0.975, g - 1) * se)
}
rbind(all_48 = jackknife(rep(TRUE, 336)), among_30 = jackknife(in_30))

# Task economy
terms <- cbind(tax = roads$beer_tax, roads$unemployment, log(roads$income))
economy <- fit(cbind(terms, model.matrix(~ 0 + state + year)), rate, 3 + 6 + 1)["tax", ]
economy

# How the tax goes along with unemployment and income, given states and years
fit(cbind(tax = roads$beer_tax, model.matrix(~ 0 + state + year)), roads$unemployment, 8)["tax", 1]
fit(cbind(tax = roads$beer_tax, model.matrix(~ 0 + state + year)), log(roads$income), 8)["tax", 1]

# Random effects with one slope: an average of the slopes within and between the states. For given
# variances, the estimate is a regression on values from which only a part of the mean is
# subtracted. optimize() finds this part, theta.
mean_tax <- rowMeans(tax)
mean_rate <- rowMeans(death)
tax_of_state <- mean_tax[as.character(state)]
rate_of_state <- mean_rate[as.character(state)]
partial <- function(theta) {
  lm(I(rate - theta * rate_of_state) ~ I(rep(1 - theta, 336)) + I(roads$beer_tax -
    theta * tax_of_state) - 1)
}
# Restricted log likelihood of the model, up to a constant, for seven years per state
minus_likelihood <- function(theta) {
  model <- partial(theta)
  x <- model.matrix(model)
  (336 - 2) / 2 * log(sum(resid(model)^2)) - 48 * log(1 - theta) +
    determinant(crossprod(x))$modulus / 2
}
theta <- optimize(minus_likelihood, c(0, 0.999), tol = 1e-9)$minimum
c(theta = theta, slope = coef(partial(theta))[[2]])

# Task both-comparisons: the slope between the states from 48 means, the slope within them from
# indicator variables
unemployed <- tapply(roads$unemployment, list(state, year), sum)
between <- cov(rowMeans(unemployed), mean_rate) / var(rowMeans(unemployed))
within <- coef(lm(rate ~ roads$unemployment + state))[[2]]

# Their intervals: both variables in one model, with clusters by state
mean_of_state <- rowMeans(unemployed)[as.character(state)]
fit(cbind(1, within = roads$unemployment - mean_of_state, between = mean_of_state), rate, 3)

# When does the jackknife fail? A policy without any effect starts in some of 16 regions, everywhere
# in the same year. With effects for years, its slope is the mean change of these regions minus the
# mean change of the others. In how many of 100 studies does the interval miss zero? Five are right.
misses <- function(with_policy, regions = 16, studies = 20000) {
  set.seed(1)
  policy <- seq_len(regions) <= with_policy
  change <- matrix(rnorm(regions * studies), regions)

  # The slope from the regions in keep, in every study
  slope <- function(keep) {
    colMeans(change[keep & policy, , drop = FALSE]) -
      colMeans(change[keep & !policy, , drop = FALSE])
  }
  all <- slope(rep(TRUE, regions))

  # Leave out one region after the other, as in the script for your own data
  without <- sapply(seq_len(regions), function(i) slope(seq_len(regions) != i))
  error <- sqrt((regions - 1) / regions * rowSums((without - all)^2))
  round(100 * mean(abs(all) > qt(0.975, regions - 1) * error))
}
sapply(c(two = 2, eight = 8, fourteen = 14), misses)

# Expected values of all tasks
results <- data.table(
  task = c("two-years", "realistic-change", "realistic-change", "economy", "both-comparisons",
    "both-comparisons", "europe", "europe", "europe"),
  # The names as in tasks.json, then the values in the same order
  check = c("Slope of the line through the changes", "Change per 10,000 residents",
    "Deaths per year in a state with 5 million residents", "Slope of the tax",
    "Slope within the states", "Slope between the states", "Slope within the countries",
    "Slope with effects for countries and years", "Upper limit of the interval"),
  value = c(two_years, effect, effect * 5e6 / 1e4, economy[["slope"]], within, between,
    eu_country, eu_both, eu_upper)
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
