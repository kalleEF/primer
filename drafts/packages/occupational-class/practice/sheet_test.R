# Test of the R lines on the cheat sheet: dissatisfaction with health in Poland

## ---- before ----
library(data.table)

# The people and the key of the practice under the names that the lines expect
dt <- fread("data/jobs.csv")[, .(job, leads, sex, age, weight, outcome = dissatisfied,
  kind = fifelse(kind == "own business", "own", kind), cluster = household)]
key <- fread("data/key.csv")

## ---- after ----
# The result of the lines, without the intervals
result <- gaps(dt)

# Second calculation: one coefficient for each cell in a regression, in base R
people <- as.data.frame(fread("data/jobs.csv"))
codes <- as.data.frame(fread("data/key.csv"))
simple <- codes$employee[match(people$job, codes$job)]
simple[people$job > 610 & people$job < 614] <- 5
people$worker <- ifelse(simple > 6, 1, ifelse(simple < 3, 0, NA))
people$cell <- interaction(people$sex, findInterval(people$age, c(25, 35, 45, 55)))

# Average of the eight coefficients with the shares of the cells among everybody
size <- tapply(people$weight, people$cell, sum)
second <- function(rows) {
  model <- lm(dissatisfied ~ 0 + cell + cell:worker, people[rows, ], weights = weight)
  100 * sum(coef(model)[9:16] * size) / sum(size)
}
at_work <- second(people$kind != "none")
everybody <- second(rep(TRUE, nrow(people)))

# The lines of the sheet against the second calculation, and two classes read from the key
results <- data.table(
  quantity = c("at work", "everybody", "difference", "class of an employed carpenter",
    "class of a carpenter with 12 employees"),
  value = c(result, dt[job == 711 & position == "employee", class[1]],
    key[job == 711, large_firm]),
  expected = c(at_work, everybody, everybody - at_work, 8, 1)
)
results
