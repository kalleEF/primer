# Test of the R lines on the cheat sheet: daily smoking by sex, education and age group in Spain

## ---- before ----
library(data.table)

# The people of the practice under the names that the lines expect
adults <- fread("data/adults.csv")
dt <- adults[, .(outcome = smoker, sex, education, age_group)]

## ---- after ----
# Second calculation. The model reports the levels of the strata itself: the distances.
levels <- ranef(m2)[as.character(strata$stratum), 1]

# The sums with the coefficients written out
b <- fixef(m2)
name <- function(position) paste0(position, strata[[position]])
points <- function(position) fcoalesce(unname(b[name(position)]), 0)
sums <- b[["(Intercept)"]] + points("sex") + points("education") + points("age_group")

# Spread of each distance: precision of the people plus precision of the strata
spread <- 1 / sqrt(strata$n / sigma(m2)^2 + 1 / b2)

# VPC and PCV from the standard deviations that the models print
sd_1 <- sqrt(getVarCov(m1)[1, 1]) / sigma(m1)
second_vpc <- 100 * (1 - 1 / (1 + sd_1^2))
second_pcv <- 100 - 100 * getVarCov(m2)[1, 1] / getVarCov(m1)[1, 1]

# The lines of the sheet against the second calculation
results <- data.table(
  quantity = c("vpc", "pcv", "largest difference of the sums",
    "largest difference of the distances", "sum of the squared distances", "sum of the margins"),
  # From the lines
  value = c(vpc, pcv, max(abs(strata$sum - sums)), max(abs(strata$distance - levels)),
    sum(strata$distance^2), sum(strata$margin)),
  # From the second calculation
  expected = c(second_vpc, second_pcv, 0, 0, sum(levels^2), sum(1.96 * spread))
)
results
