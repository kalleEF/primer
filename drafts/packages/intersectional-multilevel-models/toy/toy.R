# Intersectional inequality (MAIHDA): the toy example in R
# Run it from top to bottom. Eight groups from three positions, and what the second model makes of
# the group that has all three.
library(data.table)

# ---- 1. The cases -------------------------------------------------------------------------------
# people, mean: how many people of group X were asked, and their average. spread: how far the groups
# typically lie away from their sums.
cases <- data.table(
  case = c("default", "10 people", "one exception", "third country before", "everything adds up",
    "wide interval", "low PCV", "below the sum", "largest spread"),
  people = c(200, 10, 200, 200, 200, 5, 200, 400, 5),
  mean = c(52, 52, 52, 36, 36, 54, 52, 15, 10),
  spread = c(4, 4, 2, 4, 0, 10, 9, 8, 12)
)

# ---- 2. The sums ----------------------------------------------------------------------------------
# All combinations of the three positions, and the points that go along with each of them
groups <- CJ(woman = 0:1, education = 0:1, income = 0:1)
groups[, sum := 20 + 3 * woman + 5 * education + 8 * income]
groups

# Variance of the eight sums (divided by 8, because these are all groups), and the sum of group X
variance_of_sums <- groups[, mean((sum - mean(sum))^2)]
sum_x <- groups[woman == 1 & education == 1 & income == 1, sum]

# ---- 3. Both models -------------------------------------------------------------------------------
# Variance between the groups in the second and in the first model, and the weight of the average
within <- 20
cases[, second := spread^2]
cases[, first := variance_of_sums + second]
cases[, weight := second / (second + within^2 / people)]
results <- cases[, .(
  case,
  estimate = sum_x + weight * (mean - sum_x),
  extra = weight * (mean - sum_x),
  margin = 1.96 * sqrt(second * (1 - weight)),
  pcv = 100 * (first - second) / first,
  vpc = 100 * first / (first + within^2),
  gap = sum_x + weight * (mean - sum_x) - 20
)]
results

# ---- 4. All values in one table -------------------------------------------------------------------
# melt() turns the columns of results into rows
results <- melt(results, id.vars = "case", variable.name = "quantity", value.name = "value")
results
