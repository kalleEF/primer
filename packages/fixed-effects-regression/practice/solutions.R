## ---- two-years ----
# One row per state: the value in 1988 minus the value in 1982
changes <- roads[, .(
  tax = beer_tax[year == 1988] - beer_tax[year == 1982],
  rate = rate[year == 1988] - rate[year == 1982]
), by = state]

# A line through the 48 changes. Its intercept takes up what changed in all states.
# coef() returns all coefficients, and [["tax"]] takes the single number with this name.
line <- lm(rate ~ tax, data = changes)
slope <- coef(line)[["tax"]]
slope
confint(line)

## ---- realistic-change ----
# A typical change of the tax, in dollars, after both sets of effects are taken out
typical <- sd(roads$tax_left)

# Change in deaths per 10,000 residents that goes along with it
effect <- coef(both)[["beer_tax"]] * typical
effect

# 5 million residents are 500 times 10,000
deaths_in_state <- effect * 500
deaths_in_state

# The interval of the slope, for the typical change
confint(both) * typical

# Road deaths per year in an average state of this size, for comparison
mean(roads$rate) * 500

## ---- economy ----
# The effects for states take out the area, the effects for years the national price of petrol.
# Unemployment and income change differently in each state, so they belong in front of the bar.
economy <- feols(rate ~ beer_tax + unemployment + log(income) | state + year, data = roads,
  cluster = ~state)
economy
confint(economy)

# Slope of the tax
tax_slope <- coef(economy)[["beer_tax"]]
tax_slope

# Why it is smaller: how unemployment and income went along with the tax. c() fits both models.
feols(c(unemployment, log(income)) ~ beer_tax | state + year, data = roads, cluster = ~state)

## ---- both-comparisons ----
# 1. The mean of unemployment in each state, as a new column
roads[, unemployment_mean := mean(unemployment), by = state]

# 2. The deviation from this mean, as a new column
roads[, unemployment_within := unemployment - unemployment_mean]

# 3. One slope for the deviation, one for the mean
split_model <- feols(rate ~ unemployment_within + unemployment_mean, data = roads,
  cluster = ~state)
split_model
confint(split_model)

# The first number of coef() is the intercept, the slopes follow in your order
within_slope <- coef(split_model)[[2]]
between_slope <- coef(split_model)[[3]]
c(within = within_slope, between = between_slope)

## ---- europe ----
# One row per country and year: unemployment in per cent, death_rate per 100,000 residents
europe <- fread("data/europe.csv")

# All rows, without fixed effects
simple_eu <- feols(death_rate ~ unemployment, data = europe, cluster = ~country)

# A fixed effect for each country: each one is compared with itself
country_eu <- feols(death_rate ~ unemployment | country, data = europe, cluster = ~country)

# Fixed effects for countries and years: what each year changed in all countries goes as well
two_way_eu <- feols(death_rate ~ unemployment | country + year, data = europe,
  cluster = ~country)
interval_eu <- confint(two_way_eu)

# The three slopes side by side, and the interval
c(simple = coef(simple_eu)[["unemployment"]], countries = coef(country_eu)[["unemployment"]],
  both = coef(two_way_eu)[["unemployment"]])
interval_eu

# Which countries carry the slope? What is left of unemployment after both sets of effects, and the
# share of each country in the sum of the squares
europe[, left := resid(feols(unemployment ~ 1 | country + year, data = europe))]
shares_eu <- europe[, .(squares = sum(left^2)), by = country]
shares_eu[, share := squares / sum(squares)]
shares_eu[order(-share)][1:3]

# The last model without Greece
coef(feols(death_rate ~ unemployment | country + year, data = europe[country != "Greece"]))
