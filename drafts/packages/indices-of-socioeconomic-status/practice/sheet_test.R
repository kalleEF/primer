# Test of the R lines on the cheat sheet: smoking in Poland

## ---- before ----
library(data.table)

# The people of the practice with their points, under the names that the lines expect
people <- fread("data/people.csv")
average <- people[!is.na(income), .(m = weighted.mean(income, weight)), keyby = education]
average[, points := 1 + 6 * (m - min(m)) / (max(m) - min(m))]
line <- people[!is.na(income), .(w = sum(weight)), keyby = income]
line[, points := 1 + (ceiling(13 * (cumsum(w) - w / 2) / sum(w)) - 1) / 2]
dt <- people[, .(edu = average$points[match(education, average$education)],
  job = 1 + 6 * (isei - 11) / 78, inc = line$points[match(income, line$income)],
  outcome = smokes, sex, age, weight, cluster = household)]

## ---- after ----
# The result of the lines, without the intervals
result <- compare(full)

# Second calculation in base R: regressions on the raw points, times their standard deviation
raw <- as.data.frame(dt[!is.na(index)])
second <- sapply(m, function(v) {
  raw$score <- raw[[v]]
  spread <- sqrt(cov.wt(raw["score"], raw$weight, method = "ML")$cov[1, 1])
  100 * spread * coef(lm(outcome ~ score + sex + age, raw, weights = weight))[["score"]]
})

# The lines of the sheet against the second calculation
results <- data.table(
  quantity = c("index", "education", "occupation", "income", "index minus education"),
  value = c(result[["index"]], result[["edu"]], result[["job"]], result[["inc"]],
    result[["minus.edu"]]),
  expected = c(second[["index"]], second[["edu"]], second[["job"]], second[["inc"]],
    second[["index"]] - second[["edu"]])
)
results
