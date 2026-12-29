## ---- smoking ----
# Each measure alone, at the same age and sex
smoking_alone <- sapply(ranks, gap_by, outcome = "smokes", others = c("age", "sex"))

# All three in one model
smoking_model <- lm(reformulate(c(ranks, "age", "sex"), "smokes"), main, weights = weight)
smoking_together <- -100 * coef(smoking_model)[ranks]
rbind(alone = smoking_alone, together = smoking_together)

## ---- generations ----
# Share of people with primary education in each age group
primary <- people[!is.na(education),
  .(share = weighted.mean(education == "primary", weight)), keyby = ages]
primary

## ---- obesity ----
# Gap by income among women, and among men
gap_in <- function(who) {
  model <- lm(obese ~ rank_income + age, main[sex == who], weights = weight)
  -100 * coef(model)[["rank_income"]]
}
obesity_women <- gap_in("female")
obesity_men <- gap_in("male")
c(women = obesity_women, men = obesity_men)
