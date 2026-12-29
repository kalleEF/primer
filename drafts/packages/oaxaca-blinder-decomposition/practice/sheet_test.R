# Test of the R lines on the cheat sheet: distress of unemployed and employed people in Spain

## ---- before ----
library(data.table)

# The people of the practice under the names that the lines expect
dt <- na.omit(fread("data/distress.csv")[work != "other"])[, .(
  group = fifelse(work == "unemployed", 1, 2), outcome = distress, weight, x1 = income,
  x2 = support)]

## ---- after ----
# The result of the lines, without the intervals
result <- parts(r1, r2)

# Second calculation: predictions of each model for the people of both groups
model_1 <- lm(outcome ~ x1 + x2, dt[group == 1], weights = weight)
model_2 <- lm(outcome ~ x1 + x2, dt[group == 2], weights = weight)
means <- sapply(list(model_1, model_2), function(model) {
  c(dt[group == 1, weighted.mean(predict(model, .SD), weight)],
    dt[group == 2, weighted.mean(predict(model, .SD), weight)])
})

# The lines of the sheet against the second calculation
results <- data.table(
  quantity = c("composition", "remaining", "with group 1", "with group 2"),
  # From the lines of the cheat sheet
  value = c(result[["composition"]], result[["remaining"]], result[["with_1"]],
    result[["with_2"]]),
  # From the predictions
  expected = c(mean(means[1, ] - means[2, ]),
    means[1, 1] - means[2, 2] - mean(means[1, ] - means[2, ]),
    means[1, 1] - means[2, 1], means[1, 2] - means[2, 2])
)
results
