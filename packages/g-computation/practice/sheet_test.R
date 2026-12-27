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

# Each person's risk in a world, and the averages for everyone. The interval has to contain the
# estimate, and its width has to agree with the standard deviation of the 1,000 results.
risk <- function(a) plogis((terms(a) %*% (beta / size))[, 1])
width <- diff(quantile(draws["difference", ], c(0.025, 0.975), names = FALSE))
results <- data.table(
  quantity = c("everyone with", "everyone without", "difference", "ratio", "odds ratio",
    "width of the interval"),
  value = c(worlds(dt), round(width / (2 * 1.96 * sd(draws["difference", ])))),
  expected = c(mean(risk(1)), mean(risk(0)), mean(risk(1)) - mean(risk(0)),
    mean(risk(1)) / mean(risk(0)),
    # The odds of both averages, divided by each other. The last value is 1 if the interval is as
    # wide as the standard deviation says.
    mean(risk(1)) / (1 - mean(risk(1))) / (mean(risk(0)) / (1 - mean(risk(0)))), 1)
)
