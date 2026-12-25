# G-computation: the toy example in R
#
# This script repeats the calculations behind the interactive figure. It runs from top to bottom.
# Steps 1 to 3 show the method for the first town, with one row per person. Steps 4 to 8 calculate
# all cases of the figure at once, from tables with numbers of people.

library(data.table)

# ---- Step 1: one row per person ------------------------------------------------------------------

# The four groups of the town: health, visited (1) or not (0), and their risk of admission
groups <- data.table(
  health = c("good", "good", "poor", "poor"),
  visit = c(1, 0, 1, 0),
  people = c(120, 480, 280, 120),
  observed = c(0.05, 0.10, 0.35, 0.50)
)

# 1 for each person who was admitted, 0 for each of the others. rep() repeats both numbers as often
# as `times` says, for example 6 times 1 and 114 times 0 in the first group.
people <- groups[, .(admitted = rep(c(1, 0), times = round(c(people * observed,
  people * (1 - observed))))), by = .(health, visit)]

# The simple comparison: average risk of the visited and of the others
people[, .(people = .N, risk = mean(admitted)), keyby = visit]

# ---- Step 2: model, copy, predict ----------------------------------------------------------------

# A logistic model. The product term in visit * health gives each group its own effect.
fit <- glm(admitted ~ visit * health, family = binomial, data = people)

# The same 1,000 people twice. copy() keeps `people` unchanged.
everyone <- copy(people)[, visit := 1]
nobody <- copy(people)[, visit := 0]

# ---- Step 3: average and compare -----------------------------------------------------------------

# type = "response" returns risks. Without it, predict() returns log odds.
risk_everyone <- mean(predict(fit, newdata = everyone, type = "response"))
risk_nobody <- mean(predict(fit, newdata = nobody, type = "response"))
c(everyone = risk_everyone, nobody = risk_nobody, difference = risk_everyone - risk_nobody)

# ---- Step 4: the cases of the figure -------------------------------------------------------------

# One row per case. All numbers are per cent. Change them to try an example of your own.
# visit_good, visit_poor: share of the people in good and in poor health who are visited
# no_good, no_poor:       risk of admission without visits
# with_good, with_poor:   risk of admission with visits
# who:                    people over whom the predictions are averaged
# model:                  "own" takes the observed risk of each group, "shared" fits a logistic
#                         model without a product, so with one odds ratio for both groups, and
#                         "truth" takes the risks as they are, also where nobody was observed
cases <- data.table(
  case = c("default", "lots", "benefit in poor health, visited", "benefit in poor health, others",
           "one odds ratio", "empty cell", "truth behind the empty cell",
           "errors with medicines", "hidden effect", "same effect", "useless visits"),
  visit_good = c(20, 40, 20, 20, 20,  0,  0, 20, 50, 20, 20),
  visit_poor = c(70, 40, 70, 70, 70, 70, 70, 70, 75, 70, 70),
  no_good    = c(10, 10, 10, 10, 10, 10, 10, 50, 10, 10, 10),
  no_poor    = c(50, 50, 50, 50, 50, 50, 50, 90, 50, 50, 50),
  with_good  = c( 5,  5, 10, 10,  5, 10, 10, 10,  5,  5, 10),
  with_poor  = c(35, 35, 35, 35, 35, 35, 35, 50, 35, 45, 50),
  who   = c("all", "all", "visited", "others", "all", "all", "all", "all", "all", "all", "all"),
  model = c("own", "own", "own", "own", "shared", "shared", "truth", "own", "own", "own", "own")
)

# Four rows per case: good and poor health, each with and without visits. The town has 600 people
# in good and 400 in poor health. rbind() puts the four tables below each other.
cells <- rbind(
  cases[, .(case, health = "good", visit = 1, people = 600 * visit_good / 100,
    observed = with_good / 100)],
  cases[, .(case, health = "good", visit = 0, people = 600 * (1 - visit_good / 100),
    observed = no_good / 100)],
  cases[, .(case, health = "poor", visit = 1, people = 400 * visit_poor / 100,
    observed = with_poor / 100)],
  cases[, .(case, health = "poor", visit = 0, people = 400 * (1 - visit_poor / 100),
    observed = no_poor / 100)]
)
cells[case == "default"]

# ---- Step 5: the simple comparison ---------------------------------------------------------------

# Average risk of the visited and of the others, each group with its own mix of health. dcast()
# turns the table: one row per case, one column for each value of `visit`.
simple <- cells[, .(risk = 100 * sum(people * observed) / sum(people)), by = .(case, visit)]
simple <- dcast(simple, case ~ visit, value.var = "risk")

# setnames() gives the columns new names
setnames(simple, c("case", "crude_without", "crude_with"))
simple[, crude_diff := crude_with - crude_without]

# ---- Step 6: model and prediction ----------------------------------------------------------------

# Models "own" and "truth": the risk of each cell in the table is the prediction. Where nobody was
# observed, "own" has no prediction (NA), and the figure shows no data.
cells[, predicted := observed]
cells[people == 0 & case %in% cases[model == "own", case], predicted := NA]

# Model "shared": the table contains numbers of people, so the model gets the admitted and the
# others in each cell. quasibinomial gives the same estimates as binomial and accepts numbers of
# people that are not whole. In the case "empty cell", R predicts without any warning.
for (one_case in cases[model == "shared", case]) {
  town <- cells[case == one_case]
  fit <- glm(cbind(people * observed, people * (1 - observed)) ~ visit + health,
    family = quasibinomial, data = town[people > 0])
  # Predict all four cells, also a cell without people
  cells[case == one_case, predicted := predict(fit, newdata = town, type = "response")]
}

# ---- Step 7: average over the chosen people ------------------------------------------------------

# merge() adds the column `who` to each cell of a case. fcase() returns the value behind the first
# condition that is true. Both worlds use the same numbers, so their mix of health is the same.
cells <- merge(cells, cases[, .(case, who)], by = "case")
cells[, average_over := fcase(
  who == "all", sum(people),
  who == "visited", sum(people * visit),
  who == "others", sum(people * (1 - visit))
), by = .(case, health)]

# The average risk of each world, and the difference. Cells without weight are left out, so a
# missing prediction counts only where it is needed.
worlds <- cells[average_over > 0,
  .(risk = 100 * sum(average_over * predicted) / sum(average_over)), by = .(case, visit)]
worlds <- dcast(worlds, case ~ visit, value.var = "risk")
setnames(worlds, c("case", "risk_without", "risk_with"))
worlds[, diff := risk_with - risk_without]

# ---- Step 8: odds ratios and results -------------------------------------------------------------

# Odds are the risk divided by one minus the risk. First within each group of health
cells[, odds := predicted / (1 - predicted)]
ratios <- dcast(cells, case + health ~ visit, value.var = "odds")
setnames(ratios, c("0", "1"), c("odds_without", "odds_with"))
ratios <- dcast(ratios[, .(case, health, ratio = odds_with / odds_without)], case ~ health,
  value.var = "ratio")
setnames(ratios, c("case", "or_good", "or_poor"))

# Then for the averages of both worlds
worlds[, or_all := (risk_with / (100 - risk_with)) / (risk_without / (100 - risk_without))]

# One row per case with all numbers of the figure
wide <- merge(merge(simple, worlds, by = "case"), ratios, by = "case")
wide[cases$case, on = "case"]

# melt() turns the table back: one row per case and number
results <- melt(wide, id.vars = "case", variable.name = "quantity", variable.factor = FALSE)
