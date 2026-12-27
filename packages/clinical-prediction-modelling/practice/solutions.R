## ---- order-new ----
# C statistic of the model in the later period
c_model <- concordance(died ~ risk, data = new)$concordance

# C uses ranks only, so a single variable can be judged like a model: how well does age sort alone?
c_age <- concordance(died ~ age, data = new)$concordance
c(model = c_model, age = c_age)

## ---- age-groups ----
# Four age groups. cut() divides the ages after 49, 59 and 69 years.
new[, age_group := cut(age, breaks = c(39, 49, 59, 69, 79),
  labels = c("40-49", "50-59", "60-69", "70-79"))]

# Observed deaths, and expected ones as the sum of the corrected risks, in each group, and O/E
by_age <- new[, .(observed = sum(died), expected = sum(corrected)), keyby = age_group]
by_age[, ratio := observed / expected]
by_age

# The same with 95 per cent intervals, as in the step "Size"
new[, .(ratio = sum(died) / sum(corrected),
  lower = sum(died) / sum(corrected) * exp(-1.96 * sqrt((1 - mean(died)) / sum(died))),
  upper = sum(died) / sum(corrected) * exp(1.96 * sqrt((1 - mean(died)) / sum(died)))),
  keyby = age_group]

## ---- use-corrected ----
# Per 1,000 people: visits, and visits to people who died
visits_corrected <- 1000 * new[, mean(corrected >= threshold)]
needed_corrected <- 1000 * new[, mean(corrected >= threshold & died == 1)]

# Net benefit: unneeded visits are all visits minus the needed ones, and each counts with the odds
net_corrected <- needed_corrected - (visits_corrected - needed_corrected) * weight
net_corrected

# The gain for each person: what the corrected risks bring minus what the old ones bring. Then the
# 95 per cent interval of the average gain per 1,000 people, the lower limit first
gain <- new[, (corrected >= threshold) * (died - (1 - died) * weight)] - brings
gain_interval <- 1000 * (mean(gain) + c(-1.96, 1.96) * sd(gain) / sqrt(length(gain)))
gain_interval

## ---- small-new ----
# People of the later period without any missing value
everything <- na.omit(new)

# 1. Risks from small_model, as a new column. The model is not fitted again.
everything[, small_risk := predict(small_model, newdata = everything, type = "response")]

# 2. The C statistic of these risks
c_small <- concordance(died ~ small_risk, data = everything)$concordance

# 3. The calibration slope: logistic regression of the outcome on the log odds of the risks
small_spread <- glm(died ~ qlogis(small_risk), family = binomial, data = everything)
slope_small <- coef(small_spread)[[2]]

c(C = c_small, slope = slope_small)

# Their 95 per cent intervals
c_small + c(-1.96, 1.96) * sqrt(concordance(died ~ small_risk, data = everything)$var)
confint.default(small_spread)[2, ]

# Predicted and observed risk (per cent) in ten groups, from the lowest to the highest risks
everything[, small_tenth := cut(rank(small_risk), breaks = 10, labels = FALSE)]
everything[, .(predicted = 100 * mean(small_risk), observed = 100 * mean(died)),
  keyby = small_tenth][c(1, 10)]

# Net benefit per 1,000 people of both models and of a visit to everyone, for two thresholds
for (limit in c(0.20, 0.05)) {
  print(everything[, .(limit,
    small_model = 1000 * mean((small_risk >= limit) * (died - (1 - died) * limit / (1 - limit))),
    first_model = 1000 * mean((risk >= limit) * (died - (1 - died) * limit / (1 - limit))),
    everyone = 1000 * mean(died - (1 - died) * limit / (1 - limit)))])
}

## ---- germany ----
# One row per woman, and only women whose outcome is known
rotterdam <- fread("data/rotterdam.csv")[!is.na(event)]
germany <- fread("data/germany.csv")[!is.na(event)]

# 1. The model, developed in Rotterdam
rotterdam_model <- glm(event ~ age + size + log(nodes) + log(pgr + 1), family = binomial,
  data = rotterdam)

# 2. The risks of the German women. The model stays as it is.
germany[, risk := predict(rotterdam_model, newdata = germany, type = "response")]

# 3. Order, average and spread
c_test <- concordance(event ~ risk, data = germany)
c_germany <- c_test$concordance
ratio_germany <- germany[, sum(event) / sum(risk)]
spread_germany <- glm(event ~ qlogis(risk), family = binomial, data = germany)
slope_germany <- coef(spread_germany)[[2]]
c(C = c_germany, ratio = ratio_germany, slope = slope_germany)

# 4. The 95 per cent interval of O/E, as in the step "Size"
ratio_interval <- ratio_germany * exp(c(-1.96, 1.96) *
  germany[, sqrt((1 - mean(event)) / sum(event))])
ratio_interval

# 5. The intervals of C and of the slope, with the lines of "Order" and "Size"
c_germany + c(-1.96, 1.96) * sqrt(c_test$var)
confint.default(spread_germany)[2, ]

# C in the Dutch women, for comparison
concordance(rotterdam$event ~ fitted(rotterdam_model))$concordance

# Why the logarithm of the receptors? Share of Dutch women with an event, by receptors
rotterdam[, .(women = .N, event = mean(event)),
  keyby = .(receptors = cut(pgr, c(-1, 0, 100, 300, Inf)))]
