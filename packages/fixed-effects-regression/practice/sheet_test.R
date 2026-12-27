# Runs the lines of the cheat sheet with the data of the practice

## ---- before ----
# States and years with the names of the cheat sheet. The confounder is unemployment.
library(data.table)
roads <- fread("data/roads.csv")
dt <- roads[, .(unit = state, year, outcome = deaths / population * 10000, exposure = beer_tax,
  confounder = unemployment)]

## ---- after ----
# The same slope with an indicator variable for each state and each year
slope_of <- function(data) {
  coef(lm(outcome ~ exposure + confounder + factor(unit) + factor(year), data = data))[["exposure"]]
}
all_states <- slope_of(dt)

# What is left of the exposure: subtract the means of states and years, add the overall mean. This
# works because every state has all years.
dt[, rest := exposure - mean(exposure), by = unit]
dt[, rest := rest - mean(rest), by = year]

# The jackknife with these models
without_one <- sapply(unique(dt$unit), function(name) slope_of(dt[unit != name]))
number <- uniqueN(dt$unit)
error <- sqrt((number - 1) / number * sum((without_one - all_states)^2))

results <- data.table(
  quantity = c("slope", "typical change", "standard error of the jackknife"),
  value = c(slope, typical, jackknife),
  expected = c(all_states, sd(dt$rest), error)
)
