# Runs the lines of the cheat sheet with the data of the practice

## ---- before ----
# Adults with all five biomarkers and a known income, with the names of the cheat sheet. HDL is
# turned round, and the groups have low (below 1.3), middle and high incomes (from 3.5).
library(data.table)
people <- fread("data/adults.csv")
dt <- na.omit(people[, .(
  group = cut(income_ratio, c(0, 1.3, 3.5, Inf), right = FALSE,
    labels = c("low", "middle", "high")),
  weight = sample_weight, crp, pulse = heart_rate, hdl = -hdl, waist = waist_height, hba1c
)])

## ---- after ----
# The same points from the share of people with a lower risk: a value counts if less than a quarter
# of the population has a higher one
points <- sapply(markers, function(marker) {
  x <- dt[[marker]]
  above <- sapply(x, function(value) sum(dt$weight[x > value]))
  above <= 0.25 * sum(dt$weight)
})
by_hand <- rowSums(points)

# Weighted mean of a score in one of the groups
mean_of <- function(score, name) {
  weighted.mean(score[dt$group == name], dt$weight[dt$group == name])
}

# Mean score of the people with low and with high incomes
results <- data.table(
  quantity = c("low incomes", "high incomes"),
  value = c(means[group == "low", score], means[group == "high", score]),
  expected = c(mean_of(by_hand, "low"), mean_of(by_hand, "high"))
)
