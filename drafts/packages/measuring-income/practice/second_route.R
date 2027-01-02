# Expected values of the tasks, calculated in another way: base R, group means as coefficients of
# a regression without intercept, and limits from a jackknife over blocks of households
library(data.table)
people <- as.data.frame(fread("data/households.csv"))
known <- people[!is.na(people$income), ]

# Number of people in the household
size <- known$adults + known$children

# Fifth: weight of all people with less income, plus half of those with the same income
fifth_by_counting <- function(x) {
  at <- tapply(known$weight, x, sum)
  values <- as.numeric(names(at))
  place <- sapply(values, function(v) sum(at[values < v]) + at[values == v] / 2) / sum(at)

  # Number of the fifth for each person
  factor(findInterval(place, c(0, 0.2, 0.4, 0.6, 0.8))[match(x, values)])
}

# Lowest minus highest fifth from 65 on, from a regression with one coefficient per fifth
gap_old <- function(x) {
  known$fifth <- fifth_by_counting(x)
  rows <- known[known$age >= 65, ]

  # Each coefficient is the mean of one fifth
  b <- coef(lm(dissatisfied ~ 0 + fifth, data = rows, weights = rows$weight))
  100 * unname(b[1] - b[5])
}
gap_total <- gap_old(known$income)
gap_head <- gap_old(round(known$income / size, 2))

# Weighted median: the median of a long row in which each person stands as often as the weight
# in thousandths says
line_of <- function(x) {
  long <- rep(x, round(1000 * known$weight))
  0.6 * sort(long)[ceiling(length(long) / 2)]
}

# Equivalised income under two rules
modified <- round(known$income / (0.5 + 0.5 * known$adults + 0.3 * known$children), 2)
root <- round(known$income / sqrt(size), 2)

# People below the line: sums of weights from a cross table
below <- function(x, rows) {
  parts <- xtabs(known$weight[rows] ~ factor(x[rows] < line_of(x), levels = c(FALSE, TRUE)))
  100 * parts[[2]] / sum(parts)
}
alone <- known$age >= 65 & size == 1

# People without a stated income: share, and difference as a coefficient of a regression
people$no_income <- as.numeric(is.na(people$income))
share <- 100 * sum(people$weight * people$no_income) / sum(people$weight)
difference_of <- function(d) {
  100 * coef(lm(dissatisfied ~ no_income, data = d, weights = d$weight))[["no_income"]]
}
difference <- difference_of(people)

# Jackknife: leave out one of 100 random blocks of households at a time
set.seed(5)
homes <- unique(people$household)
block <- sample(rep(1:100, length.out = length(homes)))
without <- sapply(1:100, function(k) {
  difference_of(people[!people$household %in% homes[block == k], ])
})

# Standard error of the jackknife, and limits
se <- sqrt(99 / 100 * sum((without - mean(without))^2))
limits <- difference + c(-1.96, 1.96) * se

# All values in the order of the tasks
results <- data.table(
  task = rep(c("older", "risk", "missing"), c(2, 4, 4)),

  # Names of the checks, as in tasks.json
  check = c("Gap by total income", "Gap by income per head", "Line, modified scale",
    "Children, modified scale", "Aged 65 or older and alone, modified scale",
    "Aged 65 or older and alone, square root", "People without a stated income",
    "Difference in dissatisfaction", "Lower limit of the difference",
    "Upper limit of the difference"),

  # Values from the steps above
  value = c(gap_total, gap_head, line_of(modified), below(modified, known$age < 14),
    below(modified, alone), below(root, alone), share, difference, limits)
)
results
