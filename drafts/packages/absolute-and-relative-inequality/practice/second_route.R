# Expected values of the tasks, calculated in another way: shares and their influences in base R,
# without the package survey and without a regression.
library(data.table)
people <- as.data.frame(fread("data/spain.csv", na.strings = ""))

# Share of a group with weights, and the influence of every person on this share. The influence says
# how far one person moves the estimate. The sum of the squared influences gives the variance.
share <- function(outcome, weight, member) {
  total <- sum(weight[member])
  value <- sum(weight[member] * outcome[member]) / total
  list(value = value, influence = ifelse(member, weight * (outcome - value) / total, 0))
}

# Difference and ratio of low against high education in both years, and the change of both
gap <- function(data, column) {
  data <- data[data$education %in% c("low", "high") & !is.na(data[[column]]), ]
  y <- data[[column]]

  # Results per year, and the influences of all people: two columns for each year
  result <- list()
  moves <- NULL
  for (one_year in c(2012, 2023)) {
    # Shares of both groups in this year
    here <- data$year == one_year
    low <- share(y, data$weight, here & data$education == "low")
    high <- share(y, data$weight, here & data$education == "high")

    # On the log scale, the influence of a share is divided by the share
    result[[as.character(one_year)]] <- c(low = low$value, high = high$value,
      difference = low$value - high$value, ratio = low$value / high$value)
    moves <- cbind(moves, low$influence - high$influence,
      low$influence / low$value - high$influence / high$value)
  }

  # Variance of a change: the years are two independent samples
  variance <- function(columns) {
    sum(sapply(columns, function(k) {
      here <- data$year == c(2012, 2012, 2023, 2023)[k]
      sum(here) / (sum(here) - 1) * sum(moves[here, k]^2)
    }))
  }

  # Limits with the t distribution: people minus two years minus three coefficients
  reach <- qt(0.975, df = nrow(data) - 2 - 3)
  points <- result[["2023"]][["difference"]] - result[["2012"]][["difference"]]
  factor <- log(result[["2023"]][["ratio"]] / result[["2012"]][["ratio"]])
  c(result, list(
    change = points + c(0, -1, 1) * reach * sqrt(variance(c(1, 3))),
    ratio_of_ratios = exp(factor + c(0, -1, 1) * reach * sqrt(variance(c(2, 4))))
  ))
}

# The three tasks, and the men of the guided part
women <- gap(people[people$sex == "female", ], "smokes_daily")
men <- gap(people[people$sex == "male", ], "smokes_daily")
exercise_men <- gap(people[people$sex == "male", ], "no_exercise")
exercise_women <- gap(people[people$sex == "female", ], "no_exercise")
men$change
men$ratio_of_ratios
exercise_men$change

# The men who do not smoke daily, counted directly
people$no_daily <- 1 - people$smokes_daily
others <- gap(people[people$sex == "male", ], "no_daily")

# The difference with the same ages: share of smokers in each cell of year, education and age group
d <- people[people$sex == "female" & people$education %in% c("low", "high") &
  !is.na(people$smokes_daily), ]
group <- findInterval(d$age, c(25, 35, 45, 55))
cells <- list(d$year, d$education, group)
cell_shares <- tapply(d$weight * d$smokes_daily, cells, sum) / tapply(d$weight, cells, sum)

# Average over the age groups, with the ages of all these women as weights
ages <- tapply(d$weight, group, sum) / sum(d$weight)
even <- apply(cell_shares, c(1, 2), function(s) sum(s * ages))
same_age <- 100 * ((even["2023", "low"] - even["2023", "high"]) -
  (even["2012", "low"] - even["2012", "high"]))

# All values in the order of the tasks
results <- data.table(
  task = c(rep("women", 4), rep("other-side", 2), rep("exercise-gap", 4)),

  # Names of the checks, as in tasks.json
  check = c("Difference among women in 2023", "Ratio among women in 2023", "Change of the ratio",
    "Change of the difference with the same ages",
    "Difference in 2023", "Ratio in 2023",
    "Ratio among men in 2023", "Difference among women in 2023",
    "Change of the difference among women", "Upper limit of its interval"),

  # Values from the shares and their influences
  value = c(women[["2023"]][["difference"]], women[["2023"]][["ratio"]],
    women$ratio_of_ratios[1], same_age,
    others[["2023"]][["difference"]], others[["2023"]][["ratio"]],
    exercise_men[["2023"]][["ratio"]], exercise_women[["2023"]][["difference"]],
    exercise_women$change[1], exercise_women$change[3])
)
results
