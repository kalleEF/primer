# The alcohol harm paradox: the toy example in R
# Run it from top to bottom. Two groups of ten people, their drinking, and the harm that follows.
library(data.table)

# ---- 1. The cases -------------------------------------------------------------------------------
# The higher group always has 2 people of 10 who do not drink, and 14 units on average.
# For the lower group, sober counts people who do not drink, average is in units a week per person,
# told is the share of the real amount that a survey hears (per cent), and factor says how many
# times as much harm the same amount does.
cases <- data.table(
  case = c("default", "same average, other people", "double harm", "half told", "less and more harm",
    "makes up for the factor", "survey finds less", "nobody drinks", "all together"),
  sober = c(2, 7, 2, 2, 7, 2, 2, 2, 5),
  average = c(14, 14, 14, 28, 12, 3, 20, 0, 21),
  told = c(100, 100, 100, 50, 100, 100, 60, 100, 75),
  factor = c(1, 1, 2, 1, 1, 1.5, 1, 3, 2.4)
)

# ---- 2. Harm for an amount ------------------------------------------------------------------------
# 2 cases per 1,000 without alcohol, and twice as many with every 20 units a week
risk <- function(units) 2 * 2^(units / 20)

# ---- 3. The two groups ----------------------------------------------------------------------------
# The higher group: 8 of 10 people share 140 units
higher <- (2 * risk(0) + 8 * risk(140 / 8)) / 10

# The lower group: the drinkers share the whole amount of the group
cases[, amount := 10 * average / (10 - sober)]
cases[, lower := factor * (sober * risk(0) + (10 - sober) * risk(amount)) / 10]

# ---- 4. What a survey sees ------------------------------------------------------------------------
# The average by the answers, and the harm of the drinkers compared with the curve at their answer
cases[, survey := average * told / 100]
cases[, same := factor * risk(amount) / risk(amount * told / 100)]

# ---- 5. All values in one table -------------------------------------------------------------------
# melt() turns the columns into rows
results <- melt(
  cases[, .(case, higher = higher, lower, ratio = lower / higher, survey, amount, same)],
  id.vars = "case", variable.name = "quantity", value.name = "value"
)
results
