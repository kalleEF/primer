# Test of the R lines on the cheat sheet: dissatisfaction with health in Poland

## ---- before ----
library(data.table)

# The people and the lists of the practice under the names that the lines expect
dt <- fread("data/people.csv")[, .(job, outcome = dissatisfied, sex, age, weight,
  cluster = household)]
scales <- fread("data/scales.csv")

## ---- after ----
# The result of the lines, without the intervals
result <- gradients(dt)

# Second calculation in base R: the regression on the raw scores, times their standard deviation
people <- as.data.frame(fread("data/people.csv"))
list_of <- as.data.frame(fread("data/scales.csv"))
row <- match(people$job, list_of$job)

# cov.wt() gives the weighted variance; method = "ML" divides by the sum of the weights
second <- sapply(c("isei", "siops"), function(name) {
  people$score <- list_of[row, name]
  spread <- sqrt(cov.wt(people["score"], people$weight, method = "ML")$cov[1, 1])
  100 * spread * coef(lm(dissatisfied ~ score + sex + age, people, weights = weight))[["score"]]
})

# The lines of the sheet against the second calculation
results <- data.table(
  quantity = c("gradient along ISEI", "gradient along SIOPS", "difference"),
  value = c(result[["isei"]], result[["siops"]], result[["difference"]]),
  expected = c(second[["isei"]], second[["siops"]], second[["isei"]] - second[["siops"]])
)
results
