# Test of the R lines on the cheat sheet: inactivity in Spain by income

## ---- before ----
library(data.table)

# The people of the practice under the names that the lines expect
dt <- fread("data/inactivity.csv")[, .(outcome = inactive, income, weight,
  x1 = as.integer(education == "low"), x2 = abroad)]

## ---- after ----
# The result of the lines, without the intervals
result <- parts(1:n)

# Second calculation: covariances with the rank, divided by n
line <- dt[, .(w = sum(weight)), keyby = income]
line[, rank := (cumsum(w) - w / 2) / sum(w)]
dt[line, rank := i.rank, on = "income"]
two_cov <- function(v) 2 * cov.wt(cbind(v, dt$rank), dt$weight, method = "ML")$cov[1, 2]
m <- lm(outcome ~ x1 + x2, dt, weights = weight)
mean_y <- sum(dt$outcome * dt$weight) / sum(dt$weight)

# The lines of the sheet against the second calculation
second <- c(coef(m)[["x1"]] * two_cov(dt$x1), coef(m)[["x2"]] * two_cov(dt$x2),
  two_cov(residuals(m)))
results <- data.table(
  quantity = c("index", "x1", "x2", "rest", "x1, per cent", "x2, per cent", "rest, per cent"),
  # From the lines of the cheat sheet
  value = result[c("C", "x1", "x2", "rest", "per_cent.x1", "per_cent.x2", "per_cent.rest")],
  # From the covariances. The rest is the index of the residuals.
  expected = c(two_cov(dt$outcome) / mean_y, second / mean_y,
    100 * second / two_cov(dt$outcome))
)
results
