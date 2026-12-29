## ---- women-men ----
# Men and women in 2019, with the shares of the world standard
last <- sweden[year == 2019][standards, on = "age"]
last[, share := world_2026 / sum(world_2026), by = sex]

# Crude and standardised rate per 100,000, one row per sex
by_sex <- last[, .(
  crude = 100000 * sum(deaths) / sum(population),
  standardised = 100000 * sum(share * deaths / population),
  se = 100000 * sqrt(sum(share^2 * deaths / population^2))
), keyby = sex]
by_sex

# Ratio of men to women with the same ages
ratio_men_women <- by_sex[sex == "men", standardised] / by_sex[sex == "women", standardised]
ratio_men_women

# Its lower and upper limit, on the log scale and back
relative_se <- by_sex[, sqrt(sum((se / standardised)^2))]
ratio_limits <- ratio_men_women * exp(c(-1.96, 1.96) * relative_se)
ratio_limits

## ---- other-standard ----
# The same table with the shares of the European standard
last <- sweden[year == 2019][standards, on = "age"]
last[, share := europe_2013 / sum(europe_2013), by = sex]

# Standardised rates per 100,000, and the ratio of men to women
european <- last[, .(standardised = 100000 * sum(share * deaths / population)), keyby = sex]
european
ratio_european <- european[sex == "men", standardised] / european[sex == "women", standardised]
ratio_european

## ---- smr-men ----
# Death rates of women at each age, joined to the men
women_rates <- sweden[year == 2019 & sex == "women", .(age, women_rate = deaths / population)]
men <- sweden[year == 2019 & sex == "men"][women_rates, on = "age"]

# Observed deaths, and the deaths that the rates of women would give
men_observed <- men[, sum(deaths)]
men_expected <- men[, sum(population * women_rate)]

# SMR with the limits of the observed number divided by the expected one
limits <- c(qchisq(0.025, 2 * men_observed), qchisq(0.975, 2 * (men_observed + 1))) / 2
smr_men <- c(men_observed, limits) / men_expected
smr_men
