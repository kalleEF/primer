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
  stratum, area = cluster, crp, pulse = heart_rate, low_hdl = -hdl, waist_height, hba1c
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

# The three systems with equal weight: the mean of the three metabolic points, plus the other two
systems_by_hand <- points[, "crp"] + points[, "pulse"] + rowMeans(points[, 3:5])

# Weights that give every group the ages of all people, from the full weights w
same_ages <- function(w) {
  w / ave(w, dt$group, dt$age_group, FUN = sum) * ave(w, dt$age_group, FUN = sum)
}
gap_by_hand <- function(w) {
  s <- same_ages(w)
  weighted.mean(by_hand[dt$group == "low"], s[dt$group == "low"]) -
    weighted.mean(by_hand[dt$group == "high"], s[dt$group == "high"])
}

# The jackknife by hand: leave out one area at a time, and let the rest of its stratum take over
areas <- unique(dt[, .(stratum, area)])
areas[, number := .N, by = stratum]
rounds <- sapply(seq_len(nrow(areas)), function(i) {
  same_stratum <- dt$stratum == areas$stratum[i]
  w <- dt$weight * ifelse(same_stratum, areas$number[i] / (areas$number[i] - 1), 1)
  w[same_stratum & dt$area == areas$area[i]] <- 0
  gap_by_hand(w)
})

# The spread of the rounds around their mean gives the standard error, as in the package survey
variance <- sum((areas$number - 1) / areas$number * (rounds - mean(rounds))^2)
upper <- gap_by_hand(dt$weight) +
  qt(0.975, nrow(areas) - uniqueN(areas$stratum)) * sqrt(variance)

# The second score, as the comment of the sheet says: each system has the same weight
dt[, score := 0]
for (m in names(systems)) {
  from <- dt[order(dt[[m]])][cumsum(weight) > 0.75 * sum(weight)][[m]][1]
  dt[dt[[m]] >= from, score := score + 1 / sum(systems == systems[[m]])]
}
systems_result <- equal_ages(dt$weight, dt)

# People with complete values, two means at equal ages, their difference with its upper limit, and
# the mean of the second score
mean_of <- function(score, name) {
  chosen <- dt$group == name
  weighted.mean(score[chosen], same_ages(dt$weight)[chosen])
}
# What the lines of the sheet give, and the same by hand
results <- data.table(
  quantity = c("people", "low incomes, equal ages", "high incomes, equal ages", "difference",
    "upper limit of the difference", "low incomes, equal systems"),
  # From the sheet
  value = c(nrow(dt), coef(result)[["low"]], coef(result)[["high"]],
    coef(result)[["first_minus_last"]],
    confint(result, df = degf(sets))["first_minus_last", 2], systems_result[["low"]]),
  # By hand
  expected = c(sum(complete.cases(people)), mean_of(by_hand, "low"), mean_of(by_hand, "high"),
    gap_by_hand(dt$weight), upper, mean_of(systems_by_hand, "low"))
)
