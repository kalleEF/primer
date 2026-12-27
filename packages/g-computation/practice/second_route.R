# Second route: calculates every expected value of tasks.json in a different way, and all intervals.
#
# It uses matrices in base R. A linear model is solved with the normal equations, a logistic model
# step by step with Newton's method. The weighted effect comes from a weighted regression, and the
# intervals from 1,000 bootstrap samples.
# The end of this file shows how data/smokers.csv was made. data/munich.csv is the data set dust of
# the R package catdata: bronch became bronchitis, and smoke became smoker.
library(data.table)

# The same data, read with base R
people <- read.csv("data/smokers.csv", stringsAsFactors = TRUE)

# One column per term of the models, for all people. Column 1 is the constant.
confounders <- model.matrix(
  ~ cigarettes + I(cigarettes^2) + sex + race + age + I(age^2) + education + years_smoked +
    I(years_smoked^2) + exercise + activity + weight + I(weight^2),
  data = people
)

# Each column divided by its largest value. This changes no prediction and keeps numbers small.
confounders <- t(t(confounders) / apply(abs(confounders), 2, max))

# Coefficients of a logistic model with Newton's method: start at 0, then improve in 25 steps
logistic <- function(x, y) {
  b <- rep(0, ncol(x))
  for (step in 1:25) {
    p <- 1 / (1 + exp(-(x %*% b)[, 1]))
    b <- b + solve(crossprod(x, x * (p * (1 - p))), crossprod(x, y - p))
  }
  b[, 1]
}

# All results that the texts report, for the people in `rows`. The number of a person can occur
# several times there, as in a bootstrap sample.
estimates <- function(rows) {
  # Confounders, exposure and outcome of these people. `seen` marks a known outcome.
  z <- confounders[rows, ]
  a <- people$stopped[rows]
  y <- people$gain[rows]
  seen <- !is.na(y)
  cigarettes <- z[, "cigarettes"]
  age <- z[, "age"]

  # Linear model. The constant stands in z, so the exposure and its product come last.
  x <- cbind(z, a, a * cigarettes)
  b <- solve(crossprod(x[seen, ]), crossprod(x[seen, ], y[seen]))[, 1]
  k <- ncol(z)

  # In a linear model, the average of the predictions is the prediction for the average row
  base <- sum(colMeans(z) * b[1:k])
  effect <- b[k + 1] + b[k + 2] * mean(cigarettes)
  exposed <- b[k + 1] + b[k + 2] * mean(cigarettes[a == 1])
  unexposed <- b[k + 1] + b[k + 2] * mean(cigarettes[a == 0])

  # The same model without age and years of smoking
  short <- x[, !grepl("age|years_smoked", colnames(x))]
  h <- solve(crossprod(short[seen, ]), crossprod(short[seen, ], y[seen]))[, 1]
  s <- length(h)
  hidden <- h[s - 1] + h[s] * mean(cigarettes)

  # The model in which the effect also changes with age, in a curve
  curved <- cbind(x, a * age, a * age^2)
  v <- solve(crossprod(curved[seen, ]), crossprod(curved[seen, ], y[seen]))[, 1]
  each <- v[k + 1] + v[k + 2] * cigarettes + v[k + 3] * age + v[k + 4] * age^2
  over_64 <- people$age[rows] > 64

  # Logistic model for a gain of 10 kg or more. qlogis() and plogis() turn risks into log odds and
  # back.
  g <- logistic(cbind(z, a)[seen, ], as.numeric(y[seen] >= 10))
  line <- (z %*% g[1:k])[, 1]
  risk_1 <- mean(plogis(line + g[k + 1]))
  risk_0 <- mean(plogis(line))

  # Weighting: probability of the exposure, then a weighted regression with the exposure alone
  w <- logistic(z[seen, ], a[seen])
  chance <- plogis((z[seen, ] %*% w)[, 1])
  weight <- 1 / ifelse(a[seen] == 1, chance, 1 - chance)
  weighted <- lm.wfit(cbind(1, a[seen]), y[seen], weight)$coefficients[2]

  c(
    # Gain of weight in kg: the simple difference, both worlds and the effects
    simple = mean(y[a == 1 & seen]) - mean(y[a == 0 & seen]),
    stopped = base + effect, smoking = base, effect = effect,
    exposed = exposed, unexposed = unexposed, hidden = hidden,
    curved = mean(each), over_64 = mean(each[over_64]), up_to_64 = mean(each[!over_64]),
    age_gap = mean(each[!over_64]) - mean(each[over_64]),
    # A gain of 10 kg or more: both risks and the measures from them
    risk_stopped = risk_1, risk_smoking = risk_0, risk_difference = risk_1 - risk_0,
    risk_ratio = risk_1 / risk_0,
    odds_ratio = exp(qlogis(risk_1) - qlogis(risk_0)), odds_ratio_conditional = exp(g[k + 1]),
    weighting = weighted
  )
}
everybody <- seq_len(nrow(people))
estimate <- estimates(everybody)

# Bootstrap: the same calculation for 1,000 samples drawn with replacement
set.seed(2026)
draws <- replicate(1000, estimates(sample(everybody, replace = TRUE)))
standard_error <- apply(draws, 1, sd)

# Standard errors, and two kinds of 95 per cent intervals: with the standard error, and the middle
# 95 per cent of the repetitions. Risks, ratios and odds ratios are reported with the second kind.
uncertainty <- data.table(
  result = sub("\\..*", "", names(estimate)),
  estimate = estimate,
  standard_error = standard_error,
  # Estimate plus and minus 1.96 standard errors
  lower = estimate - 1.96 * standard_error,
  upper = estimate + 1.96 * standard_error,
  # The middle 95 per cent of the repetitions
  lower_middle = apply(draws, 1, quantile, 0.025),
  upper_middle = apply(draws, 1, quantile, 0.975)
)
uncertainty

# The factory in Munich: the same way with matrices. The last column of the table is the exposure.
workers <- read.csv("data/munich.csv")
munich <- function(rows) {
  # The model for the chosen rows
  one <- workers[rows, ]
  x <- cbind(1, one$dust, one$dust^2, one$years, one$years^2, one$smoker)
  b <- logistic(x, one$bronchitis)

  # Both worlds, the difference between them, and the difference from today
  base <- (x[, 1:5] %*% b[1:5])[, 1]
  nobody <- mean(plogis(base))
  everybody <- mean(plogis(base + b[6]))

  # Three comparisons: between both worlds, and between today and a world without smoking
  c(nobody = nobody, everybody = everybody, difference = everybody - nobody,
    avoided = mean(one$bronchitis) - nobody)
}
all_workers <- seq_len(nrow(workers))
factory <- munich(all_workers)

# The middle 95 per cent of 1,000 repetitions, and the avoided part of all cases
set.seed(2026)
factory_draws <- replicate(1000, munich(sample(all_workers, replace = TRUE)))
factory_interval <- apply(factory_draws, 1, quantile, c(0.025, 0.975))
rbind(estimate = factory, factory_interval)
factory[["avoided"]] / mean(workers$bronchitis)

# One row for each check of tasks.json
results <- data.table(
  task = rep(c("effect-exposed", "large-gain", "munich"), c(2, 2, 4)),
  check = c("Average for the clinic", "Average for the ministry", "Risk if everyone had stopped",
    "Odds ratio for the population", "Risk if nobody smoked", "Risk if everybody smoked",
    "Avoided, compared with today", "Avoided cases, lower limit of the interval"),
  # The first four values belong to the survey, the last four to the factory
  value = c(uncertainty[match(c("exposed", "unexposed", "risk_stopped", "odds_ratio"), result),
    estimate], factory[["nobody"]], factory[["everybody"]], factory[["avoided"]],
    factory_interval[1, "avoided"])
)
results

# How data/smokers.csv was made from the R package causaldata 0.1.4. To repeat it, copy these lines
# into a new script, remove the first # of each line, and compare.
#
#   library(data.table)
#   d <- as.data.table(as.data.frame(causaldata::nhefs))
#   file <- d[, .(
#     stopped = as.integer(qsmk),
#     sex = fifelse(as.character(sex) == "0", "male", "female"),
#     race = fifelse(as.character(race) == "0", "white", "black or other"),
#     age = as.integer(age),
#     education = c("up to 8th grade", "some high school", "high school", "some college",
#       "college degree")[as.integer(as.character(education))],
#     cigarettes = as.integer(smokeintensity),
#     years_smoked = as.integer(smokeyrs),
#     exercise = c("much", "moderate", "little or none")[as.integer(as.character(exercise)) + 1L],
#     activity = c("very active", "moderately active",
#       "inactive")[as.integer(as.character(active)) + 1L],
#     weight = as.numeric(wt71),
#     gain = round(as.numeric(wt82_71), 6)
#   )]
#   all.equal(file, fread("data/smokers.csv"), check.attributes = FALSE)
