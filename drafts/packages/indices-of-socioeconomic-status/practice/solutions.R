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
# Education in standard deviations of everybody
people[, edu_all_z := standardise(edu_points, weight)]

# Four numbers for any table of people: smokers without and with an income (per cent), and the
# gradient along education among everybody and among people with an index
four_numbers <- function(d) {
  # Points of smoking per standard deviation, with sex and age in the model
  gradient <- function(rows) {
    100 * coef(lm(smokes ~ edu_all_z + sex + age, data = rows, weights = weight))[["edu_all_z"]]
  }

  # Two shares in per cent, and two gradients
  c(without = d[is.na(income), 100 * weighted.mean(smokes, weight)],
    with = d[!is.na(income), 100 * weighted.mean(smokes, weight)],
    everybody = gradient(d), with_index = gradient(d[!is.na(index)]))
}
numbers <- four_numbers(people)
numbers

# Limits from 200 new samples of households: smokers without minus with an income, and the
# gradient of people with an index minus the one of everybody
all_households <- unique(people$household)
setkey(people, household)
set.seed(3)
draws <- replicate(200,
  four_numbers(people[.(sample(all_households, replace = TRUE)), allow.cartesian = TRUE]))
limits_smokers <- quantile(draws["without", ] - draws["with", ], c(0.025, 0.975))
limits_gradient <- quantile(draws["with_index", ] - draws["everybody", ], c(0.025, 0.975))
rbind(smokers = limits_smokers, gradient = limits_gradient)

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
