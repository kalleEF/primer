# Expected values of the tasks, calculated in another way: with regressions on the rows of the
# people in base R. Dummy variables for the groups turn the coefficients into differences between
# rates, and the means of the dummies are the shares.
library(data.table)
poland <- as.data.frame(fread("data/poland.csv"))
poland$education <- factor(poland$education,
  levels = c("primary", "vocational", "secondary", "tertiary"))

# Coefficients of a linear model, and the weighted means of its columns
one_side <- function(people) {
  model <- lm(smokes ~ education, data = people, weights = weight)
  columns <- model.matrix(model)
  list(b = coef(model), x = colSums(columns * people$weight) / sum(people$weight))
}

# First minus second population. The parts are products of differences and averages.
split_two <- function(first, second) {
  a <- one_side(first)
  b <- one_side(second)

  # Averages as weights, then the composition with the coefficients of either side
  100 * c(composition = sum((a$x - b$x) * (a$b + b$b) / 2),
    rates = sum((a$b - b$b) * (a$x + b$x) / 2),
    with_first = sum((a$x - b$x) * a$b), with_second = sum((a$x - b$x) * b$b))
}

# The guided part, women, and the two kinds of places
everybody <- split_two(poland[poland$year == 2015, ], poland[poland$year == 2000, ])
everybody
women <- poland[poland$sex == "female", ]
women_parts <- split_two(women[women$year == 2015, ], women[women$year == 2000, ])
last <- poland[poland$year == 2015, ]
village <- split_two(last[last$place == "village", ], last[last$place == "large city", ])

# Limits of the whole gap: variance of two weighted shares from the influence of each person
variance <- function(d) {
  p <- sum(d$weight * d$smokes) / sum(d$weight)
  influence <- d$weight * (d$smokes - p) / sum(d$weight)
  nrow(d) / (nrow(d) - 1) * sum(influence^2)
}
error <- 100 * sqrt(variance(last[last$place == "village", ]) +
  variance(last[last$place == "large city", ]))
limits <- village[["composition"]] + village[["rates"]] + c(-1.96, 1.96) * error

# All values in the order of the tasks
results <- data.table(
  task = c("women", "women", "women-weights", "women-weights", "village", "village",
    "village", "village"),

  # Names of the checks, as in tasks.json
  check = c("Composition part of women", "Rate part of women", "With the rates of 2000",
    "With the rates of 2015", "Composition part, village minus large city",
    "Rate part, village minus large city", "Lower limit of the whole gap",
    "Upper limit of the whole gap"),
  value = c(women_parts[["composition"]], women_parts[["rates"]], women_parts[["with_second"]],
    women_parts[["with_first"]], village[["composition"]], village[["rates"]], limits)
)
results
