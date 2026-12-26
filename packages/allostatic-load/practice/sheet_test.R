# Runs the lines of the cheat sheet with the data of the practice

## ---- before ----
# All adults of the file, also those with missing values, with the names of the cheat sheet. HDL
# is turned round. The groups have low (below 1.3), middle and high incomes (from 3.5).
library(data.table)
people <- fread("data/adults.csv")
dt <- people[, .(
  group = cut(income_ratio, c(0, 1.3, 3.5, Inf), right = FALSE,
    labels = c("low", "middle", "high")),
  weight = sample_weight, crp, pulse = heart_rate, low_hdl = -hdl, waist_height, hba1c
)]

## ---- after ----
# The same points from the share of people with a lower risk: a value counts if less than a quarter
# of the population has a higher one
complete <- dt[, .(crp, pulse, low_hdl, waist_height, hba1c)]
points <- sapply(complete, function(x) {
  above <- sapply(x, function(value) sum(dt$weight[x > value]))
  above < 0.25 * sum(dt$weight)
})
by_hand <- rowSums(points)

# Weighted mean of the score in one of the groups
mean_of <- function(name) {
  weighted.mean(by_hand[dt$group == name], dt$weight[dt$group == name])
}

# People with complete values, and the mean scores of low and of high incomes
results <- data.table(
  quantity = c("people", "low incomes", "high incomes"),
  value = c(nrow(dt), means[group == "low", score], means[group == "high", score]),
  expected = c(sum(complete.cases(people)), mean_of("low"), mean_of("high"))
)
