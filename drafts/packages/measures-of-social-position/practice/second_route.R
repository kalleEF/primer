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

# People aged 30 to 64 without an occupation: weighted shares from sums
adults <- people[people$age >= 30 & people$age <= 64 & is.na(people$job), ]
share <- function(x) {
  known <- !is.na(x)
  100 * sum(adults$weight[known] * x[known]) / sum(adults$weight[known])
}
no_job <- c(share(adults$edu == 1), share(adults$dissatisfied))

# Obesity by education and by income at the same age and sex
by_education <- -100 * wls(main, "obese", c("re", "age", "female"))[1]
by_income <- -100 * wls(main, "obese", c("ri", "age", "female"))[1]

# Interval of the difference: weights that count how often a person is drawn, in place of new rows
set.seed(7)
draw <- function() {
  again <- main
  again$weight <- main$weight * tabulate(sample(nrow(main), replace = TRUE), nrow(main))
  again <- again[again$weight > 0, ]
  again$re <- rank_by_counting(again$edu, again$weight)
  again$ri <- rank_by_counting(again$income, again$weight)

  # Income minus education
  -100 * (wls(again, "obese", c("ri", "age", "female"))[1] -
    wls(again, "obese", c("re", "age", "female"))[1])
}
limits <- quantile(replicate(200, draw()), c(0.025, 0.975))

# All values in the order of the tasks
library(data.table)
results <- data.table(
  task = c(rep("smoking", 2), rep("left-out", 2), rep("obesity", 4)),

  # Names of the checks, as in tasks.json
  check = c("Education in one model", "Income in one model", "Primary education, no occupation",
    "Dissatisfied, no occupation", "Gap by education", "Gap by income", "Lower limit",
    "Upper limit"),
  value = c(smoking[1], smoking[3], no_job, by_education, by_income, limits)
)
results
