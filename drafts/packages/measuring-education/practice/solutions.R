## ---- women ----
# Women by period and level: smokers in per cent
women <- poland[sex == "female"]
women_levels <- women[, .(rank = weighted.mean(rank, weight),
  smoking = 100 * weighted.mean(smokes, weight)), keyby = .(period, education)]
women_levels

# Primary minus tertiary education, in points, for each period
women_certificates <- women_levels[, .(gap = smoking[1] - smoking[4]), keyby = period]
women_certificates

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
# Smokers by level in this cohort, in per cent
smoking <- men[cohort == 1970, .(smoking = 100 * weighted.mean(smokes, weight)),
  keyby = education]
smoking

# The lowest fifth holds everybody with primary education and some with vocational education
from_primary <- one[education == "primary", share]
from_vocational <- 0.2 - from_primary

# Smokers in the lowest fifth, in per cent
lowest_fifth <- (from_primary * smoking[education == "primary", smoking] +
  from_vocational * smoking[education == "vocational", smoking]) / 0.2
lowest_fifth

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
