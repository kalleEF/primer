# Second route: calculates every expected value of tasks.json in a different way.
# The indices come from the package rineq, which works with single persons.
# The standard errors come from a jackknife: leave out one sampled area at a time, give its share to
# the other areas of the same stratum, repeat the calculation, and see how much the result moves.
library(data.table)
library(rineq)

# The same data, read with base R
people <- read.csv("data/nhanes.csv")
adults <- people[complete.cases(people[, c("income_ratio", "smoker")]), ]
women <- adults$sex == "female"
second <- adults$survey == "2011-2012"

# One index for the chosen rows. `counted` is 1 for the people who are counted.
index <- function(rows, type, counted = adults$smoker, weight = adults$sample_weight) {
  ci(adults$income_ratio[rows], counted[rows], weights = weight[rows], type = type,
    method = "direct", rank_function = rank_gwt)$concentration_index
}
everyone <- rep(TRUE, nrow(adults))

# Task 3: both rounds of the survey among women
C_first <- index(women & !second, "CI")
C_second <- index(women & second, "CI")
E_first <- index(women & !second, "CIc")
E_second <- index(women & second, "CIc")

# One row for each check of tasks.json: first the whole population, counted in three ways
other_views <- data.table(
  task = "other-views",
  check = c("C of the non-smokers", "Erreygers index", "Wagstaff index"),
  value = c(
    index(everyone, "CI", counted = 1 - adults$smoker), index(everyone, "CIc"),
    index(everyone, "CIw")
  )
)

# Women and men
women_and_men <- data.table(
  task = "women-and-men",
  check = c("C for women", "C for men", "E for women", "E for men"),
  value = c(index(women, "CI"), index(!women, "CI"), index(women, "CIc"), index(!women, "CIc"))
)

# Change among women in per cent of the first round, and as a difference
headline <- data.table(
  task = "headline",
  check = c("Change in C, per cent", "Change in E, per cent", "Difference in E"),
  value = c(
    100 * (C_second - C_first) / C_first, 100 * (E_second - E_first) / E_first,
    E_second - E_first
  )
)

# All results in one table
results <- rbind(other_views, women_and_men, headline)
results

# Differences that the texts report. `weight` changes in the jackknife below.
differences <- function(weight) {
  nonsmokers <- 1 - adults$smoker
  c(
    # Men minus women, for smokers, non-smokers and in absolute terms
    sexes_C = index(!women, "CI", weight = weight) - index(women, "CI", weight = weight),
    sexes_C_nonsmokers = index(!women, "CI", nonsmokers, weight) -
      index(women, "CI", nonsmokers, weight),
    sexes_E = index(!women, "CIc", weight = weight) - index(women, "CIc", weight = weight),
    # Women: second round minus first round
    rounds_C = index(women & second, "CI", weight = weight) -
      index(women & !second, "CI", weight = weight),
    rounds_E = index(women & second, "CIc", weight = weight) -
      index(women & !second, "CIc", weight = weight)
  )
}
estimate <- differences(adults$sample_weight)

# Sampled areas: clusters within strata
areas <- unique(adults[, c("stratum", "cluster")])
variance <- 0
for (i in seq_len(nrow(areas))) {
  same_stratum <- adults$stratum == areas$stratum[i]
  left_out <- same_stratum & adults$cluster == areas$cluster[i]
  number <- sum(areas$stratum == areas$stratum[i])

  # Weights without this area. The rest of the stratum takes over its share.
  weight <- adults$sample_weight
  weight[same_stratum] <- weight[same_stratum] * number / (number - 1)
  weight[left_out] <- 0
  variance <- variance + (number - 1) / number * (differences(weight) - estimate)^2
}

# Degrees of freedom: sampled areas minus strata
freedom <- nrow(areas) - length(unique(areas$stratum))

# Standard errors and 95 per cent intervals
uncertainty <- data.table(
  difference = names(estimate),
  estimate = estimate,
  standard_error = sqrt(variance),
  lower = estimate - qt(0.975, freedom) * sqrt(variance),
  upper = estimate + qt(0.975, freedom) * sqrt(variance)
)
uncertainty
