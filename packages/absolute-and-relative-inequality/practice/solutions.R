## ---- women ----
# Women in the two outer groups
women <- people[sex == "female" & education %in% c("low", "high") & !is.na(smokes_daily)]
women[, low := as.numeric(education == "low")]

# Shares per year, and both measures
gap_women <- women[, .(
  low = sum(weight * smokes_daily * low) / sum(weight * low),
  high = sum(weight * smokes_daily * (1 - low)) / sum(weight * (1 - low))
), keyby = year]
gap_women[, difference := low - high]
gap_women[, ratio := low / high]
gap_women

# Change of the ratio with its interval
design_women <- svydesign(ids = ~1, strata = ~year, weights = ~weight, data = women)
model_women <- svyglm(smokes_daily ~ low * factor(year), design = design_women,
  family = quasipoisson())
change_women <- exp(c(coef(model_women)[[4]], confint(model_women)[4, ]))
change_women

# Change of the difference in points, if both groups had the same ages in both years
design_women <- update(design_women, ages = cut(age, c(24, 34, 44, 54, 64)))
same_ages_women <- svystandardize(design_women, by = ~ages, over = ~low + year,
  population = svytable(~ages, design_women))
model_age <- svyglm(smokes_daily ~ low * factor(year), design = same_ages_women)
same_age_women <- 100 * c(coef(model_age)[[4]], confint(model_age)[4, ])
same_age_women

## ---- other-side ----
# Shares of men who do not smoke daily, one row per year
other_side <- gap[, .(year, low = 1 - low, high = 1 - high)]

# Both measures for this side of the outcome, low compared with high education
other_side[, difference := low - high]
other_side[, ratio := low / high]
other_side

## ---- exercise-gap ----
# People in the two outer groups with an answer
active <- people[education %in% c("low", "high") & !is.na(no_exercise)]
active[, low := as.numeric(education == "low")]

# Shares by sex and year, then both measures
exercise <- active[, .(
  low = sum(weight * no_exercise * low) / sum(weight * low),
  high = sum(weight * no_exercise * (1 - low)) / sum(weight * (1 - low))
), keyby = .(sex, year)]
exercise[, difference := low - high]
exercise[, ratio := low / high]
exercise

# Change of the difference among women: the product in a linear model
design_active <- svydesign(ids = ~1, strata = ~year, weights = ~weight, data = active)
model_exercise <- svyglm(no_exercise ~ low * factor(year),
  design = subset(design_active, sex == "female"))
change_exercise <- c(coef(model_exercise)[[4]], confint(model_exercise)[4, ])
change_exercise
