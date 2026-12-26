# Runs the lines of the cheat sheet with the data of the practice

## ---- before ----
# Adults with a known income and a known answer, with the names of the cheat sheet
library(data.table)
people <- fread("data/nhanes.csv")
dt <- people[!is.na(income_ratio) & !is.na(smoker),
  .(outcome = smoker, income = income_ratio, weight = sample_weight)]

## ---- after ----
# The same four indices from the package rineq, which works with single persons
library(rineq)
index <- function(outcome, type) {
  ci(dt$income, outcome, weights = dt$weight, type = type, method = "direct",
    rank_function = rank_gwt)$concentration_index
}

# "CI" is the standard index, "CIc" the Erreygers and "CIw" the Wagstaff version
results <- data.table(
  quantity = c("C", "C of the others", "E", "W"),
  value = versions,
  expected = c(index(dt$outcome, "CI"), index(1 - dt$outcome, "CI"), index(dt$outcome, "CIc"),
    index(dt$outcome, "CIw"))
)
