# Test of the R lines on the cheat sheet: fair or poor health in the United States

## ---- before ----
library(data.table)

# The people of the practice under the names that the lines expect
answers <- fread("data/answers.csv", na.strings = "")

# Top = high number
dt <- answers[, .(ladder = 11 - place, school, job = prestige, income, sex, age, weight,
  outcome = as.integer(health %in% c("fair", "poor")), stratum = area, cluster)]
set.seed(4)

## ---- after ----
# Second calculation in base R: raw scales in lm(), times the standard deviation of the ladder
raw <- as.data.frame(answers)

# Outcome, and the scale turned round
raw$bad <- raw$health %in% c("fair", "poor")
raw$up <- 11 - raw$place
spread <- 100 * sqrt(cov.wt(raw["up"], raw$weight, method = "ML")$cov[1, 1])

# Both models
one <- lm(bad ~ up + sex + age, raw, weights = weight)
all <- lm(bad ~ up + school + prestige + log(income) + sex + age, raw, weights = weight)

# Standard error of the change from a linear formula: what each person adds to both coefficients
pull <- function(model) {
  drop((model.matrix(model) * raw$weight * resid(model)) %*% summary(model)$cov.unscaled[, "up"])
}

# The difference of both, added up within the clusters
total <- data.table(area = raw$area, cluster = raw$cluster, part = pull(all) - pull(one))[,
  .(part = sum(part)), by = .(area, cluster)]

# Differences of the clusters from the average of their area
total[, `:=`(n = .N, centre = mean(part)), by = area]
error <- spread * sqrt(total[n > 1, sum(n / (n - 1) * (part - centre)^2)])

# The lines of the sheet against the second calculation. The bootstrap error of the change has to
# lie within a fifth of the one from the formula.
ratio <- unname(SE(r)[3]) / error
c(ratio = ratio)

# All values in one table
results <- data.table(
  quantity = c("ladder alone", "ladder beside", "change", "error of the change is close"),
  value = c(coef(r), abs(ratio - 1) < 0.2),
  expected = c(spread * coef(one)[["up"]], spread * coef(all)[["up"]],
    spread * (coef(all)[["up"]] - coef(one)[["up"]]), 1)
)
results
