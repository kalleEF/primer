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
  weight_sum = sum(sample_weight),
  smoking = sum(sample_weight * smoker) / sum(sample_weight)
), keyby = .(sex, income_ratio)]
groups[, share := weight_sum / sum(weight_sum), by = sex]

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
# The second round minus the first, among women. The function has the same form as above. Its last
# line returns the result.
second_minus_first <- function(w, data) {
  first <- data$sex == "female" & data$survey == "2009-2010"
  second <- data$sex == "female" & data$survey == "2011-2012"
  index(w[second], data[second, ]) - index(w[first], data[first, ])
}

# The change with its 95 per cent interval
change <- withReplicates(replicates, second_minus_first)
change_interval <- confint(change, df = degf(design))
cbind(change = coef(change), change_interval)

# The three views in the first round, with the full weights
women_first <- adults[sex == "female" & survey == "2009-2010"]
first_round <- index(women_first$sample_weight, women_first)
first_round

# The change in per cent of the first round. R calculates with all three views at once.
percent <- 100 * coef(change) / first_round
percent

## ---- two-countries ----
# Nine countries, one row per country and income fifth
health <- fread("data/eurostat_income.csv")

# The rank of each fifth is the middle of its stretch: 0.1, 0.3, 0.5, 0.7 and 0.9
health[, rank := (fifth - 0.5) / 5]

# One row per country: the mean, and the generalised index in percentage points
countries <- health[, .(
  mean = mean(bad_health),
  GC = mean(bad_health * (2 * rank - 1)),
  total = total[1]
), by = country]

# Three views. The outcome is in per cent, so all others make up 100 minus the mean, and E divides
# by the width 100.
countries[, C := GC / mean]
countries[, C_others := -GC / (100 - mean)]
countries[, E := 4 * GC / 100]

countries[country %in% c("Germany", "Netherlands")]
