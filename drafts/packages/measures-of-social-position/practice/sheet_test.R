# Test of the R lines on the cheat sheet: dissatisfaction with health in Poland

## ---- before ----
library(data.table)

# The people of the practice under the names that the lines expect
levels <- c("primary", "vocational", "secondary", "tertiary")
dt <- fread("data/poland.csv", na.strings = "")[age >= 30 & age <= 64,
  .(outcome = dissatisfied, weight, education = match(education, levels), income)]

## ---- after ----
# Second calculation: rank by counting the weight below, slope from covariances
known <- dt[complete.cases(dt)]
count_rank <- function(x, w) {
  vapply(x, function(v) (sum(w[x < v]) + sum(w[x == v]) / 2) / sum(w), 0)
}
e <- count_rank(known$education, known$weight)
i <- count_rank(known$income, known$weight)
moments <- cov.wt(cbind(known$outcome, e, i), known$weight)$cov
result <- gaps(d)

# The lines of the sheet against the second calculation
results <- data.table(
  quantity = c("education alone", "income alone", "education, one model", "income, one model"),
  # From the lines of the cheat sheet
  value = result,
  # From the covariances
  expected = c(-moments[1, 2] / moments[2, 2], -moments[1, 3] / moments[3, 3],
    -solve(moments[2:3, 2:3], moments[2:3, 1]))
)
results
