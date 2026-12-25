# Solutions for the practice of the package "The concentration index".
# Each section replaces the task with the same name in practice.Rmd.

## ---- other-views ----
# Standard index of the non-smokers: the weights average to zero, so GC only changes its sign
C_nonsmokers <- -GC / (1 - mean_smoking)

# Erreygers index
E <- 4 * GC

# Wagstaff index: C divided by its largest possible size
W <- C / (1 - mean_smoking)
c(C_nonsmokers = C_nonsmokers, E = E, W = W)

## ---- women-and-men ----
# One row per income value for each sex
groups <- adults[, .(
  population = sum(sample_weight),
  smoking = sum(sample_weight * smoker) / sum(sample_weight)
), keyby = .(sex, income_ratio)]
groups[, share := population / sum(population), by = sex]

# Rank among people of the same sex: by = sex starts the count again for the men
groups[, rank := cumsum(share) - share / 2, by = sex]

# Mean and generalised index of each sex
by_sex <- groups[, .(mean = sum(share * smoking), GC = sum(share * smoking * (2 * rank - 1))),
  keyby = sex]

# Three views of the same inequality. `:=`() adds several columns at once. Its name consists of
# signs, so it needs the backticks.
by_sex[, `:=`(C = GC / mean, C_nonsmokers = -GC / (1 - mean), E = 4 * GC)]
by_sex

## ---- headline ----
# Women in both rounds, one row per income value and round
women <- adults[sex == "female", .(
  population = sum(sample_weight),
  smoking = sum(sample_weight * smoker) / sum(sample_weight)
), keyby = .(survey, income_ratio)]

# Share, rank, mean and generalised index within each round
women[, share := population / sum(population), by = survey]
women[, rank := cumsum(share) - share / 2, by = survey]
rounds <- women[, .(mean = sum(share * smoking),
  GC = sum(share * smoking * (2 * rank - 1))), keyby = survey]

# Three rows per round, one for each view: C, C of the non-smokers, and E
views <- rounds[, .(view = c("C", "C_nonsmokers", "E"),
  value = c(GC / mean, -GC / (1 - mean), 4 * GC)), keyby = survey]

# Within each view, value[1] is the first round and value[2] the second. The change in per cent
# is the new value divided by the old one, minus 1, times 100.
changes <- views[, .(percent = 100 * (value[2] / value[1] - 1),
  difference = value[2] - value[1]), keyby = view]

# Half the width of a 95 per cent interval: the critical value of the t distribution times the
# standard errors for C, C_nonsmokers and E. 62 sampled areas minus 29 strata leave 33 degrees
# of freedom.
changes[, margin := qt(0.975, df = 33) * c(0.0445, 0.0095, 0.0303)]
changes[, `:=`(lower = difference - margin, upper = difference + margin)]
views
changes
