# Expected values of the tasks, calculated in another way: regressions on the rows of single people
# in base R, without the table of groups and without the package survey. At the end stand the
# intervals that the texts quote, from a jackknife over the sampled areas.
library(data.table)
people <- as.data.frame(fread("data/nhanes.csv"))
people <- people[people$education != "" & !is.na(people$smoker), ]

# Position of the five groups, from the highest to the lowest education
groups <- c("college degree", "some college", "high school", "grades 9 to 11", "grade 8 or less")
people$level <- match(people$education, groups)

# Task women: rank from the weights of single people. Everyone in a higher group counts in full,
# everyone in the same group by half.
women <- people[people$sex == "female", ]
total <- tapply(women$sample_weight, women$level, sum)
in_front <- outer(1:5, 1:5, function(own, other) (other < own) + (other == own) / 2)
women_ranks <- as.numeric(in_front %*% total) / sum(total)
women$rank <- women_ranks[women$level]

# Least squares on the rows of the people, each with the sample weight
women_line <- lm(smoker ~ rank, data = women, weights = sample_weight)

# Task logistic, in base R
total <- tapply(people$sample_weight, people$level, sum)
people$rank <- (as.numeric(in_front %*% total) / sum(total))[people$level]
people$unit <- people$sample_weight / mean(people$sample_weight)
logistic <- glm(smoker ~ rank, data = people, weights = unit, family = quasibinomial(),
  control = glm.control(epsilon = 1e-12))

# Predicted shares by hand: plogis() turns the log odds into a share
top <- plogis(coef(logistic)[[1]])
bottom <- plogis(sum(coef(logistic)))

# Younger and older adults: one line per age group, with ranks among people of the same age
young <- people[people$age < 45, ]
old <- people[people$age >= 65, ]
young_total <- tapply(young$sample_weight, young$level, sum)
old_total <- tapply(old$sample_weight, old$level, sum)
young$rank <- (as.numeric(in_front %*% young_total) / sum(young_total))[young$level]
old$rank <- (as.numeric(in_front %*% old_total) / sum(old_total))[old$level]
young_line <- coef(lm(smoker ~ rank, data = young, weights = sample_weight))
old_line <- coef(lm(smoker ~ rank, data = old, weights = sample_weight))

# Task group-sizes: change the weights of one age group until its education groups have the sizes of
# the other age group, then draw the line again. The curve on the log scale is for the explanation.
exchange_sizes <- function(data, own_total, other_total) {
  # By how much does each education group have to grow or shrink?
  change <- (other_total / sum(other_total)) / (own_total / sum(own_total))
  data$new_weight <- data$sample_weight * as.numeric(change)[data$level]

  # Ranks with the new weights
  new_total <- tapply(data$new_weight, data$level, sum)
  data$new_rank <- (as.numeric(in_front %*% new_total) / sum(new_total))[data$level]
  data$new_weight <- data$new_weight / mean(data$new_weight)

  # Line and curve through the rows of the people
  new_line <- coef(lm(smoker ~ new_rank, data = data, weights = new_weight))
  new_curve <- coef(glm(smoker ~ new_rank, data = data, weights = new_weight,
    family = quasipoisson()))

  # Slope index, ratio of both ends of the line, and relative index on the log scale
  c(SII = new_line[[2]], RII = sum(new_line) / new_line[[1]], RII_log_scale = exp(new_curve[[2]]))
}
old_new <- exchange_sizes(old, old_total, young_total)
young_new <- exchange_sizes(young, young_total, old_total)
rbind(old_with_sizes_of_young = old_new, young_with_sizes_of_old = young_new)

# Task relative-difference: one curve per age group in base R. The relative index of the older
# adults is divided by the one of the younger adults.
young$unit <- young$sample_weight / mean(young$sample_weight)
old$unit <- old$sample_weight / mean(old$sample_weight)
strict <- glm.control(epsilon = 1e-12)

# exp() of the difference between both slopes on the log scale is the ratio
young_curve <- glm(smoker ~ rank, data = young, weights = unit, family = quasipoisson(),
  control = strict)
old_curve <- glm(smoker ~ rank, data = old, weights = unit, family = quasipoisson(),
  control = strict)
log_ratio <- coef(old_curve)[["rank"]] - coef(young_curve)[["rank"]]

# The standard error by hand. Each person moves the coefficients a little: the residual times the
# explanatory variables, divided by the information in the data. These influences are added up in
# each sampled area. Their spread within the strata is the variance.
influence <- function(data, curve) {
  x <- cbind(1, data$rank)
  expected <- fitted(curve)
  information <- t(x) %*% (x * data$unit * expected)
  (x * data$unit * (data$smoker - expected)) %*% solve(information)
}

# The influence of everybody on the difference: older minus younger adults
moves <- rbind(
  data.frame(old[, c("stratum", "cluster")], move = influence(old, old_curve)[, 2]),
  data.frame(young[, c("stratum", "cluster")], move = -influence(young, young_curve)[, 2])
)
per_area <- aggregate(move ~ stratum + cluster, data = moves, FUN = sum)
variance <- sum(tapply(per_area$move, per_area$stratum, function(m) length(m) * var(m)))

# 62 areas minus 29 strata are 33, and the model has three coefficients besides the intercept
upper_limit <- exp(log_ratio + qt(0.975, df = 30) * sqrt(variance))

# Task two-countries: the slope index with the formula of the explainer, and the relative index as
# the solution of the two equations of a Poisson model
two_countries <- function(country, year = 2024) {
  # Both files, one year
  health <- read.csv("data/eurostat_health.csv")
  sizes <- read.csv("data/eurostat_education.csv")

  # Rows of this year only
  health <- health[health$year == year, ]
  sizes <- sizes[sizes$year == year, ]

  # Values and sizes from the highest to the lowest education
  order <- c("high", "medium", "low")
  y <- health$bad_health[health$country == country][match(order,
    health$education[health$country == country])]
  p <- sizes$share[sizes$country == country][match(order,
    sizes$education[sizes$country == country])]

  # Sizes that add up to 1, and the ranks
  p <- p / sum(p)
  x <- c(p[1] / 2, p[1] + p[2] / 2, 1 - p[3] / 2)

  # For a slope b, the intercept follows from the mean. The right slope makes the residuals
  # independent of the ranks.
  gap <- function(b) sum(p * x * (y - exp(b * x) * sum(p * y) / sum(p * exp(b * x))))
  b <- uniroot(gap, c(0, 10), tol = 1e-12)$root
  slope <- sum(p * (x - 0.5) * y) / sum(p * (x - 0.5)^2)

  # Both indices, the top of the line, and the slope index of the model on a log scale
  c(SII = slope, RII = exp(b), top_of_line = sum(p * y) - slope / 2,
    SII_log_scale = (exp(b) - 1) * sum(p * y) / sum(p * exp(b * x)))
}
germany <- two_countries("Germany")
italy <- two_countries("Italy")

# The same for all years, one row per country and year
all_years <- expand.grid(year = 2021:2025, country = c("Germany", "Italy"),
  stringsAsFactors = FALSE)
cbind(all_years, t(mapply(two_countries, all_years$country, all_years$year, USE.NAMES = FALSE)))

# All values in the order of the tasks. A line has its ends at the intercept (rank 0) and at the
# sum of both coefficients (rank 1).
results <- data.table(
  task = c("women", "women", "logistic", "logistic", rep("group-sizes", 4),
     rep("relative-difference", 2), rep("two-countries", 4)),

  # Names of the checks, as in tasks.json
  check = c("Rank of women with a high school diploma", "SII for women",
    "SII from the logistic model", "RII from the logistic model",
    "RII of the older adults with the sizes of the younger",
    "RII of the younger adults with the sizes of the older",
    "SII of the older adults with the sizes of the younger",
    "SII of the younger adults with the sizes of the older",
    "Ratio of the two relative indices", "Upper limit of the interval",

    # The two countries
    "SII for Germany, 2024", "SII for Italy, 2024", "RII for Germany, 2024",
    "RII for Italy, 2024"),

  # Ranks, slopes, and ratios of the ends
  value = c(women_ranks[3], coef(women_line)[["rank"]], bottom - top, bottom / top,
    old_new[["RII"]], young_new[["RII"]], old_new[["SII"]],
    young_new[["SII"]], exp(log_ratio), upper_limit, germany[["SII"]], italy[["SII"]],
    germany[["RII"]], italy[["RII"]])
)
results

# Intervals. The jackknife leaves out one sampled area at a time and gives its weight to the other
# areas of the same stratum. The ranks are calculated again each time. The package survey takes
# the ranks as known, so the comparison shows how much this matters.
areas <- unique(people[, c("stratum", "cluster")])
per_stratum <- table(areas$stratum)
parts <- list(all = people, young = people[people$age < 45, ], old = people[people$age >= 65, ])
intervals <- list()
for (part in names(parts)) {
  one <- parts[[part]]
  estimates <- matrix(NA, nrow(areas) + 1, 2)

  # Round 0 uses all areas, every other round leaves one out
  for (k in 0:nrow(areas)) {
    w <- one$sample_weight
    if (k > 0) {
      # The other areas of the stratum take over the weight of the one that is left out
      same <- one$stratum == areas$stratum[k]
      out <- same & one$cluster == areas$cluster[k]
      n_areas <- per_stratum[[as.character(areas$stratum[k])]]
      w[same] <- w[same] * n_areas / (n_areas - 1)
      w[out] <- 0
    }

    # Ranks with the weights of this round, then both models
    total <- tapply(w, factor(one$level, levels = 1:5), sum)
    one$rank <- (as.numeric(in_front %*% total) / sum(total))[one$level]
    one$w <- w / mean(w)
    line <- lm(smoker ~ rank, data = one, weights = w)
    curve <- glm(smoker ~ rank, data = one, weights = w, family = quasipoisson())
    estimates[k + 1, ] <- c(coef(line)[["rank"]], coef(curve)[["rank"]])
  }

  # Each area counts with (n - 1) / n of its stratum. The t distribution has 62 areas minus 29
  # strata, 33 degrees of freedom.
  n_areas <- as.numeric(per_stratum[as.character(areas$stratum)])
  distance <- sweep(estimates[-1, ], 2, estimates[1, ])
  error <- sqrt(colSums(distance^2 * (n_areas - 1) / n_areas))
  margin <- qt(0.975, df = 33) * error

  # The relative index is calculated on the log scale and then turned back into a ratio
  intervals[[part]] <- data.table(part = part, index = c("SII", "RII"),
    estimate = c(estimates[1, 1], exp(estimates[1, 2])),
    lower = c(estimates[1, 1] - margin[1], exp(estimates[1, 2] - margin[2])),
    upper = c(estimates[1, 1] + margin[1], exp(estimates[1, 2] + margin[2])))
}
rbindlist(intervals)

# How the data file was made (needs the R package NHANES 2.1.4)
# raw <- as.data.table(NHANES::NHANESraw)
# adults <- raw[Age >= 25, .(
#   survey = fcase(SurveyYr == "2009_10", "2009-2010", SurveyYr == "2011_12", "2011-2012"),
#   sex = as.character(Sex), age = Age,
#   education = fcase(Education == "College Grad", "college degree",
#     Education == "Some College", "some college", Education == "High School", "high school",
#     Education == "9 - 11th Grade", "grades 9 to 11", Education == "8th Grade", "grade 8 or less"),
#   smoker = fcase(Smoke100 == "No", 0L, SmokeNow == "Yes", 1L, SmokeNow == "No", 0L),
#   sample_weight = round(WTINT2YR), stratum = SDMVSTRA, cluster = SDMVPSU)]
