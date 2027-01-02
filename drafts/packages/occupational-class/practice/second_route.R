# Expected values of the tasks, calculated in another way: base R with matrices and regressions.
# Coefficients of a weighted regression on groups are differences between weighted means.
library(data.table)
jobs <- as.data.frame(fread("data/jobs.csv"))
key <- as.matrix(fread("data/key.csv"))

# Column of the key for each person
place <- with(jobs, ifelse(kind == "own business", ifelse(leads >= 10, 6, ifelse(leads >= 1, 5, 4)),
  ifelse(leads >= 3, 3, 2)))

# A cell of the matrix for each person: the row of the code and the column of the position
class_of <- function(code, column) key[cbind(match(code, key[, "job"]), column)]
work <- jobs$kind != "none"
jobs$class <- NA
jobs$class[work] <- class_of(jobs$job[work], place[work])

# Two digits: share of the weights of people with the same class
civil <- work & jobs$job >= 100
two <- class_of(10 * floor(jobs$job[civil] / 10), place[civil])
same_class <- 100 * sum(jobs$weight[civil][two == jobs$class[civil]]) / sum(jobs$weight[civil])

# Three classes: the coefficient of the workers against managers and professionals
jobs$three <- cut(jobs$class, c(0, 2, 6, 9), labels = c("managers", "intermediate", "workers"))
three_gap <- function(d) {
  coef(lm(100 * dissatisfied ~ three, d[d$kind != "none", ], weights = weight))[["threeworkers"]]
}

# Short rule for everybody: workers 1, managers 0, and the four age groups
simple <- key[match(jobs$job, key[, "job"]), "employee"]
simple[jobs$job %in% 611:613] <- 5
jobs$worker <- ifelse(simple >= 7, 1, ifelse(simple <= 2, 0, NA))
jobs$ages <- findInterval(jobs$age, c(25, 35, 45, 55))

# Gap at the same age: one coefficient for each age group, averaged with their shares in everybody
same_age <- function(d, people) {
  b <- coef(lm(100 * dissatisfied ~ 0 + factor(ages) + factor(ages):worker, d, weights = weight))
  sum(b[5:8] * tapply(people$weight, people$ages, sum)) / sum(people$weight)
}

# How much it grows from people at work to everybody
grows <- function(d) same_age(d, d) - same_age(d[d$kind != "none", ], d)
by_sex <- function(d) c(men = grows(d[d$sex == "male", ]), women = grows(d[d$sex == "female", ]))
both <- by_sex(jobs)

# Intervals in another way: a jackknife that leaves out one of 100 random blocks of households
set.seed(3)
ids <- unique(jobs$household)
block <- sample(rep(1:100, length.out = length(ids)))[match(jobs$household, ids)]
without <- sapply(1:100, function(k) {
  one <- jobs[block != k, ]
  c(three = three_gap(one), change = -diff(by_sex(one))[[1]])
})

# Standard errors of the jackknife, and 1.96 of them to each side
se <- apply(without, 1, function(x) sqrt(99 / 100 * sum((x - mean(x))^2)))
gap_three <- three_gap(jobs)
limits_three <- gap_three + c(-1.96, 1.96) * se[["three"]]
limits <- both[["men"]] - both[["women"]] + c(-1.96, 1.96) * se[["change"]]

# All values in the order of the tasks
results <- data.table(
  task = c("two-digits", rep("three-classes", 3), rep("men-women", 4)),

  # Names of the checks, as in tasks.json
  check = c("Same class with two digits", "Workers minus managers and professionals",
    "Lower limit of this gap", "Upper limit of this gap",
    "Growth of the gap among men", "Growth of the gap among women",
    "Lower limit, men minus women", "Upper limit, men minus women"),
  value = c(same_class, gap_three, limits_three, both, limits)
)
results
