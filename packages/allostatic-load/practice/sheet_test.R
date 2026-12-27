# Runs the lines of the cheat sheet with the data of the practice

## ---- before ----
# All adults of the file, also those with missing values, with the names of the cheat sheet. HDL
# is turned round. The groups have low (below 1.3), middle and high incomes (from 3.5).
library(data.table)
people <- fread("data/adults.csv")
dt <- people[, .(
  group = cut(income_ratio, c(0, 1.3, 3.5, Inf), right = FALSE,
    labels = c("low", "middle", "high")),
  weight = sample_weight, age_group = cut(age, c(20, 40, 60, Inf), right = FALSE),
  crp, pulse = heart_rate, low_hdl = -hdl, waist_height, hba1c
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

# Weighted mean of the score in one of the groups, as sampled and with weights that give every group
# the ages of all people
mean_of <- function(name, weight) {
  weighted.mean(by_hand[dt$group == name], weight[dt$group == name])
}
in_cell <- ave(dt$weight, dt$group, dt$age_group, FUN = sum)
same_ages <- dt$weight / in_cell * ave(dt$weight, dt$age_group, FUN = sum)

# The three systems with equal weight: the mean of the three metabolic points, plus the other two
systems_by_hand <- points[, "crp"] + points[, "pulse"] + rowMeans(points[, 3:5])

# People with complete values, the mean scores of low and of high incomes, and the second score
results <- data.table(
  quantity = c("people", "low incomes", "high incomes", "low, equal ages", "high, equal ages",
    "equal systems"),
  value = c(nrow(dt), sampled[group == "low", score], sampled[group == "high", score],
    equal[group == "low", equal], equal[group == "high", equal], mean(dt$by_system)),
  expected = c(sum(complete.cases(people)), mean_of("low", dt$weight), mean_of("high", dt$weight),
    mean_of("low", same_ages), mean_of("high", same_ages), mean(systems_by_hand))
)
