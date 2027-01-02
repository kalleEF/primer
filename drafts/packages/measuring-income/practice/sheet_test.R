# Test of the R lines on the cheat sheet: dissatisfaction with health in Poland, round of 2015

## ---- before ----
library(data.table)

# The people of the practice under the names that the lines expect
dt <- fread("data/households.csv")[, .(household, income, adults, children, age,
  outcome = dissatisfied, weight)]

## ---- after ----
# Second calculation in base R: the weight of all people with less money, plus half of the weight
# of those with the same income
second <- as.data.frame(dt)
gap_again <- function(x) {
  at <- tapply(second$weight, x, sum)
  place <- ((cumsum(at) - at / 2) / sum(at))[as.character(x)]
  d <- cbind(second, low = place < 0.2, high = place >= 0.8)
  d <- d[!is.na(d$outcome), ]

  # Gap in each age group as the coefficient of a regression, averaged with the weights
  gaps <- sapply(split(d, d$ages), function(a) {
    a <- a[a$low | a$high, ]
    coef(lm(outcome ~ low, data = a, weights = a$weight))[[2]]
  })
  100 * sum(gaps * tapply(d$weight, d$ages, sum)) / sum(d$weight)
}
modified <- round(second$income / (0.5 + 0.5 * second$adults + 0.3 * second$children), 2)
root <- round(second$income / sqrt(second$adults + second$children), 2)

# The lines of the sheet against the second calculation
results <- data.table(
  quantity = c("gap with the modified scale", "gap with the square root", "difference"),
  # From the lines of the cheat sheet
  value = unname(gaps(dt)),
  # From the second calculation
  expected = c(gap_again(modified), gap_again(root), gap_again(root) - gap_again(modified))
)
results
