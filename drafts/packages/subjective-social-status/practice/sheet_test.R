# Test of the R lines on the cheat sheet: fair or poor health in the United States

## ---- before ----
library(data.table)

# The people of the practice under the names that the lines expect
answers <- fread("data/answers.csv", na.strings = "")
dt <- answers[, .(ladder = 11 - place, school, job = prestige, income, sex, age, weight,
  outcome = as.integer(health %in% c("fair", "poor")), stratum = area, cluster)]

## ---- after ----
# The results of the lines
result <- c(coef(alone)[["ladder"]], coef(beside)[["ladder"]], confint(beside)["ladder", ])

# Second calculation in base R: raw scales in lm(), times the standard deviation of the ladder
raw <- as.data.frame(answers)
raw$bad <- raw$health %in% c("fair", "poor")
raw$up <- 11 - raw$place
spread <- sqrt(cov.wt(raw["up"], raw$weight, method = "ML")$cov[1, 1])
one <- lm(bad ~ up + sex + age, raw, weights = weight)
all <- lm(bad ~ up + school + prestige + log(income) + sex + age, raw, weights = weight)

# Limits from the sums of the clusters: what each cluster adds to the coefficient of the ladder
influence <- (model.matrix(all) * raw$weight * resid(all)) %*% summary(all)$cov.unscaled[, "up"]
total <- data.table(area = raw$area, cluster = raw$cluster, part = drop(influence))[,
  .(part = sum(part)), by = .(area, cluster)]
total[, `:=`(n = .N, centre = if (.N > 1) mean(part) else 0), by = area]
spread_of_b <- sqrt(total[, sum(fifelse(n > 1, n / pmax(n - 1, 1), 1) * (part - centre)^2)])

# Degrees of freedom: clusters minus areas, plus 1, minus the coefficients of the model
freedom <- nrow(total) - uniqueN(total$area) + 1 - length(coef(all))
limits <- spread * (coef(all)[["up"]] + c(-1, 1) * qt(0.975, freedom) * spread_of_b)

# The lines of the sheet against the second calculation
results <- data.table(
  quantity = c("ladder alone", "ladder beside", "lower limit", "upper limit"),
  value = result,
  expected = c(spread * coef(one)[["up"]], spread * coef(all)[["up"]], limits)
)
results
