# Test of the R lines on the cheat sheet: smoking in Poland by education, 2015 minus 2000

## ---- before ----
library(data.table)

# The people of the practice under the names that the lines expect
dt <- fread("data/poland.csv")[, .(population = fifelse(year == 2015, "A", "B"),
  group = education, outcome = smokes, weight)]

## ---- after ----
# Second calculation: standardised rates. The rate part is the difference between both populations
# with the average composition, and the composition part is the difference with the average rates.
share <- prop.table(xtabs(weight ~ group + population, data = dt), 2)
rate <- xtabs(weight * outcome ~ group + population, data = dt) /
  xtabs(weight ~ group + population, data = dt)
same_mix <- colSums(rate * rowMeans(share))
same_rates <- colSums(share * rowMeans(rate))

# The lines of the sheet against the second calculation
results <- data.table(
  quantity = c("composition", "rates", "total"),
  # From the lines of the cheat sheet
  value = c(parts[["composition"]], parts[["rates"]], parts[["total"]]),
  # From the second calculation
  expected = c(same_rates[["A"]] - same_rates[["B"]], same_mix[["A"]] - same_mix[["B"]],
    sum(share[, "A"] * rate[, "A"]) - sum(share[, "B"] * rate[, "B"]))
)
results
