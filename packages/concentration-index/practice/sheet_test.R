# Runs the lines of the cheat sheet with the data of the practice

## ---- before ----
# Adults with a known income and a known answer, with the names of the cheat sheet
library(data.table)
people <- fread("data/nhanes.csv")
dt <- people[!is.na(income_ratio) & !is.na(smoker),
  .(outcome = smoker, income = income_ratio, weight = sample_weight, sex, stratum, cluster)]

## ---- after ----
# The same indices from the package rineq, which works with single persons. "CI" is the standard
# index, "CIg" the generalised, "CIc" the Erreygers and "CIw" the Wagstaff version.
library(rineq)
index <- function(type, outcome = dt$outcome, rows = TRUE, w = dt$weight) {
  ci(dt$income[rows], outcome[rows], weights = w[rows], type = type, method = "direct",
    rank_function = rank_gwt)$concentration_index
}

# Two results with intervals: C of everybody, and E of the men minus E of the women
both <- function(w) {
  men <- dt$sex == "male"
  c(C = index("CI", w = w), E = index("CIc", rows = men, w = w) - index("CIc", rows = !men, w = w))
}

# The jackknife step by step: without one sampled area, whose weight goes to the rest of the stratum
estimate <- both(dt$weight)
sampled <- unique(dt[, .(stratum, cluster)])
sampled[, number := .N, by = stratum]

# Sum of the squared changes over all sampled areas
variance <- 0
for (i in seq_len(nrow(sampled))) {
  # The rest of the stratum takes over the share of the area that is left out
  part <- dt$stratum == sampled$stratum[i]
  out <- part & dt$cluster == sampled$cluster[i]
  share <- sampled$number[i] / (sampled$number[i] - 1)
  w <- dt$weight * ifelse(out, 0, ifelse(part, share, 1))
  variance <- variance + (both(w) - estimate)^2 / share
}
reach <- qt(0.975, nrow(sampled) - uniqueN(sampled$stratum)) * sqrt(variance)

# The lines of the sheet once more, because it prints some results without a name
sheet <- indices(dt$weight, dt)
sheet_interval <- confint(withReplicates(areas, indices), df = degf(design))

# The values of the sheet next to those of the second way
results <- data.table(
  quantity = c(names(sheet), "C, lower limit", "C, upper limit", "E, men minus women",
    "E, men minus women, lower limit", "E, men minus women, upper limit"),
  # From the lines of the sheet
  value = c(sheet, sheet_interval["C", ], coef(sexes)["E"],
    confint(sexes, df = degf(design))["E", ]),
  # The same from rineq and the jackknife above
  expected = c(weighted.mean(dt$outcome, dt$weight), index("CIg"), index("CI"),
    index("CI", 1 - dt$outcome), index("CIc"), index("CIw"), estimate["C"] + c(-1, 1) * reach["C"],
    estimate["E"], estimate["E"] + c(-1, 1) * reach["E"])
)
