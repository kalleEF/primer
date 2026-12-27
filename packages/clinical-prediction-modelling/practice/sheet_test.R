# Runs the lines of the cheat sheet with the data of the practice

## ---- before ----
# A model from the first period predicts the risk of death within ten years in the second one
library(data.table)
columns <- c("age", "sex", "systolic", "hba1c", "died")
old <- na.omit(fread("data/nhanes_1988_1994.csv")[, ..columns])
new <- na.omit(fread("data/nhanes_1999_2008.csv")[, ..columns])
published <- glm(died ~ age + sex + systolic + hba1c, family = binomial, data = old)
dt <- new[, .(outcome = died, risk = predict(published, newdata = new, type = "response"))]

## ---- after ----
# C from the ranks of the risks (the statistic of Mann and Whitney)
ranks <- rank(dt$risk)
cases <- dt$outcome == 1
pairs <- sum(cases) * sum(!cases)
c_by_rank <- (sum(ranks[cases]) - sum(cases) * (sum(cases) + 1) / 2) / pairs

# The new intercept: the step at which expected and observed outcomes are equal
gap <- function(step) sum(plogis(qlogis(dt$risk) + step)) - sum(dt$outcome)
step <- uniroot(gap, c(-3, 3), tol = 1e-10)$root
updated <- plogis(qlogis(dt$risk) + step)

# Net benefit from the numbers of true and false positives
benefit <- function(risk) {
  mean(risk >= 0.2 & cases) - mean(risk >= 0.2 & !cases) * 0.2 / 0.8
}

# The slope is right if the errors, weighted with the log odds, are zero on average
line <- coef(glm(outcome ~ log_odds, binomial, data = dt))
error <- dt$outcome - plogis(line[[1]] + coef(spread)[[2]] * dt$log_odds)
results <- data.table(
  quantity = c("C", "observed / expected", "slope: weighted errors", names(net)),
  value = c(C$concordance, OE, mean(error * dt$log_odds), sapply(net, mean)),
  expected = c(c_by_rank, mean(dt$outcome) / mean(dt$risk), 0, benefit(dt$risk), benefit(1),
    benefit(updated))
)
