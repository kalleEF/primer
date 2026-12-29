# Expected values of the tasks, calculated in another way: matrices in base R. The standardised rate
# is a matrix product, and the limits of the SMR come from poisson.test().
library(data.table)
sweden <- as.data.frame(fread("data/sweden.csv"))
standards <- as.data.frame(fread("data/standards.csv"))
last <- sweden[sweden$year == 2019, ]

# One row per age, one column per sex
deaths <- tapply(last$deaths, list(last$age, last$sex), sum)
people <- tapply(last$population, list(last$age, last$sex), sum)
rates <- deaths / people

# Both standards as columns of shares, in the order of the ages
shares <- prop.table(as.matrix(standards[match(rownames(rates), standards$age), -1]), 2)

# Rows: standards. Columns: men and women. Per 100,000 people.
standardised <- 100000 * t(shares) %*% rates
crude <- 100000 * colSums(deaths) / colSums(people)

# SMR of men: poisson.test() compares the deaths with those that the rates of women would give
test <- poisson.test(sum(deaths[, "men"]), T = sum(people[, "men"] * rates[, "women"]))

# The guided part in the same way: 1969 and 2003, men and women together
both <- function(year) {
  one <- sweden[sweden$year == year, ]
  d <- tapply(one$deaths, one$age, sum)
  n <- tapply(one$population, one$age, sum)
  w <- shares[, "world_2026"]

  # Crude rate, standardised rate and its standard error, per 100,000
  100000 * c(crude = sum(d) / sum(n), standardised = sum(w * d / n), se = sqrt(sum(w^2 * d / n^2)))
}
rbind("1969" = both(1969), "2003" = both(2003))

# Lower limit of the ratio: the variance of a sum of independent Poisson numbers, with matrices
w <- shares[, "world_2026"]
variance <- 1e10 * colSums(w^2 * deaths / people^2)
relative <- variance / standardised["world_2026", names(variance)]^2
ratio <- standardised["world_2026", "men"] / standardised["world_2026", "women"]
lower <- exp(log(ratio) - 1.96 * sqrt(sum(relative)))

# All values in the order of the tasks
results <- data.table(
  task = c(rep("women-men", 4), rep("other-standard", 2), rep("smr-men", 3)),

  # Names of the checks, as in tasks.json
  check = c("Crude rate of women", "Standardised rate of women", "Ratio of men to women",
    "Lower limit of the ratio",
    "Standardised rate of men", "Ratio with the European standard",
    "SMR of men", "Lower limit", "Upper limit"),
  value = c(crude[["women"]], standardised["world_2026", "women"],
    ratio, lower,

    # The European standard, and the ratio of observed to expected deaths
    standardised["europe_2013", "men"],
    standardised["europe_2013", "men"] / standardised["europe_2013", "women"],
    test$estimate[[1]], test$conf.int[1], test$conf.int[2])
)
results
