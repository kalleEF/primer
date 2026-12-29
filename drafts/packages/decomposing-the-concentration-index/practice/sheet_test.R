# Test of the R lines on the cheat sheet: inactivity in Spain by income

## ---- before ----
library(data.table)

# The people of the practice under the names that the lines expect
dt <- fread("data/inactivity.csv")[, .(outcome = inactive, income, weight,
  x1 = as.integer(education == "low"), x2 = abroad)]

## ---- after ----
# Second calculation: covariances with the rank, divided by n
two_cov <- function(v) 2 * cov.wt(cbind(v, dt$rank), dt$weight, method = "ML")$cov[1, 2]
m <- lm(outcome ~ x1 + x2, dt, weights = weight)
mean_y <- sum(dt$outcome * dt$weight) / sum(dt$weight)

# The lines of the sheet against the second calculation
results <- data.table(
  quantity = c("index", "contribution of x1", "contribution of x2", "rest"),
  # From the lines of the cheat sheet
  value = c(C, part[["x1"]], part[["x2"]], C - sum(part)),
  # From the covariances. The rest is the index of the residuals.
  expected = c(two_cov(dt$outcome), coef(m)[["x1"]] * two_cov(dt$x1),
    coef(m)[["x2"]] * two_cov(dt$x2), two_cov(residuals(m))) / mean_y
)
results
