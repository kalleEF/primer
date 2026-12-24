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

# Three views of the same inequality
by_sex[, `:=`(C = GC / mean, C_nonsmokers = -GC / (1 - mean), E = 4 * GC)]
by_sex

## ---- headline ----
# Women in both rounds, one row per income value and round
women <- adults[sex == "female", .(
  population = sum(sample_weight),
  smoking = sum(sample_weight * smoker) / sum(sample_weight)
), keyby = .(survey, income_ratio)]

# Share, rank and both indices within each round
women[, share := population / sum(population), by = survey]
women[, rank := cumsum(share) - share / 2, by = survey]
by_round <- women[, .(mean = sum(share * smoking),
  GC = sum(share * smoking * (2 * rank - 1))), keyby = survey]
by_round[, `:=`(C = GC / mean, E = 4 * GC)]
by_round

# Change in per cent of the first value: new value divided by old value, minus 1, times 100
change <- by_round[, .(C = 100 * (C[2] / C[1] - 1), E = 100 * (E[2] / E[1] - 1))]
change

# Second round minus first round, then a 95 per cent interval.
# The design leaves 33 degrees of freedom: 62 sampled areas minus 29 strata.
difference <- by_round[, E[2] - E[1]]
difference + c(-1, 1) * qt(0.975, df = 33) * 0.030
