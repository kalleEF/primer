## ---- by-age ----
# Two age groups, only adults from 25 on
grown <- known[age >= 25]
grown[, group := fifelse(age >= 65, "65 and older", "25 to 64")]

# Dissatisfied people in each fifth of income per head, in per cent
per_age <- grown[, .(rate = 100 * weighted.mean(dissatisfied, weight, na.rm = TRUE)),
  keyby = .(group, fifth_per_head)]
per_age

# Lowest minus highest fifth in each age group, in percentage points
age_gaps <- per_age[, .(gap = rate[1] - rate[5]), keyby = group]
age_gaps

## ---- risk ----
# Weighted median: the first income at which half of all weights is reached
setorder(known, modified)
median_income <- known[cumsum(weight) >= sum(weight) / 2, modified[1]]
line <- 0.6 * median_income
line

# People below the line in per cent, for each group
at_risk <- c(
  all = known[, 100 * weighted.mean(modified < line, weight)],
  children = known[age < 14, 100 * weighted.mean(modified < line, weight)],
  aged_65 = known[age >= 65, 100 * weighted.mean(modified < line, weight)]
)
at_risk

## ---- missing ----
# Share of the people whose household did not state an income
people[, no_income := is.na(income)]
missing_share <- people[, 100 * sum(weight[no_income]) / sum(weight)]
missing_share

# Dissatisfied people without minus those with a stated income, in percentage points
difference_of <- function(d) d[!is.na(dissatisfied), 100 * (
  weighted.mean(dissatisfied[no_income], weight[no_income]) -
    weighted.mean(dissatisfied[!no_income], weight[!no_income]))]
missing_difference <- difference_of(people)
missing_difference

# New samples of households with all their members
all_ids <- unique(people$household)
setkey(people, household)
set.seed(1)
missing_draws <- replicate(200, difference_of(
  people[.(sample(all_ids, replace = TRUE)), allow.cartesian = TRUE]))
missing_limits <- quantile(missing_draws, probs = c(0.025, 0.975))
missing_limits
