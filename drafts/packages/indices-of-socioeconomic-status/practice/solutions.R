## ---- weights ----
# Education counts twice
complete[, index_2 := 2 * edu_points + job_points + income_points]
complete[, index_2_z := standardise(index_2, weight)]

# Both gradients in percentage points per standard deviation
model_smokes <- lm(smokes ~ index_2_z + sex + age, data = complete, weights = weight)
smokes_2 <- 100 * coef(model_smokes)[["index_2_z"]]
model_health <- lm(dissatisfied ~ index_2_z + sex + age, data = complete, weights = weight)
health_2 <- 100 * coef(model_health)[["index_2_z"]]
c(smokes = smokes_2, health = health_2)

# Smoking along the new index minus the usual one: limits from 200 new samples
slope <- function(d, formula) 100 * coef(lm(formula, data = d, weights = weight))[[2]]
set.seed(2)
change <- replicate(200, {
  d <- new_sample()
  slope(d, smokes ~ index_2_z + sex + age) - slope(d, smokes ~ index_z + sex + age)
})
quantile(change, c(0.025, 0.975))

## ---- no-income ----
# Per cent of smokers among people without (TRUE) and with (FALSE) an empty income
by_answer <- people[, .(people = .N, smokes = 100 * weighted.mean(smokes, weight)),
  keyby = .(no_income = is.na(income))]
by_answer

# Education in standard deviations of everybody
people[, edu_all_z := standardise(edu_points, weight)]

# Points of smoking per standard deviation, among everybody and among people with an index
slope_all <- 100 * coef(lm(smokes ~ edu_all_z + sex + age, data = people,
  weights = weight))[["edu_all_z"]]
slope_index <- 100 * coef(lm(smokes ~ edu_all_z + sex + age, data = people[!is.na(index)],
  weights = weight))[["edu_all_z"]]
c(everybody = slope_all, with_index = slope_index)

## ---- fill-in ----
# Everybody with a job. An empty income part gets the average of the other two parts.
with_job <- people[!is.na(job_points)]
with_job[, income_filled := fifelse(is.na(income_points), (edu_points + job_points) / 2,
  income_points)]
with_job[, index_filled := edu_points + job_points + income_filled]

# Both versions of the index in standard deviations of the people whom they describe. The rows
# without an income stay empty in the second column.
with_job[, filled_z := standardise(index_filled, weight)]
with_job[!is.na(index), complete_z := standardise(index, weight)]

# Gradient of the filled index, and its difference from the complete cases
one_slope <- function(d, formula) 100 * coef(lm(formula, data = d, weights = weight))[[2]]
filled <- one_slope(with_job, smokes ~ filled_z + sex + age)
filled_minus_complete <- function(d) {
  one_slope(d, smokes ~ filled_z + sex + age) - one_slope(d, smokes ~ complete_z + sex + age)
}
c(filled = filled, difference = filled_minus_complete(with_job))

# 200 new samples of whole households
job_households <- unique(with_job$household)
setkey(with_job, household)
set.seed(1)
job_draws <- replicate(200, filled_minus_complete(
  with_job[.(sample(job_households, replace = TRUE)), allow.cartesian = TRUE]))
limits <- quantile(job_draws, c(0.025, 0.975))
limits
