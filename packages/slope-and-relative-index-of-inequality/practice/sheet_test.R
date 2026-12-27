# Test of the R lines on the cheat sheet: slope and relative index of smoking by education

## ---- before ----
library(data.table)

# The adults of the practice with both answers, under the names that the lines expect
dt <- fread("data/nhanes.csv")[education != "" & !is.na(smoker)]
setnames(dt, c("education", "smoker", "sample_weight", "survey"),
  c("group", "outcome", "weight", "year"))

# Order of the groups from the top to the bottom
dt[, group := factor(group, levels = c("college degree", "some college", "high school",
  "grades 9 to 11", "grade 8 or less"))]

## ---- after ----
# Second calculation in base R for one year. The ranks come from the rows of the people, sorted from
# the top: everybody in a group shares the mean of the first and the last place that it covers.
second_way <- function(data) {
  check <- as.data.frame(data)[order(as.integer(data$group)), ]
  last <- cumsum(as.numeric(check$weight)) / sum(check$weight)
  first <- c(0, last[-length(last)])
  check$own_rank <- (ave(first, check$group, FUN = min) + ave(last, check$group, FUN = max)) / 2

  # The three models without the design of the survey. It changes the intervals and leaves the
  # coefficients as they are.
  check$unit <- check$weight / mean(check$weight)
  own_line <- lm(outcome ~ own_rank, data = check, weights = unit)
  own_curve <- glm(outcome ~ own_rank, data = check, weights = unit, family = quasipoisson())
  own_logistic <- glm(outcome ~ own_rank, data = check, weights = unit, family = quasibinomial())

  # Rank of the third group, both indices, and the ratio of the shares in the logistic model
  c(rank = check$own_rank[match("high school", check$group)], SII = coef(own_line)[["own_rank"]],
    RII = exp(coef(own_curve)[["own_rank"]]),
    ratio = plogis(sum(coef(own_logistic))) / plogis(coef(own_logistic)[[1]]))
}
first_year <- second_way(dt[year == "2009-2010"])
last_year <- second_way(dt[year == "2011-2012"])

# The lines of the sheet analyse the last year, and the change from the first to the last
results <- data.table(
  quantity = c("rank of the third group", "SII", "RII", "ratio in the logistic model",
    "change of the SII"),
  # From the lines of the cheat sheet
  value = c(groups[year == "2011-2012"][3, rank], coef(fit$line)[["rank"]],
    exp(coef(fit$log)[["rank"]]), coef(ends$logistic)[["bottom"]] / coef(ends$logistic)[["top"]],
    tail(coef(both), 1)[[1]]),
  # From the second calculation
  expected = c(last_year, last_year[["SII"]] - first_year[["SII"]])
)
results
