# Concentration index: the toy example in R
#
# This script repeats the calculations behind the interactive figure. It runs from top to bottom.
# Change the numbers in step 1 to try an example of your own.

library(data.table)

# ---- Step 1: enter the data ----------------------------------------------------------------------

# One row for each situation in the figure. The columns p1 to p5 are five income groups of equal
# size, from the poorest to the richest fifth. The values are percentages of people who use a
# service. All numbers are invented.
countries <- rbindlist(list(
  # Starting values of the figure
  data.table(case = "default",      p1 = 20, p2 = 30, p3 = 40, p4 = 50, p5 = 60),
  # Experiment 1: two countries with the same gaps, counted by users and by non-users
  data.table(case = "country_a",    p1 =  5, p2 = 10, p3 = 15, p4 = 20, p5 = 25),
  data.table(case = "country_b",    p1 = 60, p2 = 65, p3 = 70, p4 = 75, p5 = 80),
  # Experiment 2: before and after a campaign that adds 20 points everywhere
  data.table(case = "before",       p1 = 30, p2 = 40, p3 = 50, p4 = 60, p5 = 70),
  data.table(case = "after",        p1 = 50, p2 = 60, p3 = 70, p4 = 80, p5 = 90),
  # Experiment 3: nobody in the two poorest fifths, everyone else
  data.table(case = "ceiling",      p1 =  0, p2 =  0, p3 = 100, p4 = 100, p5 = 100),
  # Experiment 4: a curve that crosses the diagonal
  data.table(case = "crossing",     p1 = 20, p2 = 70, p3 = 60, p4 = 50, p5 = 30),
  # One solution for each task under "Your turn"
  data.table(case = "same_c",       p1 = 10, p2 = 15, p3 = 20, p4 = 25, p5 = 30),
  data.table(case = "low_coverage", p1 =  1, p2 =  2, p3 =  3, p4 =  4, p5 = 10),
  data.table(case = "one_half",     p1 = 40, p2 = 45, p3 = 50, p4 = 55, p5 = 60)
))

# ---- Step 2: arrange one row per income group ----------------------------------------------------

# melt() turns the columns p1 to p5 into rows. The same formula then works for every group.
groups <- melt(countries, id.vars = "case", variable.name = "fifth", value.name = "percent")

# Shares between 0 and 1 are easier to calculate with than percentages
groups[, users := percent / 100]

# People who do not use the service are the rest of each group
groups[, non_users := 1 - users]

# Position in the income ranking, from 0 (poorest) to 1 (richest). The poorest fifth covers the
# stretch from 0 to 0.2, so its middle is 0.1. The next groups have 0.3, 0.5, 0.7 and 0.9.
groups[, rank := (as.integer(fifth) - 0.5) / 5]

# One row per group and per way of counting, because the figure can count users or non-users
shares <- melt(
  groups,
  id.vars = c("case", "rank"),
  measure.vars = c("users", "non_users"),
  variable.name = "counted",
  value.name = "outcome"
)

# ---- Step 3: calculate the indices ---------------------------------------------------------------

# The weight of each position is -0.8, -0.4, 0, 0.4 or 0.8
shares[, position_weight := 2 * rank - 1]

# The mean over the five groups. It equals the population mean because the groups have equal size.
# The generalised index GC is the average of the weighted shares. It measures differences in points.
indices <- shares[
  , .(mean = mean(outcome), GC = mean(outcome * position_weight)),
  by = .(case, counted)
]

# Software often uses another form with the same result: twice the covariance between outcome and
# rank. The mean rank is 0.5. The function cov() would divide by 4 rather than 5 groups and give a
# value that is too large, so the covariance is written out here.
by_covariance <- shares[
  , .(GC = 2 * mean((outcome - mean(outcome)) * (rank - 0.5))),
  by = .(case, counted)
]
stopifnot(all.equal(indices$GC, by_covariance$GC)) # stops the script if the two forms differ

# Standard index C: GC divided by the mean. It measures differences relative to the mean.
indices[, C := GC / mean]

# Erreygers index E: for a yes/no outcome it is four times GC
indices[, E := 4 * GC]

# Largest possible values of C and E at this mean
indices[, limit := 1 - mean]
indices[, limit_E := 4 * mean * (1 - mean)]

# Wagstaff index W: C divided by its largest possible value
indices[, W := C / limit]

# ---- Step 4: collect the results -----------------------------------------------------------------

# Mark the cases in which non-users were counted
indices[counted == "non_users", case := paste0(case, "_non_users")]

# One row per case and quantity. The application compares this table with the figure.
results <- melt(
  indices,
  id.vars = "case",
  measure.vars = c("mean", "C", "GC", "E", "W", "limit", "limit_E"),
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
