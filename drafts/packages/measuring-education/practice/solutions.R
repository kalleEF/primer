## ---- women ----
# Women by period and level: average rank, and smokers in per cent
women <- poland[sex == "female"]
women_levels <- women[, .(rank = weighted.mean(rank, weight),
  smoking = 100 * weighted.mean(smokes, weight)), keyby = .(period, education)]
women_levels

# How far primary and tertiary education stand apart, and the gap between them in points
women_gaps <- women_levels[, .(way = rank[4] - rank[1], gap = smoking[1] - smoking[4]),
  keyby = period]
women_gaps

# Growth of the gap if only the borders had moved: the early gap on the way of the late period,
# minus the early gap
women_borders <- women_gaps[, gap[1] / way[1] * way[2] - gap[1]]
women_borders

# From the bottom to the top: the slope of a line, turned round, in points
women_ends <- women[, .(gap = -100 * coef(lm(smokes ~ rank, weights = weight))[[2]]),
  keyby = period]
women_ends

# Interval of the change from the bottom to the top: lower and upper limit
set.seed(1)
women_draws <- replicate(200, changes_of(new_sample(women)))
women_limits <- quantile(women_draws["ends", ], probs = c(0.025, 0.975))
women_limits

## ---- lowest-fifth ----
# Smokers in the lowest fifth of the people in a table, in per cent
fifth_of <- function(people) {
  parts <- people[, .(weight = sum(weight), smoking = 100 * weighted.mean(smokes, weight)),
    keyby = education]
  parts[, share := weight / sum(weight)]

  # The lowest fifth holds everybody with primary education and some with vocational education
  from_primary <- parts$share[1]
  from_vocational <- 0.2 - from_primary

  # Average of both parts
  (from_primary * parts$smoking[1] + from_vocational * parts$smoking[2]) / 0.2
}
cohort_1970 <- men[cohort == 1970]
lowest_fifth <- fifth_of(cohort_1970)
lowest_fifth

# Interval from 200 new samples of these men: lower and upper limit
set.seed(3)
fifth_limits <- quantile(replicate(200, fifth_of(new_sample(cohort_1970))), c(0.025, 0.975))
fifth_limits

## ---- years ----
# Men of the late period with a value for the years of schooling
late_men <- poland[sex == "male" & period == "late" & !is.na(school)]
slope_of <- function(people) {
  100 * coef(lm(smokes ~ school, people, weights = weight))[["school"]]
}
per_year <- slope_of(late_men)
per_year

# Real share of smokers and average of the line for each level
late_men[, line := fitted(lm(smokes ~ school, weights = weight))]
fit <- late_men[, .(
  years = weighted.mean(school, weight),
  real = 100 * weighted.mean(smokes, weight),
  line = 100 * weighted.mean(line, weight)
), keyby = education]
fit

# Real share minus the average of the line, in points
misfit <- fit[, real - line]
misfit

# Interval of the slope from new samples of people
set.seed(2)
year_limits <- quantile(replicate(200, slope_of(new_sample(late_men))), c(0.025, 0.975))
year_limits
