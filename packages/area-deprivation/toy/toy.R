# Indices of area deprivation: the toy example in R
#
# This script repeats the calculations behind the interactive figure. It runs from top to bottom.
# Change the numbers in step 1 to try an example of your own.

library(data.table)

# ---- Step 1: enter the data ----------------------------------------------------------------------

# Five invented districts. These columns stay the same in all cases: young people who leave school
# without a certificate (per cent), monthly income per head (euros), people of working age (thousands).
districts <- data.table(
  district    = c("port", "city", "rural", "town", "suburb"),
  certificate = c(    10,      6,      12,      5,        2),
  income      = c(  1700,   2200,    1600,   2100,     2600),
  people      = c(   100,    600,     150,    200,      250)
)

# Unemployment in per cent for each case of the figure. The column times says how many times
# unemployment counts, compared with each of the other two indicators.
cases <- data.table(
  case   = c("default", "unemployment four times", "new extreme", "half everywhere",
             "places and people", "other weight", "one point less", "deprived big city"),
  port   = c(12, 12, 22, 6, 20,   12, 11, 12),
  city   = c( 8,  8,  8, 4, 10,    8,  7, 24),
  rural  = c( 4,  4,  4, 2,  4,    4,  3,  4),
  town   = c( 6,  6,  6, 3,  6,    6,  5,  6),
  suburb = c( 2,  2,  2, 1,  2,    2,  1,  2),
  times  = c( 1,  4,  1, 1,  1, 0.25,  1,  4)
)

# ---- Step 2: one row per case and district -------------------------------------------------------

# melt() turns the five columns of unemployment into rows
long <- melt(
  cases,
  id.vars = c("case", "times"),
  variable.name = "district",
  value.name = "unemployment"
)

# Add the columns that stay the same. The join finds the row of each district.
long <- districts[long, on = "district"]

# ---- Step 3: align and rescale -------------------------------------------------------------------

# Every indicator has to rise with deprivation. A low income means more deprivation, so its sign
# turns round.
long[, low_income := -income]

# Rescale each indicator within its case: 0 for the least and 1 for the most deprived district
long[, unemployment01 := (unemployment - min(unemployment)) /
  (max(unemployment) - min(unemployment)), by = case]
long[, certificate01 := (certificate - min(certificate)) /
  (max(certificate) - min(certificate)), by = case]
long[, income01 := (low_income - min(low_income)) /
  (max(low_income) - min(low_income)), by = case]

# ---- Step 4: weight and add ----------------------------------------------------------------------

# Unemployment counts `times` times, the others once. Dividing by the sum of the weights keeps the
# score between 0 and 1.
long[, score := (times * unemployment01 + certificate01 + income01) / (times + 2)]

# Rank 1 is the most deprived district
long[, rank := frank(-score), by = case]

# ---- Step 5: from places to people ---------------------------------------------------------------

# Unemployed people in thousands
long[, unemployed := unemployment / 100 * people]

# Share of all unemployed people who live in the most deprived district
reach <- long[, .(reach = 100 * sum(unemployed[rank == 1]) / sum(unemployed)), by = case]

# The start in a table that is easy to read
long[case == "default", .(district, unemployment01, certificate01, income01, score, rank, unemployed)]

# ---- Step 6: three scales for the same value -----------------------------------------------------

# Experiment 2 changes unemployment in the port city only. How do the 8 per cent of the big city
# move on each scale? The z-score is the distance from the mean in standard deviations, and rank 1
# is the highest value.
long[, z := (unemployment - mean(unemployment)) / sd(unemployment), by = case]
long[, rank_unemployment := frank(-unemployment), by = case]
long[
  district == "city" & case %in% c("default", "new extreme"),
  .(case, unemployment, from_0_to_1 = unemployment01, z = round(z, 2), rank = rank_unemployment)
]

# ---- Step 7: collect the results -----------------------------------------------------------------

# One row per case and quantity
results <- rbind(
  long[, .(case, quantity = district, value = score)],
  reach[, .(case, quantity = "reach", value = reach)]
)
print(results)
