## ---- women ----
# One row per education group, women only
women <- adults[sex == "female", .(
  weight_sum = sum(sample_weight),
  smoking = sum(sample_weight * smoker) / sum(sample_weight)
), keyby = education]
women[, share := weight_sum / sum(weight_sum)]

# Rank among women: everyone in front plus half of the group itself
women[, rank := cumsum(share) - share / 2]

# Slope of the line through the five groups: numerator and denominator in one expression
women_mean <- women[, sum(share * smoking)]
SII_women <- women[, sum(share * (rank - 0.5) * (smoking - women_mean)) /
  sum(share * (rank - 0.5)^2)]
SII_women

## ---- logistic ----
# Logistic regression for all adults
logistic <- svyglm(smoker ~ rank, design = design, family = quasibinomial())

# Predicted shares at the top and at the bottom of the ranking, in this order. vcov = TRUE keeps
# their uncertainty for the intervals.
ends <- predict(logistic, newdata = data.frame(rank = c(0, 1)), type = "response", vcov = TRUE)
share_top <- coef(ends)[[1]]
share_bottom <- coef(ends)[[2]]
c(top = share_top, bottom = share_bottom)

# Both indices from the two shares: bottom minus top, and bottom divided by top
SII_logistic <- share_bottom - share_top
RII_logistic <- share_bottom / share_top

# For comparison: the exponentiated coefficient of the rank
exp_b <- exp(coef(logistic)[["rank"]])
c(SII = SII_logistic, RII = RII_logistic, exp_b = exp_b)

# Intervals: svycontrast() calculates with the shares, which are called `1` and `2`, and carries
# their uncertainty along. The ratio is treated on the log scale. df is the number of degrees of
# freedom that the models above use as well.
confint(svycontrast(ends, quote(`2` - `1`)), df = degf(design) - 1)
exp(confint(svycontrast(ends, quote(log(`2` / `1`))), df = degf(design) - 1))

## ---- group-sizes ----
# merge() joins two tables: here, every row with the smoking of an age group meets both possible
# sizes of the same education group. This makes more rows than before, and allow.cartesian = TRUE
# permits it.
exchange <- merge(
  by_age[, .(smoking_of = age_group, education, smoking)],
  by_age[, .(sizes_of = age_group, education, share)],
  by = "education", allow.cartesian = TRUE
)

# Sort: smoking of one age group, sizes of one age group, education from the top to the bottom
setkey(exchange, smoking_of, sizes_of, education)

# Rank within each of the four combinations of smoking and sizes
exchange[, rank := cumsum(share) - share / 2, by = .(smoking_of, sizes_of)]

# Mean, slope index and ratio of both ends of the line, one row per combination
result <- exchange[, .(
  mean = sum(share * smoking),
  SII = sum(share * (rank - 0.5) * smoking) / sum(share * (rank - 0.5)^2)
), by = .(smoking_of, sizes_of)]
result[, RII := (mean + SII / 2) / (mean - SII / 2)]
result

## ---- relative-difference ----
# The same model on a log scale
curve_ages <- svyglm(smoker ~ age_group * age_rank, design = both, family = quasipoisson())

# Relative index of the older divided by the relative index of the younger adults, and its interval.
# The product is the last of the four coefficients.
ratio <- exp(coef(curve_ages)[[4]])
ratio_interval <- exp(confint(curve_ages)[4, ])
c(ratio = ratio, ratio_interval)

## ---- two-countries ----
# One row per country, year and level of education in both files
health <- fread("data/eurostat_health.csv")
sizes <- fread("data/eurostat_education.csv")

# Join both files: look the size of each group up, and copy it from the table inside the brackets
groups_eu <- copy(health)
groups_eu[sizes, on = c("country", "year", "education"), share := i.share]

# The order runs from the highest to the lowest education, so rank 0 is the top
groups_eu[, education := factor(education, levels = c("high", "medium", "low"))]
setkey(groups_eu, country, year, education)

# Sizes that add up to 1 in each country and year, and the rank: everyone in front plus half of the
# group
groups_eu[, share := share / sum(share), by = .(country, year)]
groups_eu[, rank := cumsum(share) - share / 2, by = .(country, year)]

# Weighted mean and both indices, one country and year after the other. The slope of the line is the
# slope index. exp() turns the coefficient on the log scale into a ratio.
countries <- groups_eu[, .(
  mean = sum(share * bad_health),
  total = total[1],
  SII = coef(lm(bad_health ~ rank, weights = share))[["rank"]],
  RII = exp(coef(glm(bad_health ~ rank, weights = share, family = quasipoisson()))[["rank"]])
), by = .(country, year)]

countries[country %in% c("Germany", "Italy")]
