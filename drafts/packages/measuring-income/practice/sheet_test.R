# Test of the R lines on the cheat sheet: dissatisfaction with health in Poland, round of 2015

## ---- before ----
library(data.table)

# The people of the practice under the names that the lines expect
dt <- fread("data/households.csv")[, .(household, income, adults, children,
  outcome = dissatisfied, weight)]

## ---- after ----
# Second calculation in base R: the weight of all people with less money, plus half of the weight
# of those with the same income
second <- as.data.frame(dt)
gap_again <- function(x) {
  at <- tapply(second$weight, x, sum)
  below <- c(0, cumsum(at)[-length(at)])
  place <- ((below + at / 2) / sum(at))[as.character(x)]

  # Differences of two group means as the coefficient of a regression
  ends <- place <= 0.2 | place > 0.8
  low <- as.numeric(place[ends] <= 0.2)
  coef(lm(outcome ~ low, data = second[ends, ], weights = second$weight[ends]))[["low"]]
}

# The lines of the sheet against the second calculation
result <- both(dt)
results <- data.table(
  quantity = c("gap with the modified scale", "gap with the square root"),
  # From the lines of the cheat sheet
  value = unname(result),
  # From the second calculation
  expected = c(gap_again(second$modified), gap_again(second$root))
)
