# Test of the R lines on the cheat sheet: men and women in Sweden, 2019

## ---- before ----
library(data.table)

# The deaths of the practice under the names that the lines expect, with the world standard
dt <- merge(fread("data/sweden.csv")[year == 2019], fread("data/standards.csv"), by = "age")
setnames(dt, c("sex", "deaths", "population", "world_2026"),
  c("group", "events", "people", "standard"))

## ---- after ----
# Second calculation with matrices in base R
events <- xtabs(events ~ age + group, data = dt)
people <- xtabs(people ~ age + group, data = dt)
weight <- unique(dt[, .(age, standard)])[order(age), standard / sum(standard)]
second <- 100000 * colSums(weight * events / people)
second_se <- 100000 * sqrt(colSums(weight^2 * events / people^2))

# The lines of the sheet compare all groups with the first one, here the men
results <- data.table(
  quantity = c("standardised rate of men", "standardised rate of women", "standard error, women",
    "ratio of women to men", "SMR of the last group with the rates of the first"),
  # From the lines of the cheat sheet
  value = c(rates$rate, rates$se[2], rates$ratio[2], smr),
  # From the second calculation
  expected = c(second[["men"]], second[["women"]], second_se[["women"]],
    second[["women"]] / second[["men"]],
    sum(events[, "women"]) / sum(people[, "women"] * events[, "men"] / people[, "men"]))
)
results
