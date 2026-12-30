# Indices of socioeconomic status: the toy example in R
# Run it from top to bottom. A town with nine groups of people, and one index for all of them.
library(data.table)

# ---- 1. The cases -------------------------------------------------------------------------------
# edu, inc: by how many percentage points the outcome is more frequent one step lower in education
# or in income. close: how closely both parts go together, from 0 to 100 per cent.
cases <- data.table(
  case = c("default", "income only", "opposite", "closer together", "both, far apart",
    "wide apart at 4 points", "borrowed gradient", "not together at all", "always together"),
  edu = c(10, 0, 8, 10, 10, 10, 11, 5, 5),
  inc = c(0, 10, -8, 0, 10, -6, 0, 9, 9),
  close = c(40, 40, 40, 90, 20, 40, 70, 0, 100)
)

# ---- 2. Nine groups for each case ---------------------------------------------------------------
# CJ() makes all pairs of three levels of education and three of income (1 = lowest)
town <- cases[, CJ(education = 1:3, income = 1:3), by = cases]

# Share of the town in each group: a part is spread evenly over all nine, the rest has the same
# level in both parts
town[, people := (1 - close / 100) / 9 + fifelse(education == income, close / 300, 0)]

# Per cent with the outcome, and the points of the index
town[, outcome := 30 + edu * (2 - education) + inc * (2 - income)]
town[, index := education + income]

# ---- 3. Gradients -------------------------------------------------------------------------------
# Slope of a straight line times the standard deviation of the measure
gradient <- function(measure, outcome, people) {
  slope <- coef(lm(outcome ~ measure, weights = people))[[2]]
  slope * sqrt(sum(people * (measure - sum(people * measure))^2))
}

# suppressWarnings(): with the last case, some groups are empty, and lm() mentions a perfect fit
results <- suppressWarnings(town[, .(
  alongIndex = gradient(index, outcome, people),
  alongEducation = gradient(education, outcome, people),
  alongIncome = gradient(income, outcome, people),
  littleSchooling = outcome[education == 1 & income == 3],
  littleIncome = outcome[education == 3 & income == 1],
  opposite = 100 * sum(people[abs(education - income) == 2])
), by = case])
results

# ---- 4. All values in one table -----------------------------------------------------------------
# melt() turns the columns of results into rows
results <- melt(results, id.vars = "case", variable.name = "quantity", value.name = "value")
results
