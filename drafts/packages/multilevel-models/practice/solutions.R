## ---- exercise ----
# The empty model for people who do no exercise
empty_i <- lme(inactive ~ 1, random = ~1 | place, data = adults)

# Both variances, and the share between places in per cent
variances_i <- c(between = getVarCov(empty_i)[1, 1], within = sigma(empty_i)^2)
between_i <- variances_i[["between"]]
icc_i <- 100 * between_i / sum(variances_i)
c(between_i, icc_i)

## ---- second-survey ----
# Averages of both surveys for all places with people in both
halves <- merge(
  adults[half == 1, .(people = .N, first = mean(distress)), keyby = place],
  adults[half == 2, .(second = mean(distress)), keyby = place]
)

# The empty model knows only the first survey
model_1 <- lme(distress ~ 1, random = ~1 | place, data = adults[half == 1])
v <- c(between = getVarCov(model_1)[1, 1], within = sigma(model_1)^2)
overall_1 <- fixef(model_1)[["(Intercept)"]]

# The guess: overall average plus the weight times the observed distance
halves[, weight := v[["between"]] / (v[["between"]] + v[["within"]] / people)]
halves[, guess := overall_1 + weight * (first - overall_1)]

# Places with 5 points or more in the first survey: how many, and their three averages
top <- halves[first >= 5,
  .(places = .N, first = mean(first), guess = mean(guess), second = mean(second))]
top

# The average squared distance from the second survey, over all places
halves[, .(raw = mean((first - second)^2), model = mean((guess - second)^2),
  overall = mean((overall_1 - second)^2))]

## ---- worth ----
# Average number of people per place
n <- nrow(adults) / uniqueN(adults$place)

# Intraclass correlation of inactive from the empty model
empty_model <- lme(inactive ~ 1, random = ~1 | place, data = adults)
between <- getVarCov(empty_model)[1, 1]
icc <- between / (between + sigma(empty_model)^2)

# Design effect, and the number of independent people
effect <- 1 + (n - 1) * icc
effective <- nrow(adults) / effect

# Standard error of village in both models
one_level <- lm(inactive ~ village + sex + age, data = adults)
two_levels <- lme(inactive ~ village + sex + age, random = ~1 | place, data = adults)
ratio <- sqrt(vcov(two_levels)["village", "village"] / vcov(one_level)["village", "village"])
c(effect, effective, ratio)

## ---- regions ----
# The model with fixed levels for the regions
with_regions <- lme(distress ~ village + sex + age + factor(region), random = ~1 | place,
  data = adults)

# Variance between neighbourhoods before and after, and the fall in per cent
before <- getVarCov(multilevel)[1, 1]
after <- getVarCov(with_regions)[1, 1]
fall <- 100 * (1 - after / before)

# Lower limit, estimate and upper limit for villages
village_r <- intervals(with_regions, which = "fixed")$fixed["village", ]
c(fall = fall, village_r)

# Share of people in villages and average distress for each region
adults[, .(people = .N, in_villages = mean(village), distress = mean(distress)),
  keyby = region][order(-in_villages)]
