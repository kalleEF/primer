# Test of the R lines on the cheat sheet: dissatisfaction with health in Poland

## ---- before ----
library(data.table)

# The people and the key of the practice under the names that the lines expect
dt <- fread("data/jobs.csv")[, .(job, leads, kind = fifelse(kind == "own business", "own", kind),
  outcome = dissatisfied, weight)]
key <- fread("data/key.csv")

## ---- after ----
# The result of the lines, without the intervals
result <- both(dt)

# Second calculation: coefficients of a regression on the three classes, in base R
people <- as.data.frame(fread("data/jobs.csv"))
codes <- as.data.frame(fread("data/key.csv"))
simple <- codes$employee[match(people$job, codes$job)]
simple[people$job > 610 & people$job < 614] <- 5
people$group <- factor(findInterval(simple, c(1, 3, 7)))
at_work <- lm(dissatisfied ~ group, people, weights = weight, subset = kind != "none")
everybody <- lm(dissatisfied ~ group, people, weights = weight)

# The lines of the sheet against the second calculation, and one class with all information
results <- data.table(
  quantity = c("at work, intermediate", "at work, working", "all, intermediate", "all, working",
    "class of an employed carpenter", "class of a carpenter with 12 employees"),
  value = c(result, dt[job == 711 & position == "employee", class[1]],
    key[job == 711, large_firm]),
  expected = c(coef(at_work)[2:3], coef(everybody)[2:3], 8, 1)
)
results
