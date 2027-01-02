## ---- exercise ----
# The outcome in per cent
adults[, sitting := 100 * inactive]

# Both models
first_e <- lme(sitting ~ 1, random = ~1 | stratum, data = adults)
second_e <- lme(sitting ~ sex + age_group + education + born, random = ~1 | stratum, data = adults)

# Variance between the strata in both, and the two numbers
b1 <- getVarCov(first_e)[1, 1]
b2 <- getVarCov(second_e)[1, 1]
vpc_e <- 100 * b1 / (b1 + sigma(first_e)^2)
pcv_e <- 100 * (b1 - b2) / b1
c(vpc_e, pcv_e)

## ---- smallest ----
# The pieces: people, observed share, sum of the positions, average of all strata, and variances
s <- strata[people == 21]
n <- s$people
observed <- s$observed
sum_s <- s$sum_2
average <- fixef(model_1)[[1]]

# First model: the pull goes to the average of all strata
weight_1 <- between_1 / (between_1 + within_1 / n)
by_1 <- average + weight_1 * (observed - average)

# Second model: the pull goes to the sum of the positions
weight_2 <- between_2 / (between_2 + within_2 / n)
by_2 <- sum_s + weight_2 * (observed - sum_s)
margin_s <- 1.96 * sqrt(between_2 * (1 - weight_2))
c(by_1, by_2, margin_s)

## ---- pair ----
# The second model with one pair of positions
model_pair <- lme(smoking ~ sex + age_group + education + born + age_group:education,
  random = ~1 | stratum, data = adults)
pcv_pair <- 100 * (between_1 - getVarCov(model_pair)[1, 1]) / between_1

# Share of smokers by age group and education, and two gaps: low minus high
by_age <- dcast(adults, age_group ~ education, value.var = "smoking", fun.aggregate = mean)
gap_young <- by_age[age_group == "25-39", low - high]
gap_old <- by_age[age_group == "65-79", low - high]
c(pcv_pair, gap_young, gap_old)

# The row of the product says how much the gap of the oldest differs from the one of the youngest
rows <- intervals(model_pair, which = "fixed")$fixed
change <- rows["age_group65-79:educationlow", ]
change

## ---- without-age ----
# Strata from three positions
adults[, stratum_3 := .GRP, keyby = .(sex, education, born)]

# Both models again, without age
first_3 <- lme(smoking ~ 1, random = ~1 | stratum_3, data = adults)
second_3 <- lme(smoking ~ sex + education + born, random = ~1 | stratum_3, data = adults)
b_first <- getVarCov(first_3)[1, 1]
b_second <- getVarCov(second_3)[1, 1]

# VPC and PCV
vpc_3 <- 100 * b_first / (b_first + sigma(first_3)^2)
pcv_3 <- 100 * (b_first - b_second) / b_first
c(vpc_3, pcv_3)
