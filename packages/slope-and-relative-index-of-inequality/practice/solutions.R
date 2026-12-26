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

## ---- young-and-old ----
# Rank among people of the same age
by_age[, rank := cumsum(share) - share / 2, by = age_group]

# Mean and slope index of each age group. The mean of smoking can be left out of the numerator,
# because the weighted distances of the ranks from 0.5 add up to 0.
ages <- by_age[, .(
  mean = sum(share * smoking),
  SII = sum(share * (rank - 0.5) * smoking) / sum(share * (rank - 0.5)^2)
), keyby = age_group]

# Relative index as the ratio of both ends of the line: half of the slope index lies on each side
# of the mean, and the bottom of the ranking is the numerator
ages[, RII := (mean + SII / 2) / (mean - SII / 2)]
ages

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
