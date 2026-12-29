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

# Interval of one contribution in another way: a jackknife, in which each of 100 random blocks of
# people is left out once, and a normal approximation
set.seed(3)
everybody <- people
block <- sample(rep(1:100, length.out = nrow(everybody)))
without <- sapply(1:100, function(k) {
  people <<- everybody[block != k, ]
  contribution("smokes", "education")
})
people <- everybody

# Standard error, and 1.96 of them to each side
smoking <- contribution("smokes", "education")
se <- sqrt(99 / 100 * sum((without - mean(without))^2))
limits <- smoking + c(-1.96, 1.96) * se

# All values in the order of the tasks
education <- 100 * inactive[["education"]] / index
results <- data.table(
  task = c("whole-variable", "whole-variable", "even-spread", rep("smoking", 4)),

  # Names of the checks, as in tasks.json
  check = c("Education, high left out", "Education, low left out",
    "Index with education spread evenly", "Contribution of education to smoking",
    "Contribution of being born abroad to smoking", "Lower limit for education",
    "Upper limit for education"),
  value = c(education, education, index - inactive[["education"]], smoking,
    contribution("smokes", "abroad"), limits)
)
results
