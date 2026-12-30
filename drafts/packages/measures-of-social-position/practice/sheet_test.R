# Test of the R lines on the cheat sheet: dissatisfaction with health in Poland

## ---- before ----
library(data.table)

# The people of the practice under the names that the lines expect
levels <- c("primary", "vocational", "secondary", "tertiary")
dt <- fread("data/poland.csv", na.strings = "")[age >= 30 & age <= 64,
  .(outcome = dissatisfied, weight, education = match(education, levels), income, age,
    female = as.integer(sex == "female"))]

## ---- after ----
# Second calculation: rank by counting the weight below, slopes with the normal equations
known <- as.data.frame(dt[complete.cases(dt)])
count_rank <- function(x, w) {
  vapply(x, function(v) (sum(w[x < v]) + sum(w[x == v]) / 2) / sum(w), 0)
}
e <- count_rank(known$education, known$weight)
i <- count_rank(known$income, known$weight)

# Slopes of the first k columns, with age and sex in each model
slopes <- function(ranks, k) {
  x <- cbind(ranks, known$age, known$female, 1)
  -100 * solve(crossprod(x, x * known$weight), crossprod(x, known$weight * known$outcome))[1:k, 1]
}
alone <- c(slopes(e, 1), slopes(i, 1))

# The lines of the sheet against the second calculation
results <- data.table(
  quantity = c("education alone", "income alone", "second minus first", "education, one model",
    "income, one model"),
  value = unname(gaps(d)),
  expected = unname(c(alone, alone[2] - alone[1], slopes(cbind(e, i), 2)))
)
results
