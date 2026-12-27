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

## ---- munich ----
# One row per employee
workers <- fread("data/munich.csv")

# Step 0: smokers (1) and others (0) by dust. Above 10 mg, only one person does not smoke.
workers[, .(others = sum(smoker == 0), smokers = sum(smoker == 1)),
  keyby = cut(dust, c(0, 1, 5, 10, 25))]

# Step 1: the model
model_munich <- glm(bronchitis ~ smoker + dust + I(dust^2) + years + I(years^2),
  family = binomial, data = workers)

# Step 2: two copies, one per world
all_smoke <- copy(workers)[, smoker := 1]
none_smokes <- copy(workers)[, smoker := 0]

# Steps 3 and 4: a risk for each person in both worlds, and the averages
risk_everybody <- mean(predict(model_munich, newdata = all_smoke, type = "response"))
risk_nobody <- mean(predict(model_munich, newdata = none_smokes, type = "response"))

# What the factory could avoid, compared with today
avoided <- workers[, mean(bronchitis)] - risk_nobody
c(nobody = risk_nobody, everybody = risk_everybody, observed = workers[, mean(bronchitis)],
  avoided = avoided)

# Step 5: all steps in 500 samples drawn with replacement
set.seed(2026)
avoided_draws <- numeric(500)
for (r in 1:500) {
  drawn <- workers[sample(.N, replace = TRUE)]
  model_drawn <- glm(formula(model_munich), family = binomial, data = drawn)

  # The world without smoking for these people, and the difference from what was observed
  risk_drawn <- mean(predict(model_drawn, copy(drawn)[, smoker := 0], type = "response"))
  avoided_draws[r] <- drawn[, mean(bronchitis)] - risk_drawn
}
interval <- quantile(avoided_draws, c(0.025, 0.975))
interval
