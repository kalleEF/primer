# Expected values of the tasks, calculated in another way. The index comes from the area under the
# concentration curve, and each contribution from a thought experiment: how much does the index
# change if a characteristic is spread evenly over all incomes?
library(data.table)
people <- as.data.frame(fread("data/inactivity.csv"))
people$education <- relevel(factor(people$education), ref = "high")

# Concentration index from the curve: 1 minus twice the area under it
curve_index <- function(y) {
  # Sums of people and of the outcome for each income, from poor to rich
  by_income <- aggregate(cbind(w = people$weight, wy = people$weight * y),
    list(income = people$income), sum)
  p <- c(0, cumsum(by_income$w) / sum(by_income$w))
  l <- c(0, cumsum(by_income$wy) / sum(by_income$wy))

  # Trapezoids between neighbouring points of the curve
  1 - sum(diff(p) * (l[-1] + l[-length(l)]))
}

# Change of the index if the points of one variable were the same for everybody
contribution <- function(outcome, variable) {
  formula <- reformulate(c("education", "abroad", "ill", "alone", "sex", "age"), outcome)
  model <- lm(formula, people, weights = weight)
  points <- predict(model, type = "terms")[, variable]
  even <- people[[outcome]] - points + weighted.mean(points, people$weight)
  curve_index(people[[outcome]]) - curve_index(even)
}

# Inactivity: all contributions one by one, then education and the rest
variables <- c("education", "abroad", "ill", "alone", "sex", "age")
inactive <- sapply(variables, function(v) contribution("inactive", v))
index <- curve_index(people$inactive)
index
inactive

# All values in the order of the tasks
results <- data.table(
  task = c("whole-variable", "whole-variable", "even-spread", "smoking", "smoking", "smoking"),

  # Names of the checks, as in tasks.json
  check = c("Education, per cent of the index", "Rest, per cent of the index",
    "Index with education spread evenly", "Concentration index of smoking",
    "Contribution of education to smoking", "Contribution of being born abroad to smoking"),
  value = c(100 * inactive[["education"]] / index, 100 * (index - sum(inactive)) / index,
    index - inactive[["education"]], curve_index(people$smokes),
    contribution("smokes", "education"), contribution("smokes", "abroad"))
)
results
