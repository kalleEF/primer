# Runs the lines of the cheat sheet with the data of the practice

## ---- before ----
# People with a known weight at the second visit. The outcome is a gain of 10 kg or more.
library(data.table)
people <- fread("data/smokers.csv")
dt <- people[!is.na(gain), .(outcome = as.numeric(gain >= 10), exposure = stopped, age, sex)]

## ---- after ----
# The same model without glm(): the coefficients at which the errors, multiplied with each term,
# add up to zero (Newton's method)
male <- as.numeric(dt$sex == "male")
terms <- function(a) cbind(1, a, dt$age, dt$age^2, male, a * dt$age)
x <- terms(dt$exposure)
size <- apply(abs(x), 2, max)
x <- sweep(x, 2, size, "/")

# Each round comes closer to the solution
beta <- rep(0, ncol(x))
for (step in 1:25) {
  p <- plogis((x %*% beta)[, 1])
  beta <- beta + solve(crossprod(x, x * p * (1 - p)), crossprod(x, dt$outcome - p))[, 1]
}

# Each person's risk in a world, and the averages for everyone and for the exposed
risk <- function(a) plogis((terms(a) %*% (beta / size))[, 1])
exposed <- dt[exposure == 1, .(risk_1 = mean(risk_1), risk_0 = mean(risk_0))]
results <- data.table(
  quantity = c("everyone with", "everyone without", "difference", "ratio", "exposed without"),
  value = c(effect$risk_1, effect$risk_0, effect$difference, effect$ratio, exposed$risk_0),
  expected = c(mean(risk(1)), mean(risk(0)), mean(risk(1)) - mean(risk(0)),
    mean(risk(1)) / mean(risk(0)), mean(risk(0)[dt$exposure == 1]))
)
