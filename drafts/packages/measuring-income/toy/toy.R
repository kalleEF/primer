# Measuring income: the toy example in R
# Run it from top to bottom. Five kinds of households with equally many people, one rule that turns
# the money of a household into an equivalised income, and the health of the five fifths.
library(data.table)

# ---- 1. The cases -------------------------------------------------------------------------------
# adult, child: what each further adult and each child counts for. pension: income of an older
# person alone. family: income of the family. rise: per cent by which all incomes rise.
# stated: per cent of the older people living alone who state their income.
# outcome: 0 for poor health, 1 for exhaustion.
cases <- data.table(
  case = c("default", "exhaustion, child 0.3", "exhaustion, child 0.5", "poor health, child 0.5",
    "all incomes rise", "half do not answer", "higher pension", "rich family",
    "worker at the top", "per head", "total"),
  adult = c(rep(0.5, 8), 1, 1, 0),
  child = c(0.3, 0.3, 0.5, 0.5, 0.3, 0.3, 0.3, 0.3, 0.3, 1, 0),
  pension = c(rep(1000, 6), 1080, rep(1000, 4)),
  family = c(rep(2400, 7), 3990, rep(2400, 3)),
  rise = c(0, 0, 0, 0, 20, 0, 0, 0, 0, 0, 0),
  stated = c(100, 100, 100, 100, 100, 50, 100, 100, 100, 100, 100),
  outcome = c(0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0)
)

# ---- 2. One row for each kind of household --------------------------------------------------------
homes <- cases[, .(
  home = c("older alone", "older couple", "worker alone", "family", "couple in work"),
  adults = c(1, 2, 1, 2, 2),
  children = c(0, 0, 0, 2, 0),
  income = c(pension, 2700, 1900, family, 3600) * (1 + rise / 100),
  weight = c(20 * stated / 100, 20, 20, 20, 20),
  poor = c(36, 28, 14, 8, 10),
  tired = c(10, 8, 20, 30, 24)
), by = .(case, adult, child, outcome)]
homes[, rate := fifelse(outcome == 1, tired, poor)]

# Equivalised income of each member: the money divided by the needs of the household
homes[, needs := 1 + adult * (adults - 1) + child * children]
homes[, each := income / needs]

# ---- 3. The row of all people -------------------------------------------------------------------
# Sort by equivalised income. Every kind of household covers a range of places.
setorder(homes, case, each)
homes[, to := cumsum(weight), by = case]
homes[, from := to - weight]

# ---- 4. Line and fifths ---------------------------------------------------------------------------
# Average rate of the people between two places of the row
between <- function(rate, from, to, start, end) {
  sum(rate * pmax(0, pmin(end, to) - pmax(start, from))) / (end - start)
}
results <- homes[, {
  # Income of the person in the middle, and the line at 60 per cent of it
  total <- sum(weight)
  line <- 0.6 * each[to >= total / 2][1]

  # Rate in each of the five fifths
  fifths <- sapply(1:5, function(k) between(rate, from, to, (k - 1) * total / 5, k * total / 5))
  .(counts = needs[home == "family"], eachOlder = each[home == "older alone"],
    eachFamily = each[home == "family"], line = line,
    risk = 100 * sum(weight[each < line - 1e-6]) / total,
    lowest = fifths[1], second = fifths[2], third = fifths[3], fourth = fifths[4],
    highest = fifths[5], gap = fifths[1] - fifths[5])
}, by = case]
results

# ---- 5. All values in one table -----------------------------------------------------------------
# melt() turns the columns of results into rows
results <- melt(results, id.vars = "case", variable.name = "quantity", value.name = "value")
results
