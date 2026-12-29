# Expected values of the tasks, calculated in another way: base R, group means as coefficients of
# a regression without intercept, and limits from a jackknife over blocks of households
library(data.table)
people <- as.data.frame(fread("data/households.csv"))
known <- people[!is.na(people$income), ]
size <- known$adults + known$children

# Fifth of income per head: weight of all people with less, plus half of those with the same income
head <- round(known$income / size, 2)
at <- tapply(known$weight, head, sum)
values <- as.numeric(names(at))
place <- sapply(values, function(v) sum(at[values < v]) + at[values == v] / 2) / sum(at)
fifths <- findInterval(place, c(0, 0.2, 0.4, 0.6, 0.8))
known$fifth <- factor(fifths[match(head, values)])

# Lowest minus highest fifth in one age group, from a regression with one coefficient per fifth
gap_in <- function(d) {
  b <- coef(lm(dissatisfied ~ 0 + fifth, data = d, weights = d$weight))
  100 * unname(b[1] - b[5])
}
gap_young <- gap_in(known[known$age >= 25 & known$age <= 64, ])
gap_old <- gap_in(known[known$age >= 65, ])

# Weighted median of the modified scale: the median of a long row in which each person stands
# as often as the weight in thousandths says
needs <- 0.5 + 0.5 * known$adults + 0.3 * known$children
income <- round(known$income / needs, 2)
long <- rep(income, round(1000 * known$weight))
line <- 0.6 * sort(long)[ceiling(length(long) / 2)]

# People below the line: sums of weights from a cross table
below <- function(rows) {
  parts <- xtabs(known$weight[rows] ~ factor(income[rows] < line, levels = c(FALSE, TRUE)))
  100 * parts[[2]] / sum(parts)
}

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
se <- sqrt(99 / 100 * sum((without - mean(without))^2))
limits <- difference + c(-1.96, 1.96) * se

# All values in the order of the tasks
results <- data.table(
  task = rep(c("by-age", "risk", "missing"), c(2, 4, 4)),

  # Names of the checks, as in tasks.json
  check = c("Gap from 25 to 64", "Gap from 65 on", "Line in zloty", "All below the line",
    "Children below the line", "People aged 65 or older below the line",
    "People without a stated income", "Difference in dissatisfaction",
    "Lower limit of the difference", "Upper limit of the difference"),
  value = c(gap_young, gap_old, line, below(TRUE), below(known$age < 14),
    below(known$age >= 65), share, difference, limits)
)
results
