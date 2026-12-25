## ---- order-new ----
# C statistic of the model in the later period
c_model <- concordance(died ~ risk, data = new)$concordance

# C uses ranks only, so a single variable can be judged like a model: how well does age sort alone?
c_age <- concordance(died ~ age, data = new)$concordance
c(model = c_model, age = c_age)

## ---- age-groups ----
# Four age groups. cut() divides the ages after 49, 59 and 69 years.
new[, age_group := cut(age, breaks = c(39, 49, 59, 69, 79),
  labels = c("40-49", "50-59", "60-69", "70-79"))]

# Observed deaths, and expected ones as the sum of the corrected risks, in each group, and O/E
by_age <- new[, .(observed = sum(died), expected = sum(corrected)), keyby = age_group]
by_age[, ratio := observed / expected]
by_age

## ---- use-corrected ----
# Per 1,000 people: visits, and visits to people who died
visits_corrected <- 1000 * new[, mean(corrected >= threshold)]
needed_corrected <- 1000 * new[, mean(corrected >= threshold & died == 1)]

# Net benefit: unneeded visits are all visits minus the needed ones, and each counts with the odds
net_corrected <- needed_corrected - (visits_corrected - needed_corrected) * weight
net_corrected

## ---- small-new ----
# People of the later period without any missing value
everything <- na.omit(new)

# 1. Risks from small_model, as a new column. The model is not fitted again.
everything[, small_risk := predict(small_model, newdata = everything, type = "response")]

# 2. The C statistic of these risks
c_small <- concordance(died ~ small_risk, data = everything)$concordance

# 3. The calibration slope: logistic regression of the outcome on the log odds of the risks
small_spread <- glm(died ~ qlogis(small_risk), family = binomial, data = everything)
slope_small <- coef(small_spread)[[2]]

c(C = c_small, slope = slope_small)
