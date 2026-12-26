# Runs the lines of the cheat sheet with the data of the practice

## ---- before ----
# People with a known weight at the second visit. The outcome is a gain of 10 kg or more.
library(data.table)
people <- fread("data/smokers.csv")
dt <- people[!is.na(gain), .(outcome = as.numeric(gain >= 10), exposure = stopped, age, sex)]

## ---- after ----
# The same risks without predict(): one column per term of the model, times the coefficients
risk <- function(a) {
  male <- as.numeric(dt$sex == "male")
  terms <- cbind(1, a, dt$age, dt$age^2, male, a * dt$age)
  names_of_terms <- c("(Intercept)", "exposure", "age", "I(age^2)", "sexmale", "exposure:age")
  1 / (1 + exp(-(terms %*% coef(model)[names_of_terms])[, 1]))
}

# Everyone in both worlds, and the risk of the exposed without the exposure
results <- data.table(
  quantity = c("everyone with", "everyone without", "exposed without"),
  value = c(everyone$risk_1, everyone$risk_0, groups[exposure == 1, risk_0]),
  expected = c(mean(risk(1)), mean(risk(0)), mean(risk(0)[dt$exposure == 1]))
)
