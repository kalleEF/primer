# Kitagawa decomposition: the toy example in R
# Run it from top to bottom. Two cities, two levels of education, and three choices of weights.
library(data.table)

# ---- 1. The cases -------------------------------------------------------------------------------
# sA, sB: per cent of adults with low education. low and high: per cent in poor health within the
# groups of city A and B. weights: 0 averages, 1 the rates of A, 2 the rates of B.
cases <- data.table(
  case = c("default", "year B", "year A", "equal rates", "A with the composition of B",
    "rates of B", "rates of A", "parallel lines", "no gradient", "opposite signs"),
  sA = c(60, 20, 50, 60, 20, 60, 60, 60, 60, 20),
  lowA = c(40, 40, 36, 35, 35, 50, 50, 40, 25, 45),
  highA = c(15, 10, 8, 10, 10, 10, 10, 15, 25, 25),
  sB = c(25, 20, 20, 20, 20, 40, 40, 25, 25, 50),
  lowB = c(38, 40, 40, 45, 45, 30, 30, 38, 20, 40),
  highB = c(14, 10, 10, 20, 20, 10, 10, 13, 20, 10),
  weights = c(0, 0, 0, 0, 0, 2, 1, 0, 0, 0)
)

# ---- 2. The rates of both cities ----------------------------------------------------------------
# Share times rate, added up over both groups
cases[, rateA := (sA * lowA + (100 - sA) * highA) / 100]
cases[, rateB := (sB * lowB + (100 - sB) * highB) / 100]
cases[, difference := rateA - rateB]

# ---- 3. The composition part --------------------------------------------------------------------
# With two groups, the shares differ by the same number of points in opposite directions. Each
# point is worth the gap between low and high education: in A, in B, or on average.
cases[, gap := fcase(
  weights == 0, (lowA - highA + lowB - highB) / 2,
  weights == 1, lowA - highA,
  weights == 2, lowB - highB
)]
cases[, composition := (sA - sB) / 100 * gap]

# ---- 4. The rate part ---------------------------------------------------------------------------
# What is left. For the averages, it can be calculated directly as well.
cases[, rates := difference - composition]
cases[, directly := (sA + sB) / 200 * (lowA - lowB) + (1 - (sA + sB) / 200) * (highA - highB)]
cases[, .(case, weights, difference, composition, rates, directly)]

# ---- 5. All values in one table -----------------------------------------------------------------
# melt() turns the columns of results into rows
results <- melt(cases, id.vars = "case", variable.name = "quantity", value.name = "value",
  measure.vars = c("rateA", "rateB", "difference", "composition", "rates"))
results
