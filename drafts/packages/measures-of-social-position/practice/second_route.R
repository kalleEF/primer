# Expected values of the tasks, calculated in another way: ranks by counting, and regressions with
# matrices (normal equations) in place of lm()
people <- read.csv("data/poland.csv", na.strings = "")
level <- c(primary = 1, vocational = 2, secondary = 3, tertiary = 4)
people$edu <- level[people$education]
people$occ <- ifelse(is.na(people$job), NA, ifelse(people$job == "elementary", 1,
  ifelse(people$job %in% c("managers", "professionals", "technicians"), 3, 2)))

# People aged 30 to 64 with all values
main <- people[people$age >= 30 & people$age <= 64, ]
main <- main[complete.cases(main[, c("edu", "occ", "income", "dissatisfied", "obese", "smokes")]), ]

# Rank: weight of all people below plus half of the weight of the own group, over the total
rank_by_counting <- function(x, w) {
  values <- sort(unique(x))
  below <- vapply(values, function(v) sum(w[x < v]) + sum(w[x == v]) / 2, 0)
  below[match(x, values)] / sum(w)
}

# The three ranks
main$re <- rank_by_counting(main$edu, main$weight)
main$ro <- rank_by_counting(main$occ, main$weight)
main$ri <- rank_by_counting(main$income, main$weight)
main$female <- as.numeric(main$sex == "female")

# Weighted least squares with the normal equations
wls <- function(d, y, columns) {
  x <- cbind(1, as.matrix(d[, columns]))
  solve(crossprod(x, x * d$weight), crossprod(x, d$weight * d[[y]]))[-1, 1]
}

# Smoking: all three ranks, age and sex
smoking <- -100 * wls(main, "smokes", c("re", "ro", "ri", "age", "female"))[1:3]

# Primary education by generation
age_group <- cut(people$age, c(19, 29, 64, Inf))
known <- !is.na(people$edu)
primary <- tapply((people$weight * (people$edu == 1))[known], age_group[known], sum) /
  tapply(people$weight[known], age_group[known], sum)

# Obesity by income in women and men
women <- -100 * wls(main[main$female == 1, ], "obese", c("ri", "age"))[1]
men <- -100 * wls(main[main$female == 0, ], "obese", c("ri", "age"))[1]

# All values in the order of the tasks
library(data.table)
results <- data.table(
  task = c(rep("smoking", 2), rep("generations", 2), rep("obesity", 2)),

  # Names of the checks, as in tasks.json
  check = c("Education in one model", "Income in one model", "Primary education, 30-64",
    "Primary education, 65+", "Gap among women", "Gap among men"),
  value = c(smoking[1], smoking[3], primary[2], primary[3], women, men)
)
results
