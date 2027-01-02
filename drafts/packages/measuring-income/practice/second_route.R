# Expected values of the tasks, calculated in another way: base R, group means as coefficients of
# a regression without intercept, and limits from a jackknife over blocks of households
library(data.table)
people <- as.data.frame(fread("data/households.csv"))
known <- people[!is.na(people$income), ]

# Number of people in the household
size <- known$adults + known$children

# Fifth: weight of all people with less income, plus half of those with the same income
fifth_by_counting <- function(x, w = known$weight) {
  at <- tapply(w, x, sum)
  values <- as.numeric(names(at))
  place <- sapply(values, function(v) sum(at[values < v]) + at[values == v] / 2) / sum(at)

  # Number of the fifth for each person
  factor(findInterval(place, c(0, 0.2, 0.4, 0.6, 0.8))[match(x, values)])
}

# Lowest minus highest fifth from 65 on, from a regression with one coefficient per fifth
gap_old <- function(x, w = known$weight) {
  known$fifth <- fifth_by_counting(x, w)
  known$w <- w
  rows <- known[known$age >= 65 & w > 0, ]

  # Each coefficient is the mean of one fifth
  b <- coef(lm(dissatisfied ~ 0 + fifth, data = rows, weights = rows$w))
  100 * unname(b[1] - b[5])
}
gap_total <- gap_old(known$income)
gap_head <- gap_old(round(known$income / size, 2))

# New samples of households: weights that count how often a household is drawn
number <- match(known$household, unique(known$household))
new_weights <- function() {
  times <- tabulate(sample(max(number), replace = TRUE), max(number))
  known$weight * times[number]
}

# Limits of the difference between both gaps
set.seed(4)
older <- quantile(replicate(150, {
  w <- new_weights()
  gap_old(round(known$income / size, 2), w) - gap_old(known$income, w)
}), c(0.025, 0.975))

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

# Lower limit for the people who live alone: the median from a table of summed weights
set.seed(5)
risk_lower <- quantile(replicate(150, {
  w <- new_weights()
  at <- cumsum(tapply(w, modified, sum)) / sum(w)
  line <- 0.6 * as.numeric(names(at))[which(at >= 0.5)[1]]

  # Weight below the line among these people
  100 * sum(w[alone & modified < line]) / sum(w[alone])
}), 0.025)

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
  task = rep(c("older", "risk", "missing"), c(4, 4, 4)),

  # Names of the checks, as in tasks.json
  check = c("Gap by total income", "Gap by income per head", "Lower limit of the difference",
    "Upper limit of the difference", "Line, modified scale", "Children, modified scale",
    "Aged 65 or older and alone, square root", "Aged 65 or older and alone, lower limit",
    "People without a stated income", "Difference in dissatisfaction",
    "Lower limit of the difference", "Upper limit of the difference"),

  # Values from the steps above
  value = c(gap_total, gap_head, older, line_of(modified), below(modified, known$age < 14),
    below(root, alone), risk_lower, share, difference, limits)
)
results
