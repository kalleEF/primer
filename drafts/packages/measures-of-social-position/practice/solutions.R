## ---- smoking ----
# Each measure alone, at the same age and sex
smoking_alone <- sapply(ranks, gap_by, outcome = "smokes", others = c("age", "sex"))

# All three in one model
smoking_model <- lm(reformulate(c(ranks, "age", "sex"), "smokes"), main, weights = weight)
smoking_together <- -100 * coef(smoking_model)[ranks]
rbind(alone = smoking_alone, together = smoking_together)

## ---- left-out ----
# People aged 30 to 64, and a column that is TRUE without a job now or earlier
adults <- people[ages == "30-64"]
adults[, none := is.na(occupation)]

# Two shares for people with and without an occupation, in per cent
left_out <- adults[, .(people = .N,
  primary = 100 * weighted.mean(education == "primary", weight, na.rm = TRUE),
  dissatisfied = 100 * weighted.mean(dissatisfied, weight, na.rm = TRUE)), keyby = none]
left_out

## ---- obesity ----
# Both gaps at the same age and sex
same <- c("age", "sex")
obesity_education <- gap_by("obese", "rank_education", same)
obesity_income <- gap_by("obese", "rank_income", same)

# Difference in one new sample, with new ranks
one_difference <- function() {
  again <- add_ranks(main[sample(.N, replace = TRUE)])
  gap_by("obese", "rank_income", same, again) - gap_by("obese", "rank_education", same, again)
}

# Interval from 100 new samples
set.seed(2)
obesity_limits <- quantile(replicate(100, one_difference()), c(0.025, 0.975))
c(obesity_education, obesity_income, obesity_limits)
