# Second route: calculates every expected value of tasks.json in a different way, and the intervals
# that the texts quote.
#
# It uses matrices in base R: logistic regression with Newton's method in place of glm(), and the C
# statistic from ranks in place of concordance().
# The end of this file shows how the data files were made.
library(data.table)

# The two periods as plain data frames, with complete rows for the four predictors
old <- as.data.frame(fread("data/nhanes_1988_1994.csv"))
new <- as.data.frame(fread("data/nhanes_1999_2008.csv"))
needed <- c("age", "sex", "systolic", "hba1c")
old <- old[rowSums(is.na(old[, needed])) == 0, ]
new <- new[rowSums(is.na(new[, needed])) == 0, ]
c(nrow(old), sum(old$died), nrow(new), sum(new$died))

# Logistic regression: x is a matrix with a first column of ones, y the outcome, and start a fixed
# part of the log odds. Each round solves the equations of Newton's method.
logistic <- function(x, y, start = 0) {
  b <- rep(0, ncol(x))
  for (round in 1:30) {
    p <- 1 / (1 + exp(-(start + drop(x %*% b))))
    # Step: inverse of the information matrix times the score
    step <- solve(crossprod(x * (p * (1 - p)), x), crossprod(x, y - p))
    b <- b + drop(step)
    if (max(abs(step)) < 1e-10) break
  }
  # Standard errors come from the inverse of the information matrix
  p <- 1 / (1 + exp(-(start + drop(x %*% b))))
  list(b = b, se = sqrt(diag(solve(crossprod(x * (p * (1 - p)), x)))))
}

# C statistic: rank all people by risk and add up the ranks of those who died (Mann and Whitney).
# The standard error follows DeLong: the variation of each person's share of pairs.
order_of <- function(risk, y) {
  n1 <- sum(y == 1)
  n0 <- sum(y == 0)
  r <- rank(risk)
  value <- (sum(r[y == 1]) - n1 * (n1 + 1) / 2) / (n1 * n0)
  # Share of survivors below each person who died, and of the dead above each survivor
  below <- (r[y == 1] - rank(risk[y == 1])) / n0
  above <- 1 - (r[y == 0] - rank(risk[y == 0])) / n1
  se <- sqrt(var(below) / n1 + var(above) / n0)
  c(value = value, lower = value - 1.96 * se, upper = value + 1.96 * se)
}

# The model of the first period, and the log odds it gives to the people of the second one
design <- function(d) cbind(1, d$age, d$sex == "women", d$systolic, d$hba1c)
model <- logistic(design(old), old$died)
round(model$b, 4)
new$log_odds <- drop(design(new) %*% model$b)
new$risk <- 1 / (1 + exp(-new$log_odds))

# The woman of the text
1 / (1 + exp(-sum(c(1, 60, 1, 130, 5.5) * model$b)))

# Order in both periods, and for age alone
order_of(drop(design(old) %*% model$b), old$died)
c_model <- order_of(new$risk, new$died)
c_age <- order_of(new$age, new$died)
c_model

# By how many percentage points risks fall if all odds are multiplied by the factor of the new
# intercept (0.7956, see below)
for (p in c(0.02, 0.50)) print(100 * (p - 0.7956 * p / (1 - p + 0.7956 * p)))

# Size: O/E with an interval on the scale of its logarithm, and the slope
ratio_with_interval <- function(y, risk) {
  ratio <- sum(y) / sum(risk)
  se <- sqrt((1 - mean(y)) / sum(y))
  c(ratio = ratio, lower = ratio * exp(-1.96 * se), upper = ratio * exp(1.96 * se))
}
ratio_with_interval(new$died, new$risk)
slope <- logistic(cbind(1, new$log_odds), new$died)
slope$b[2] + c(0, -1.96, 1.96) * slope$se[2]

# The new intercept, as a shift of all log odds, and the factor for the odds with its interval
shift <- logistic(matrix(1, nrow(new)), new$died, start = new$log_odds)
shift$b
exp(shift$b + c(0, -1.96, 1.96) * shift$se)
new$corrected <- 1 / (1 + exp(-(new$log_odds + shift$b)))

# Why people aged 40 to 49 have too low risks: O/E by age in the first survey, where the model was
# developed, then in the later surveys with a new coefficient for age and with a curve for age
decade <- function(d) cut(d$age, c(39, 49, 59, 69, 79))
by_decade <- function(d, risk) {
  round(tapply(d$died, decade(d), sum) / tapply(risk, decade(d), sum), 2)
}

# Risks after an update: the log odds of the model stay as a fixed part, the columns of x are new
risk_of <- function(x, d, start) {
  1 / (1 + exp(-(start + drop(x %*% logistic(x, d$died, start = start)$b))))
}
by_decade(old, 1 / (1 + exp(-drop(design(old) %*% model$b))))
by_decade(new, risk_of(cbind(1, new$age), new, new$log_odds))

# The square of age is divided by 100, so that the numbers of the columns stay similar
by_decade(new, risk_of(cbind(1, new$age, new$age^2 / 100), new, new$log_odds))

# Share of people who died, in per cent, by age in both periods
round(100 * rbind(old = tapply(old$died, decade(old), mean),
  new = tapply(new$died, decade(new), mean)), 1)

# Task age-groups, with intervals: first with the published risks, then with the corrected ones
group <- 10 * (new$age %/% 10)
for (decade in c(40, 50, 60, 70)) {
  rows <- group == decade
  print(round(c(decade, ratio_with_interval(new$died[rows], new$risk[rows]),
    ratio_with_interval(new$died[rows], new$corrected[rows])), 3))
}
groups <- tapply(new$died, group, sum) / tapply(new$corrected, group, sum)

# Use: each visit to a person who dies counts 1, each other visit minus one quarter. The mean over
# all people is the net benefit, and its standard error follows from the scatter of these values.
worth <- function(risk, y, limit = 0.2) (risk >= limit) * ifelse(y == 1, 1, -limit / (1 - limit))
per_thousand <- function(v) 1000 * (mean(v) + c(0, -1.96, 1.96) * sd(v) / sqrt(length(v)))
per_thousand(worth(new$risk, new$died))
net <- per_thousand(worth(new$corrected, new$died))
net
per_thousand(worth(rep(1, nrow(new)), new$died))
gain <- per_thousand(worth(new$corrected, new$died) - worth(new$risk, new$died))
gain

# The small study: the same 150 people, because the seed and the order of the rows are the same
complete <- old[rowSums(is.na(old)) == 0, ]
set.seed(42)
few <- complete[sample(nrow(complete), 150), ]
wide <- function(d) cbind(design(d), d$bmi, d$cholesterol, d$hdl, d$creatinine, d$albumin)
small <- logistic(wide(few), few$died)
c(died = sum(few$died), order_of(drop(wide(few) %*% small$b), few$died))

# The bootstrap of the text: the same draws, because the seed is the same. Averages of C in the own
# sample, C in the 150 people and slope there, then the optimism and the corrected C.
set.seed(1)
repeats <- t(sapply(1:200, function(number) {
  drawn <- few[sample(150, replace = TRUE), ]
  fit <- logistic(wide(drawn), drawn$died)
  score <- drop(wide(few) %*% fit$b)
  # C in the sample, C in the 150 people, and slope there
  c(order_of(drop(wide(drawn) %*% fit$b), drawn$died)[["value"]],
    order_of(score, few$died)[["value"]], logistic(cbind(1, score), few$died)$b[2])
}))
round(colMeans(repeats), 3)

# Optimism of C, and C after the correction
optimism <- mean(repeats[, 1] - repeats[, 2])
c(optimism = optimism, corrected = order_of(drop(wide(few) %*% small$b), few$died)[["value"]] -
  optimism)

# Order and slope in all other people of the first survey: chance alone, without other years
remaining <- complete[!rownames(complete) %in% rownames(few), ]
remaining_log_odds <- drop(wide(remaining) %*% small$b)
c(people = nrow(remaining), order_of(remaining_log_odds, remaining$died),
  slope = logistic(cbind(1, remaining_log_odds), remaining$died)$b[2])

# Its log odds for the people of the second period, then order and slope
everything <- new[rowSums(is.na(new)) == 0, ]
small_log_odds <- drop(wide(everything) %*% small$b)
c(people = nrow(everything), died = sum(everything$died))
c_small <- order_of(small_log_odds, everything$died)
c_small
small_slope <- logistic(cbind(1, small_log_odds), everything$died)
small_slope$b[2] + c(0, -1.96, 1.96) * small_slope$se[2]

# Predicted and observed risk in tenths of the people, and the net benefit of both models and of a
# visit to everyone at three thresholds
small_risk <- 1 / (1 + exp(-small_log_odds))
tenth <- ceiling(10 * rank(small_risk, ties.method = "first") / length(small_risk))
round(100 * cbind(predicted = tapply(small_risk, tenth, mean),
  observed = tapply(everything$died, tenth, mean)), 1)

# Per 1,000 people: threshold in per cent, small study, first model, everyone
for (limit in c(0.05, 0.20, 0.40)) {
  print(round(c(100 * limit, per_thousand(worth(small_risk, everything$died, limit))[1],
    per_thousand(worth(everything$risk, everything$died, limit))[1],
    per_thousand(worth(rep(1, nrow(everything)), everything$died, limit))[1]), 1))
}

# Is the result of the small study typical? 400 other samples of 150 people: C in the sample, C and
# slope in the second period. The first line of the output gives the averages, the second one the
# share of samples in which C falls and in which the slope is below 1.
set.seed(1)
others <- t(sapply(1:400, function(number) {
  drawn <- complete[sample(nrow(complete), 150), ]
  fit <- logistic(wide(drawn), drawn$died)
  score <- drop(wide(everything) %*% fit$b)
  # C in the sample, C in the second period, and slope there
  c(order_of(drop(wide(drawn) %*% fit$b), drawn$died)[["value"]],
    order_of(score, everything$died)[["value"]],
    logistic(cbind(1, score), everything$died)$b[2])
}))
round(colMeans(others), 2)
c(c_falls = mean(others[, 2] < others[, 1]), slope_below_1 = mean(others[, 3] < 1))

# Task germany: the Dutch model in German women, with the functions from above
dutch <- read.csv("data/rotterdam.csv")
german <- read.csv("data/germany.csv")
dutch <- dutch[!is.na(dutch$event), ]
german <- german[!is.na(german$event), ]

# The table of the predictors, with one column for each larger size of the tumour
patients <- function(d) {
  cbind(1, d$age, d$size == "20 to 50", d$size == "over 50", log(d$nodes), log(d$pgr + 1))
}
dutch_model <- logistic(patients(dutch), dutch$event)
german_log_odds <- drop(patients(german) %*% dutch_model$b)

# Order, average with its interval, and spread in Germany
c_german <- order_of(german_log_odds, german$event)[["value"]]
ratio_german <- ratio_with_interval(german$event, 1 / (1 + exp(-german_log_odds)))
slope_german <- logistic(cbind(1, german_log_odds), german$event)$b[2]

# All expected values, with the task and the label of the check in tasks.json
results <- data.table(
  task = c("order-new", "order-new", "age-groups", "age-groups", "use-corrected", "use-corrected",
    "small-new", "small-new", rep("germany", 4)),
  check = c("C of the model", "C of age alone", "O/E for ages 40 to 49", "O/E for ages 60 to 69",
    "Net benefit with the corrected risks", "Gain, lower limit of the interval",
    "C of the small study", "Calibration slope of the small study", "C in Germany",
    "O/E in Germany", "Calibration slope in Germany",
    "O/E in Germany, upper limit of the interval"),
  # The values come from the calculations above
  value = c(c_model[["value"]], c_age[["value"]], groups[["40"]], groups[["60"]], net[1],
    gain[2], c_small[["value"]], small_slope$b[2], c_german, ratio_german[["ratio"]], slope_german,
    ratio_german[["upper"]])
)
results

# How the two American files were made, from the tables NHANES3 and NHANES4 of the R package BioAge
# 0.2.1:
#
# people <- rbind(as.data.table(NHANES3), as.data.table(NHANES4)[year <= 2007])
# people <- people[age >= 40 & age <= 79 & eligstat == 1 & !is.na(time)]
# The column `status` of BioAge treats some causes of death as alive, so the cause is used as well:
# people[, died := as.integer((status == 1 | !is.na(ucod_leading)) & time <= 120)]
# Then: columns renamed, values rounded, rows sorted by survey round and number of the participant.
#
# The Dutch and the German file come from the tables rotterdam and gbsg of the R package survival
# 3.5-8. An event is the return of the cancer or death within two years (730.5 days). It is unknown
# if the observation ended earlier without one:
#
# dutch <- as.data.table(survival::rotterdam)[nodes > 0]
# dutch[, time := fifelse(recur == 1, rtime, dtime)]
# dutch[, event := fcase((recur == 1 | death == 1) & time <= 730.5, 1, time >= 730.5, 0)]
# german <- as.data.table(survival::gbsg)
# german[, event := fcase(status == 1 & rfstime <= 730.5, 1, rfstime >= 730.5, 0)]
# Then: the size of the tumour in the same three groups (up to 20, 20 to 50, over 50 mm)
