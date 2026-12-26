# Runs the lines of the cheat sheet with the data of the practice

## ---- before ----
# States and years with the names of the cheat sheet. The confounder is unemployment.
library(data.table)
roads <- fread("data/roads.csv")
dt <- roads[, .(unit = state, year, outcome = deaths / population * 10000, exposure = beer_tax,
  confounder = unemployment)]

## ---- after ----
# The same slope with an indicator variable for each state and each year
dummies <- lm(outcome ~ exposure + confounder + factor(unit) + factor(year), data = dt)

# What is left of the exposure: subtract the means of states and years, add the overall mean. This
# works because every state has all years.
dt[, rest := exposure - mean(exposure), by = unit]
dt[, rest := rest - mean(rest), by = year]

results <- data.table(
  quantity = c("slope", "typical change"),
  value = c(coef(model)[["exposure"]], typical),
  expected = c(coef(dummies)[["exposure"]], coef(dummies)[["exposure"]] * sd(dt$rest))
)
