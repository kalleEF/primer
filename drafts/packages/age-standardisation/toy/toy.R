# Age standardisation: the toy example in R
# Run it from top to bottom. Two towns, two age groups, and one standard population.
library(data.table)

# ---- 1. The cases -------------------------------------------------------------------------------
# a, b, s: per cent of people aged 65 or older in town A, in town B and in the standard.
# The other columns are deaths per 1,000 residents under 65 (young) and from 65 on (old).
cases <- data.table(
  case = c("default", "two towns", "two towns, same ages", "young standard", "older standard", "twice as high",
    "twice as high, same ages", "equal crude rates", "own ages as standard",
    "crossing rates, equal result"),
  a = c(10, 15, 15, 20, 20, 10, 10, 10, 10, 20),
  b = c(30, 35, 35, 20, 20, 30, 30, 13, 30, 20),
  s = c(20, 30, 30, 10, 30, 20, 20, 20, 10, 13),
  youngA = c(2, 3, 3, 1, 1, 4, 4, 2, 2, 1),
  oldA = c(50, 40, 40, 60, 60, 80, 80, 50, 50, 60),
  youngB = c(1, 2, 2, 4, 4, 2, 2, 1, 1, 4),
  oldB = c(45, 36, 36, 40, 40, 40, 40, 45, 45, 40)
)

# ---- 2. A crude rate is an average --------------------------------------------------------------
# Each rate counts as much as its age group has residents
average <- function(young, old, older) ((100 - older) * young + older * old) / 100
cases[, crudeA := average(youngA, oldA, a)]
cases[, crudeB := average(youngB, oldB, b)]
cases[, crudeRatio := crudeA / crudeB]

# ---- 3. The same ages for both ------------------------------------------------------------------
# The rates stay, and the shares now come from the standard
cases[, standardA := average(youngA, oldA, s)]
cases[, standardB := average(youngB, oldB, s)]
cases[, standardRatio := standardA / standardB]
cases[, .(case, crudeA, crudeB, crudeRatio, standardA, standardB, standardRatio)]

# ---- 4. From deaths and residents ---------------------------------------------------------------
# Real data hold numbers of deaths and people. Each town has 100,000 residents.
towns <- data.table(
  town = rep(c("A", "B"), each = 2),
  age = rep(c("young", "old"), times = 2),
  people = c(90000, 10000, 70000, 30000),
  deaths = c(180, 500, 70, 1350),
  share = rep(c(0.8, 0.2), times = 2)
)

# Crude and standardised rate per 1,000 residents
towns[, .(
  crude = 1000 * sum(deaths) / sum(people),
  standardised = 1000 * sum(share * deaths / people)
), by = town]

# ---- 5. All values in one table -----------------------------------------------------------------
# melt() turns the six columns of results into rows
results <- melt(cases, id.vars = "case", variable.name = "quantity", value.name = "value",
  measure.vars = c("crudeA", "crudeB", "crudeRatio", "standardA", "standardB", "standardRatio"))
results
