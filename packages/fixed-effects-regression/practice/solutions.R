## ---- two-years ----
# One row per state: the value in 1988 minus the value in 1982
changes <- roads[, .(
  tax = beer_tax[year == 1988] - beer_tax[year == 1982],
  rate = rate[year == 1988] - rate[year == 1982]
), by = state]

# A line through the 48 changes. Its intercept takes up what changed in all states.
line <- lm(rate ~ tax, data = changes)
slope <- coef(line)[["tax"]]
slope

## ---- realistic-change ----
# A typical change of the tax within a state: the deviations from the mean of the state
typical <- sd(roads$tax_within)

# Change in deaths per 10,000 residents that goes along with it
effect <- coef(both)[["beer_tax"]] * typical
effect

# 5 million residents are 500 times 10,000
deaths_in_state <- effect * 500
deaths_in_state

## ---- economy ----
# Both variables change over time within the states, so they belong in front of the bar
economy <- feols(rate ~ beer_tax + unemployment + log(income) | state + year, data = roads,
  cluster = ~state)
economy
confint(economy)

# Slope of the tax
tax_slope <- coef(economy)[["beer_tax"]]

## ---- both-comparisons ----
# One slope for the deviation from the mean of the state, one for this mean
split_model <- feols(rate ~ tax_within + tax_mean, data = roads, cluster = ~state)
split_model

# The first number of coef() is the intercept, the slopes follow in your order
within_slope <- coef(split_model)[[2]]
between_slope <- coef(split_model)[[3]]
