## ---- women ----
# Both parts in percentage points, 2015 minus 2000, with averages as weights
women_composition <- 100 *
  women_wide[, sum((share_2015 - share_2000) * (rate_2015 + rate_2000) / 2)]
women_rates <- 100 *
  women_wide[, sum((rate_2015 - rate_2000) * (share_2015 + share_2000) / 2)]
c(composition = women_composition, rates = women_rates)

## ---- women-weights ----
# The composition part with the rates of 2000 and with those of 2015
with_2000 <- 100 * women_wide[, sum((share_2015 - share_2000) * rate_2000)]
with_2015 <- 100 * women_wide[, sum((share_2015 - share_2000) * rate_2015)]
c(with_2000 = with_2000, with_2015 = with_2015)

## ---- village ----
# Shares and rates by place and education in 2015, with short names for the places
places <- poland[year == 2015 & place %in% c("village", "large city"), .(
  people = sum(weight),
  rate = sum(weight * smokes) / sum(weight)
), keyby = .(place = fifelse(place == "village", "village", "city"), education)]
places[, share := people / sum(people), by = place]
places_wide <- dcast(places, education ~ place, value.var = c("share", "rate"))
places_wide

# Village minus large city, in percentage points
village_composition <- 100 *
  places_wide[, sum((share_village - share_city) * (rate_village + rate_city) / 2)]
village_rates <- 100 *
  places_wide[, sum((rate_village - rate_city) * (share_village + share_city) / 2)]
c(composition = village_composition, rates = village_rates)

# split_gap() takes the second minus the first population, so the villages are the second one
both_places <- poland[year == 2015 & place %in% c("village", "large city"), .(
  population = fifelse(place == "village", "second", "first"), education, smokes, weight)]
split_gap(both_places)

# Limits of the whole gap from 200 new samples
set.seed(1)
village_draws <- replicate(200, split_gap(
  both_places[, .SD[sample(.N, replace = TRUE)], by = population]))
village_limits <- quantile(village_draws["total", ], probs = c(0.025, 0.975))
village_limits
