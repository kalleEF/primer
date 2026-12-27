# Second route: calculates every expected value of tasks.json, and most of the numbers that the
# text quotes, with base R and matrices. It uses no data.table until the last step and shares no
# code with the solutions. The step for eastern Germany stands here twice: as a calculation with
# matrices, and as four lines of data.table for your copy of the practice.

# The same file, read with base R
d <- read.csv("data/districts.csv", colClasses = c(district = "character"), encoding = "UTF-8")
n <- nrow(d)

# ---- The own index as a matrix calculation -------------------------------------------------------

# Nine indicators, each with a high value for more deprivation
indicators <- cbind(
  -d$degree, d$no_training, d$no_certificate,
  d$unemployment, -d$employment, -log(d$earnings),
  -log(d$income_tax), -log(d$household_income), d$debt
)

# Three domains: mean z-score of three columns, then from 0 to 1
z <- scale(indicators)
means <- cbind(rowMeans(z[, 1:3]), rowMeans(z[, 4:6]), rowMeans(z[, 7:9]))

# sweep() subtracts the lowest value of each domain and divides by the distance to the highest
low <- apply(means, 2, min)
high <- apply(means, 2, max)
domains <- sweep(sweep(means, 2, low), 2, high - low, "/")

# Fifths of the districts by sorting: the first 80 are the least deprived ones
fifth_equal <- fifth_twice <- integer(n)
fifth_equal[order(domains %*% c(1, 1, 1))] <- rep(1:5, each = n / 5)
fifth_twice[order(domains %*% c(1, 1, 2))] <- rep(1:5, each = n / 5)
changed <- n - sum(diag(table(fifth_equal, fifth_twice)))

# With the double weight: districts that move up and down, and that leave and enter the last fifth
c(up = sum(fifth_twice > fifth_equal), down = sum(fifth_twice < fifth_equal),
  leave = sum(fifth_equal == 5 & fifth_twice < 5),
  enter = sum(fifth_equal < 5 & fifth_twice == 5))

# ---- Numbers that the text quotes ----------------------------------------------------------------

# The published index and the own one: correlation, same fifth, mean change of the rank in the east
own <- as.vector(domains %*% c(1, 1, 1))
east <- as.integer(d$district) >= 11000
quoted <- c(
  correlation = cor(own, d$gisd_score),
  same_fifth = sum(fifth_equal == d$gisd_fifth),
  change_east = mean((rank(d$gisd_score) - rank(own))[east]),
  change_west = mean((rank(d$gisd_score) - rank(own))[!east])
)

# The own index once more, with the mean difference in vocational training added to the east
with_step <- indicators
with_step[east, 2] <- with_step[east, 2] + mean(d$no_training[!east]) - mean(d$no_training[east])

# The same steps as above: z-scores, domains, 0 to 1, fifths
z2 <- scale(with_step)
means2 <- cbind(rowMeans(z2[, 1:3]), rowMeans(z2[, 4:6]), rowMeans(z2[, 7:9]))
low2 <- apply(means2, 2, min)
high2 <- apply(means2, 2, max)
domains2 <- sweep(sweep(means2, 2, low2), 2, high2 - low2, "/")

# How many districts now lie in the same fifth as in the published index
fifth_step <- integer(n)
fifth_step[order(rowSums(domains2))] <- rep(1:5, each = n / 5)
quoted <- c(quoted, same_fifth_with_step = sum(fifth_step == d$gisd_fifth))

# The same step with data.table, for your copy of the practice. Delete the signs # and put the four
# lines behind the step `align`. Then run the steps from `scale` to `compare` again.
# aligned[, east := as.integer(district) >= 11000]
# difference <- aligned[, mean(no_training[!east]) - mean(no_training[east])]
# aligned[east == TRUE, no_training := no_training + difference]
# aligned[, east := NULL]

# Weights from the data in all three domains: the first principal component is the first
# eigenvector of the correlation matrix. Its sign is free, so a positive sum fixes it.
weights <- sapply(list(1:3, 4:6, 7:9), function(columns) {
  first <- eigen(cor(indicators[, columns]))$vectors[, 1]
  first * sign(sum(first))
})
weighted <- sapply(1:3, function(k) z[, 3 * k - 2:0] %*% weights[, k])
low3 <- apply(weighted, 2, min)
high3 <- apply(weighted, 2, max)
domains3 <- sweep(sweep(weighted, 2, low3), 2, high3 - low3, "/")

# Districts that change their fifth against equal weights, and the weight of missing training
fifth_weighted <- integer(n)
fifth_weighted[order(rowSums(domains3))] <- rep(1:5, each = n / 5)
quoted <- c(quoted, changed_with_weights = sum(fifth_weighted != fifth_equal),
  weight_no_training = weights[2, 1])
quoted

# ---- Another scale -------------------------------------------------------------------------------

# rank() turns each column into ranks, and the steps after it are those of the matrix above
ranks <- apply(indicators, 2, rank)
means4 <- cbind(rowMeans(ranks[, 1:3]), rowMeans(ranks[, 4:6]), rowMeans(ranks[, 7:9]))
low4 <- apply(means4, 2, min)
high4 <- apply(means4, 2, max)
domains4 <- sweep(sweep(means4, 2, low4), 2, high4 - low4, "/")

# Districts outside the diagonal of the table have changed their fifth
fifth_ranks <- integer(n)
fifth_ranks[order(rowSums(domains4))] <- rep(1:5, each = n / 5)
moved <- n - sum(diag(table(fifth_equal, fifth_ranks)))

# Frankfurt: its position with both scales, and its two extreme indicators
frankfurt <- d$district == "06412"
c(with_z = rank(own)[frankfurt], with_ranks = rank(rowSums(domains4))[frankfurt],
  z_degree = z[frankfurt, 1], z_earnings = z[frankfurt, 6],
  rank_degree = ranks[frankfurt, 1], rank_earnings = ranks[frankfurt, 6])

# ---- People and trend ----------------------------------------------------------------------------

# Unemployed people of the most deprived fifth among all, counted district by district
most <- d$gisd_fifth == 5
share_unemployed <- sum(d$unemployed[most]) / sum(d$unemployed)

# Shares of the most and the least deprived fifth in the population and among the unemployed people
least <- d$gisd_fifth == 1
c(population_most = sum(d$population[most]), population_least = sum(d$population[least])) /
  sum(d$population)
sum(d$unemployed[least]) / sum(d$unemployed)

# The rate as the mean of the districts' rates, weighted with the residents of working age
rate <- weighted.mean(d$unemployment[most], d$working_age[most])

# Districts with a higher score than in 2005, and the spread of unemployment in both years
c(rose = n - sum(d$gisd_score <= d$gisd_score_2005),
  spread_2005 = sqrt(var(d$unemployment_2005)), spread_2022 = sqrt(var(d$unemployment)))

# ---- The gap in infections with its interval -----------------------------------------------------

# The outcome in the order of the districts above
x <- read.csv("data/infections.csv", colClasses = c(district = "character"))
x <- x[match(d$district, x$district), ]

# The gap between two weighted means, and its standard error from the distances of the districts to
# the mean of their fifth: each district is one block
gap_of <- function(outcome) {
  outer <- d$gisd_fifth %in% c(1, 5)
  w <- d$population[outer]
  y <- outcome[outer]
  group <- d$gisd_fifth[outer]

  # Mean of each fifth, and the part of each district in the error of its mean
  total <- ave(w, group, FUN = sum)
  centre <- ave(w * y, group, FUN = sum) / total
  part <- w * (y - centre) / total

  # The factor for the number of blocks counts all 400 districts of the design, because the outer
  # fifths are a part of it. 160 districts and two means leave 158 degrees of freedom.
  standard_error <- sqrt(400 / 399 * sum(part^2))
  gap <- centre[group == 5][1] - centre[group == 1][1]
  c(gap = gap, lower = gap - qt(0.975, 158) * standard_error,
    upper = gap + qt(0.975, 158) * standard_error)
}

# Both waves, and the change of the gap
gap_spring <- gap_of(x$spring)
gap_winter <- gap_of(x$winter)
gap_change <- gap_of(x$spring - x$winter)
rbind(gap_spring, gap_winter, gap_change)

# How many districts does the interval need? A simulation: 80 districts in one group, a few in the
# other, no true gap, and the same scatter between districts in both. How often, in per cent, does
# the 95 per cent interval contain the true value?
contains_the_truth <- function(few, many = 80, tables = 4000) {
  set.seed(1)
  hits <- replicate(tables, {
    a <- rnorm(few)
    b <- rnorm(many)
    n <- few + many

    # Standard error as above, with equal weights
    error <- sqrt(n / (n - 1) * (sum((a - mean(a))^2) / few^2 + sum((b - mean(b))^2) / many^2))
    abs(mean(a) - mean(b)) <= qt(0.975, n - 2) * error
  })
  round(100 * mean(hits))
}
sapply(c(one = 1, two = 2, five = 5, ten = 10, twenty = 20), contains_the_truth)

# The same for the line, with the scores and the residents of real districts: outcomes without any
# relationship to the score, and how often the interval of the slope contains zero
line_contains_the_truth <- function(rows, tables = 4000) {
  set.seed(1)
  w <- d$population[rows]
  x <- d$gisd_score[rows] - sum(w * d$gisd_score[rows]) / sum(w)
  n <- length(x)

  # Weighted regression for each table of random outcomes
  hits <- replicate(tables, {
    y <- rnorm(n)
    slope <- sum(w * x * y) / sum(w * x^2)
    rest <- y - sum(w * y) / sum(w) - slope * x

    # A standard error that treats each district as one block
    error <- sqrt(n / (n - 1) * sum((w * x * rest)^2)) / sum(w * x^2)
    abs(slope) <= qt(0.975, n - 2) * error
  })
  round(100 * mean(hits))
}

# All districts, those of Bavaria, and those of Bavaria without the city of Munich (09162)
bavaria <- d$state == "Bavaria"
c(Germany = line_contains_the_truth(seq_len(nrow(d))),
  Bavaria = line_contains_the_truth(which(bavaria)),
  without_Munich = line_contains_the_truth(which(bavaria & d$district != "09162")))

# ---- Results -------------------------------------------------------------------------------------

library(data.table)
results <- data.table(
  # Two or three results of each task
  task = rep(c("double-income", "reach", "two-waves", "other-scale"), c(2, 2, 3, 2)),
  # The labels of the checks
  check = c(
    "Districts that change their fifth",
    "Income twice in Gelsenkirchen",
    "Share of the unemployed in fifth 5",
    "Rate in fifth 5",
    # The gaps in infections, then the index from ranks
    "Gap in winter", "Upper limit in winter", "Change of the gap",
    "Districts that change their fifth",
    "Sum of the domains in Gelsenkirchen"
  ),
  # The calculated values in the same order
  value = c(
    # Income counts twice, and the people in the most deprived fifth
    changed,
    sum(domains[d$district == "05513", ] * c(1, 1, 2)),
    share_unemployed, rate,
    # The gaps in infections, and the index from ranks
    gap_winter[["gap"]], gap_winter[["upper"]], gap_change[["gap"]],
    moved, sum(domains4[d$district == "05513", ])
  )
)
results

# How data/infections.csv was made. x is the file for the districts from the repository
# COVID-19_7-Tage-Inzidenz_in_Deutschland of the Robert Koch Institute, state of 18 December 2026:
#
# x[substr(Landkreis_id, 1, 2) == "11", Landkreis_id := "11000"]          the districts of Berlin
# upto <- function(day) x[Meldedatum == as.IDate(day), .(cases = sum(Faelle_gesamt),
#   residents = sum(Bevoelkerung)), keyby = Landkreis_id]
# wave <- function(before, last) {
#   1000 * (upto(last)$cases - upto(before)$cases) / upto("2022-05-29")$residents
# }
# winter <- wave("2020-09-27", "2021-02-28")
# spring <- wave("2021-12-26", "2022-05-29")
