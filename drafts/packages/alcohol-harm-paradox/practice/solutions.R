## ---- women ----
# The four numbers for women
women <- spain[sex == "female"]

# The same lines as for men
women_table <- women[, .(
  people = .N,
  no_alcohol = 100 * mean(drinker != "current"),
  average = mean(grams),
  over_40 = 100 * mean(grams > 40),
  heavy_sessions = 100 * mean(binge)
), keyby = education]
women_table

# Difference in heavy sessions with its standard error
difference <- women_table[2, heavy_sessions] - women_table[1, heavy_sessions]
p <- women_table$heavy_sessions / 100
error <- 100 * sqrt(sum(p * (1 - p) / women_table$people))
limits <- difference + c(-1.96, 1.96) * error
c(difference, limits)

## ---- education ----
# Rates and shares for education
edu <- scotland[position == "education"]
edu[, rate := 1000 * events / person_years]
edu[, share := 100 * person_years / sum(person_years), by = group]
edu_both <- dcast(edu, drinking ~ group, value.var = c("share", "rate"))

# Ratios at each level, and the two gaps
ratios <- edu_both[, rate_lower / rate_higher]
gap_now <- edu_both[, sum(share_lower * rate_lower) - sum(share_higher * rate_higher)] / 100
gap_equal <- edu_both[, sum(share_higher * rate_lower) - sum(share_higher * rate_higher)] / 100
ratios
c(gap_now, gap_equal)

## ---- ratio ----
# Events and person-years of people who drink nothing, lower and higher group
none <- scotland[position == "education" & drinking == "none"][order(-group)]
ratio_none <- none[, (events[1] / person_years[1]) / (events[2] / person_years[2])]

# Standard error of the logarithm, and the interval on the scale of the ratio
error_log <- none[, sqrt(1 / events[1] + 1 / events[2])]
limits_none <- exp(log(ratio_none) + c(-1.96, 1.96) * error_log)
c(ratio_none, limits_none)

## ---- hidden ----
# Drinkers only, with an amount for each level
drinkers <- scotland[position == "education" & drinking != "none"]
drinkers[, units := c(light = 5, moderate = 14, heavy = 28, excessive = 60)[as.character(drinking)]]
drinkers[, low := as.integer(group == "lower")]

# A Poisson model for the rate: the offset turns events into events per year
model <- glm(events ~ units + low, family = poisson, data = drinkers,
  offset = log(person_years))
b <- coef(model)

# The rate doubles when the logarithm rises by log(2)
doubling <- log(2) / b[["units"]]

# Units that raise the logarithm as much as the lower group does
hidden <- b[["low"]] / b[["units"]]
c(doubling, hidden, exp(b[["low"]]))
