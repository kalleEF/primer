# Concentration index: the toy example in R
#
# This script repeats the calculations behind the interactive figure. It runs from top to bottom.
# Change the numbers in step 1 to try an example of your own.

library(data.table)

# ---- Step 1: enter the data ----------------------------------------------------------------------

# One row for each situation in the figure, "default" is its starting point. The columns are five
# income groups of equal size, from the poorest fifth (p1) to the richest fifth (p5). The values are
# percentages of people who use a service. All numbers are invented.
countries <- data.table(
  case = c("default", "campaign", "country_a", "country_b", "ceiling", "zero"),
  p1   = c(       20,         30,          10,          45,         0,     40),
  p2   = c(       30,         40,          15,          55,       100,     60),
  p3   = c(       40,         50,          20,          65,       100,     50),
  p4   = c(       50,         60,          25,          75,       100,     40),
  p5   = c(       60,         70,          30,          85,       100,     50)
)

# ---- Step 2: arrange one row per income group ----------------------------------------------------

# melt() turns the columns p1 to p5 into rows. The same formula then works for every group.
groups <- melt(countries, id.vars = "case", variable.name = "fifth", value.name = "percent")

# Shares between 0 and 1 are easier to calculate with than percentages
groups[, users := percent / 100]

# People who do not use the service are the rest of each group
groups[, non_users := 1 - users]

# Position in the income ranking, from 0 (poorest person) to 1 (richest person). The poorest fifth
# covers the range from 0 to 0.2, so its middle is 0.1. The next groups have 0.3, 0.5, 0.7 and 0.9.
groups[, rank := (as.integer(fifth) - 0.5) / 5]

# One row per group and per way of counting, because the figure can count users or non-users
shares <- melt(
  groups,
  id.vars = c("case", "rank"),
  measure.vars = c("users", "non_users"),
  variable.name = "counted",
  value.name = "share"
)

# ---- Step 3: calculate the indices ---------------------------------------------------------------

# The mean over the five groups. It equals the population mean because the groups have equal size.
indices <- shares[, .(mean = mean(share)), by = .(case, counted)]

# The covariance between share and rank is positive if richer groups have larger shares. The mean
# rank is 0.5. The index needs a division by the number of groups, which mean() provides. The
# function cov() divides by the number of groups minus one and would give a value that is too large.
covariances <- shares[
  , .(covariance = mean((share - mean(share)) * (rank - 0.5))),
  by = .(case, counted)
]
indices <- indices[covariances, on = .(case, counted)]

# Generalised index GC: twice the covariance. It measures absolute differences.
indices[, GC := 2 * covariance]

# Standard index C: GC divided by the mean. It measures differences relative to the mean.
indices[, C := GC / mean]

# Erreygers index E: for a yes/no outcome it is four times GC
indices[, E := 4 * GC]

# Wagstaff index W: C divided by its largest possible value, 1 - mean
indices[, limit := 1 - mean]
indices[, W := C / limit]

# ---- Step 4: collect the results -----------------------------------------------------------------

# Mark the cases in which non-users were counted
indices[counted == "non_users", case := paste0(case, "_non_users")]

# One row per case and quantity. The application compares this table with the figure.
results <- melt(
  indices,
  id.vars = "case",
  measure.vars = c("mean", "C", "GC", "E", "W", "limit"),
  variable.name = "quantity",
  value.name = "value"
)

# Print a readable overview with three decimals, one row per case and one column per quantity
overview <- dcast(
  results[, .(case, quantity, value = round(value, 3))],
  case ~ quantity,
  value.var = "value"
)
print(overview)

# ---- Step 5: the same index from individual data -------------------------------------------------

# Surveys deliver one row per person. Here are 500 people for the case "default", 100 in each fifth.
# `used` is 1 for people who use the service and 0 for all others.
people <- groups[
  case == "default",
  .(used = rep(c(1, 0), times = c(percent, 100 - percent))),
  by = fifth
]

# Survey weights would go here. In this example every person counts once.
people[, weight := 1]

# Fractional rank: the middle of the range that an income group covers in the ranking. People with
# the same income share one rank. With exact incomes, the income takes the place of `fifth`.
setorder(people, fifth)
ranks <- people[, .(group_weight = sum(weight)), by = fifth]
ranks[, rank := (cumsum(group_weight) - group_weight / 2) / sum(group_weight)]
people[ranks, rank := i.rank, on = "fifth"]

# Weighted mean and weighted covariance, then the same formula as above
mean_used <- people[, weighted.mean(used, weight)]
mean_rank <- people[, weighted.mean(rank, weight)]
covariance <- people[, weighted.mean((used - mean_used) * (rank - mean_rank), weight)]
C_people <- 2 * covariance / mean_used

# The result is 0.2, the same value as C for the case "default"
print(C_people)
