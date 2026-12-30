# Test of the R lines on the cheat sheet: places with eight people each, for which all results also
# follow from simple formulas

## ---- before ----
library(data.table)

# The first eight people of each neighbourhood with at least eight. For the lines, village stands in
# the place of deprivation, a characteristic of the place.
adults <- fread("data/adults.csv")
dt <- adults[, if (.N >= 8) .SD[1:8], by = place]
setnames(dt, c("inactive", "village"), c("outcome", "deprivation"))

## ---- after ----
# The results of the lines
limits <- intervals(model, which = "fixed")$fixed["deprivation", ]

# Second calculation. For the averages: the levels that the model itself reports.
blup <- coef(empty)[as.character(places$place), 1]

# Design effect: variance of the average of a place, compared with independent people
second_effect <- 8 * (between + within / 8) / (between + within)

# Coefficient of the place: generalised least squares, with the inverse of the covariance matrix
# of the eight people written out for the variances of the model
t2 <- getVarCov(model)[1, 1]
s2 <- sigma(model)^2
inverse <- solve(diag(8) * s2 + t2)
x <- cbind(1, dt$deprivation, dt$age, dt$sex == "male")
rows <- split(seq_len(nrow(dt)), dt$place)

# Sums over all places
a <- Reduce(`+`, lapply(rows, function(r) t(x[r, ]) %*% inverse %*% x[r, ]))
b <- Reduce(`+`, lapply(rows, function(r) t(x[r, ]) %*% inverse %*% dt$outcome[r]))
estimate <- solve(a, b)[2]
error <- sqrt(solve(a)[2, 2])

# Degrees of freedom of a characteristic of places: places minus 2
half_width <- qt(0.975, length(rows) - 2) * error

# The lines of the sheet against the second calculation
results <- data.table(
  quantity = c("largest estimate", "smallest estimate", "sum of all estimates", "design effect",
    "coefficient", "lower limit", "upper limit"),
  # From the lines
  value = c(max(places$estimate), min(places$estimate), sum(places$estimate), effect,
    limits[["est."]], limits[["lower"]], limits[["upper"]]),
  # From the second calculation
  expected = c(max(blup), min(blup), sum(blup), second_effect,
    estimate, estimate - half_width, estimate + half_width)
)
results
