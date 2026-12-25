# Second route: calculates every expected value of tasks.json in a different way, and all intervals.
#
# The indices come from the package rineq, which works with single persons.
# The standard errors come from a jackknife: leave out one sampled area at a time, give its share to
# the other areas of the same stratum, repeat the calculation, and see how much the result moves.
# This respects the survey design, because people from the same area enter and leave together.
# The end of this file shows how the data file was made.
library(data.table)
library(rineq)

# The same data, read with base R
people <- read.csv("data/nhanes.csv")
adults <- people[complete.cases(people[, c("income_ratio", "smoker")]), ]
nonsmoker <- 1 - adults$smoker

# Groups of rows that are compared
everyone <- rep(TRUE, nrow(adults))
women <- adults$sex == "female"
men <- adults$sex == "male"
first <- women & adults$survey == "2009-2010"
second <- women & adults$survey == "2011-2012"

# One index for the chosen rows. `counted` is 1 for the people who are counted.
index <- function(rows, type, counted = adults$smoker, weight = adults$sample_weight) {
  # A wrong column name gives NULL, and ci() would then count everyone equally. Stop in that case.
  stopifnot(is.numeric(weight), is.numeric(counted), is.numeric(adults$income_ratio))
  ci(adults$income_ratio[rows], counted[rows], weights = weight[rows], type = type,
    method = "direct", rank_function = rank_gwt)$concentration_index
}

# All results that the texts report with an interval. `weight` changes in the jackknife below.
estimates <- function(weight) {
  c(
    # The whole population
    C = index(everyone, "CI", weight = weight),
    # Men minus women in three views. C and E are negative, so a negative difference means a
    # larger size among men.
    sexes_C = index(men, "CI", weight = weight) - index(women, "CI", weight = weight),
    sexes_C_nonsmokers = index(men, "CI", nonsmoker, weight) -
      index(women, "CI", nonsmoker, weight),
    sexes_E = index(men, "CIc", weight = weight) - index(women, "CIc", weight = weight),
    # Women: second round minus first round in three views
    rounds_C = index(second, "CI", weight = weight) - index(first, "CI", weight = weight),
    rounds_C_nonsmokers = index(second, "CI", nonsmoker, weight) -
      index(first, "CI", nonsmoker, weight),
    rounds_E = index(second, "CIc", weight = weight) - index(first, "CIc", weight = weight)
  )
}

# The jackknife is a pattern for other surveys with sampled areas. Change these places:
# 1. the file, the columns and the groups of rows at the top,
# 2. the columns income_ratio, smoker and sample_weight in index(),
# 3. the results in estimates(), which has to calculate each one from the weights alone, so that a
#    weight of zero removes a person,
# 4. the columns stratum, cluster and sample_weight in all lines below.
# Everything after the table `uncertainty` belongs to the tasks of the practice. Delete it.

# The results with the full weights
estimate <- estimates(adults$sample_weight)

# Sampled areas: clusters within strata
areas <- unique(adults[, c("stratum", "cluster")])

# A stratum with a single area would add nothing to the variance, and the intervals would become too
# narrow. Join such a stratum with a similar one. This line stops the script if there is one.
stopifnot(table(areas$stratum) > 1)

# Sum of the squared changes over all sampled areas
variance <- 0
for (i in seq_len(nrow(areas))) {
  same_stratum <- adults$stratum == areas$stratum[i]
  left_out <- same_stratum & adults$cluster == areas$cluster[i]

  # Stop if a column name is wrong, because nobody would be left out then
  stopifnot(any(left_out))
  number <- sum(areas$stratum == areas$stratum[i])

  # Weights without this area. The rest of the stratum takes over its share.
  weight <- adults$sample_weight
  weight[same_stratum] <- weight[same_stratum] * number / (number - 1)
  weight[left_out] <- 0
  variance <- variance + (number - 1) / number * (estimates(weight) - estimate)^2
}

# Degrees of freedom: sampled areas minus strata
freedom <- nrow(areas) - length(unique(areas$stratum))
standard_error <- sqrt(variance)

# Standard errors and 95 per cent intervals
uncertainty <- data.table(
  result = names(estimate),
  estimate = estimate,
  standard_error = standard_error,
  lower = estimate - qt(0.975, freedom) * standard_error,
  upper = estimate + qt(0.975, freedom) * standard_error
)
uncertainty

# One row for each check of tasks.json
C_nonsmokers_first <- index(first, "CI", nonsmoker)
E_first <- index(first, "CIc")
E_second <- index(second, "CIc")
results <- data.table(
  task = rep(c("other-views", "women-and-men", "headline"), c(3, 4, 4)),
  # The labels of the checks, task by task
  check = c(
    "C of the non-smokers", "Erreygers index", "Wagstaff index",
    "C for women", "C for men", "E for women", "E for men",
    "C of the non-smokers, first round", "E, second round", "Change in E, per cent",
    "Difference in E"
  ),
  # The values in the same order
  value = c(
    # The whole population, counted in three ways
    index(everyone, "CI", nonsmoker), index(everyone, "CIc"), index(everyone, "CIw"),
    # Women and men
    index(women, "CI"), index(men, "CI"), index(women, "CIc"), index(men, "CIc"),
    # Women in both rounds
    C_nonsmokers_first, E_second, 100 * (E_second - E_first) / E_first, estimate[["rounds_E"]]
  )
)
results

# How data/nhanes.csv was made from the table NHANESraw of the R package NHANES 2.1.4.
# To repeat it, copy these lines into a new script, remove the first # of each line, and compare.
#
#   library(data.table)
#   library(NHANES)
#   raw <- as.data.table(NHANESraw)
#   file <- raw[Age >= 20, .(
#     survey = fifelse(SurveyYr == "2009_10", "2009-2010", "2011-2012"),
#     sex = as.character(Sex),
#     income_ratio = Poverty,
#     smoker = fcase(
#       Smoke100 == "No", 0L,
#       Smoke100 == "Yes" & SmokeNow == "No", 0L,
#       Smoke100 == "Yes" & SmokeNow == "Yes", 1L
#     ),
#     sample_weight = round(WTINT2YR),
#     stratum = SDMVSTRA,
#     cluster = SDMVPSU
#   )]
#   all.equal(file, fread("data/nhanes.csv"), check.attributes = FALSE)
