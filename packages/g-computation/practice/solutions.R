# Solutions for the practice of the package "G-computation".
# Each section replaces the task with the same name in practice.Rmd.

## ---- effect-exposed ----
# The difference between the two worlds for each person
people[, difference := gain_stopped - gain_smoking]

# The clinic asks about people who had stopped, the ministry about those who still smoke
effect_clinic <- people[stopped == 1, mean(difference)]
effect_ministry <- people[stopped == 0, mean(difference)]
c(clinic = effect_clinic, ministry = effect_ministry, everyone = effect)

## ---- large-gain ----
# 1 for a gain of 10 kg or more, 0 for less. People without a second weight stay NA.
people[, large := as.numeric(gain >= 10)]

# Step 1: a logistic model with the same confounders. Without the product, it has one odds ratio,
# which you can compare below. glm() leaves out people without an outcome.
model_large <- glm(large ~ stopped + cigarettes + I(cigarettes^2) + sex + race + age + I(age^2) +
  education + years_smoked + I(years_smoked^2) + exercise + activity + weight + I(weight^2),
  family = binomial, data = people)

# Steps 2 and 3 with the copies from above. A risk is an average of probabilities.
scale_of_prediction <- "response"
predicted_stopped <- predict(model_large, newdata = everyone, type = scale_of_prediction)
predicted_smoking <- predict(model_large, newdata = nobody, type = scale_of_prediction)

# Step 4: the two risks, and three measures. The odds are the risk divided by 1 minus the risk.
risk_stopped <- mean(predicted_stopped)
risk_smoking <- mean(predicted_smoking)
risk_difference <- risk_stopped - risk_smoking
risk_ratio <- risk_stopped / risk_smoking
odds_ratio <- (risk_stopped / (1 - risk_stopped)) / (risk_smoking / (1 - risk_smoking))
c(stopped = risk_stopped, smoking = risk_smoking, difference = risk_difference,
  ratio = risk_ratio, odds_ratio = odds_ratio)

# For comparison: the odds ratio among people with the same confounders. exp() turns a log odds
# ratio into an odds ratio.
exp(coef(model_large)["stopped"])

## ---- own-steps ----
# A table with the women only, and 1 for a gain of 5 kg or more. Use this table in all steps.
women <- people[sex == "female"]
women[, five := as.numeric(gain >= 5)]

# Step 0: women with more than 40 cigarettes a day, without (0) and with (1) the exposure
women[cigarettes > 40, .N, keyby = stopped]

# Step 1: the model, without `sex`
model_women <- glm(five ~ stopped + cigarettes + I(cigarettes^2) + race + age + I(age^2) +
  education + years_smoked + I(years_smoked^2) + exercise + activity + weight + I(weight^2),
  family = binomial, data = women)

# Step 2: two copies, one per world
all_women <- copy(women)[, stopped := 1]
no_woman <- copy(women)[, stopped := 0]

# Step 3: two risks for each woman
women[, risk_stopped := predict(model_women, newdata = all_women, type = "response")]
women[, risk_smoking := predict(model_women, newdata = no_woman, type = "response")]

# Step 4: the averages
women_stopped <- women[, mean(risk_stopped)]
women_smoking <- women[, mean(risk_smoking)]
c(stopped = women_stopped, smoking = women_smoking, difference = women_stopped - women_smoking)
