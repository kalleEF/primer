## ---- double-income ----
# One row per district and one column per domain
wide <- dcast(domains, district ~ domain, value.var = "score")

# The sum with equal weights, and the sum in which income counts twice
wide[, equal := education + employment + income]
wide[, income_twice := education + employment + 2 * income]

# Fifths of both sums, 5 for the most deprived districts
wide[, fifth_equal := ceiling(5 * frank(equal) / .N)]
wide[, fifth_twice := ceiling(5 * frank(income_twice) / .N)]

# Number of districts whose fifth changes
changed <- wide[, sum(fifth_twice != fifth_equal)]
changed

## ---- reach ----
# People in each fifth of the districts, from the published index
reach <- districts[, .(
  districts = .N,
  population = sum(population),
  working_age = sum(working_age),
  unemployed = sum(unemployed)
), keyby = gisd_fifth]

# Share of the whole population, and share of all unemployed people
reach[, share_population := population / sum(population)]
reach[, share_unemployed := unemployed / sum(unemployed)]

# Unemployed people per 100 residents of working age
reach[, rate := 100 * unemployed / working_age]
reach

## ---- other-scale ----
# Plan: 1. In `long`, the rank of each value within its indicator. A high rank means deprivation.
#       2. The mean rank of each district in each domain, then from 0 to 1 within the domain.
#       3. A table `by_rank` with the columns district, total (sum of the domains) and fifth.
long[, rank_value := frank(value), by = indicator]
ranked <- long[, .(mean_rank = mean(rank_value)), by = .(district, domain)]

# Each domain from 0 for the least to 1 for the most deprived district
ranked[, score := (mean_rank - min(mean_rank)) / (max(mean_rank) - min(mean_rank)), by = domain]

# Sum of the domains and fifths of the districts, 5 for the most deprived
by_rank <- ranked[, .(total = sum(score)), by = district]
by_rank[, fifth := ceiling(5 * frank(total) / .N)]

#       4. The number of districts whose fifth differs from the one in `index`. In the join, fifth
#          is the column of by_rank and i.fifth the one of index.
moved <- by_rank[index, on = "district", sum(fifth != i.fifth)]
moved
