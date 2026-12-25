# Who gets a call? Order, size and use of a prediction model for four groups of patients
# data.table keeps the numbers in tables. Its grammar is table[rows, columns, by].
library(data.table)

# ---- Step 1: your hospital, one row per group ----------------------------------------------------

# predicted: risk from the model. patients: number of patients in the group. readmitted: patients
# among them who came back.
groups <- data.table(
  predicted = c(0.05, 0.10, 0.25, 0.50),
  patients = c(400, 300, 200, 100),
  readmitted = c(10, 15, 25, 25)
)

# Everybody else was not readmitted. The sign := adds a column.
groups[, others := patients - readmitted]
groups

# ---- Step 2: order, the C statistic --------------------------------------------------------------

# rep() turns the groups into single patients: their predicted risks, repeated for each patient
risks_readmitted <- rep(groups$predicted, times = groups$readmitted)
risks_others <- rep(groups$predicted, times = groups$others)

# outer() compares each readmitted patient with each other patient. TRUE counts as 1, so the mean
# is a share. A tie counts one half.
higher <- outer(risks_readmitted, risks_others, ">")
equal <- outer(risks_readmitted, risks_others, "==")
mean(higher) + mean(equal) / 2

# ---- Step 3: size, average and spread ------------------------------------------------------------

# O/E: observed readmissions divided by the expected ones, the sum of all predicted risks
groups[, sum(readmitted) / sum(patients * predicted)]

# The slope: logistic regression of readmission on the log odds of the predicted risk. qlogis() turns
# a risk into log odds. With grouped data, glm() takes readmitted and others side by side.
groups[, log_odds := qlogis(predicted)]
spread <- glm(cbind(readmitted, others) ~ log_odds, family = binomial, data = groups)
coef(spread)[["log_odds"]]

# Its 95 per cent interval: 1.96 standard errors in both directions
confint.default(spread)["log_odds", ]

# ---- Step 4: a new intercept ---------------------------------------------------------------------

# offset() takes the log odds as they are, so only the intercept is estimated. It says how far all
# log odds have to move. plogis() turns log odds back into a risk.
average <- glm(cbind(readmitted, others) ~ 1 + offset(log_odds), family = binomial, data = groups)
groups[, updated := plogis(log_odds + coef(average)[["(Intercept)"]])]
groups[, .(predicted, updated, observed = readmitted / patients)]

# ---- Step 5: use, the net benefit ----------------------------------------------------------------

# Patients are called from a risk of 20 per cent. The odds of this threshold are the weight of an
# unneeded call.
threshold <- 0.20
weight <- threshold / (1 - threshold)
groups[predicted >= threshold, sum(readmitted) - sum(others) * weight]
groups[updated >= threshold, sum(readmitted) - sum(others) * weight]

# How sure is a gain? In the second experiment, the new intercept saves 200 calls. 30 of these
# patients come back and are lost (-1 each), 170 calls were unneeded (+0.25 each), and nothing
# changes for the other 800. The gain per 1,000 patients, with its 95 per cent interval:
change <- rep(c(-1, weight, 0), times = c(30, 170, 800))
1000 * (mean(change) + c(gain = 0, lower = -1.96, upper = 1.96) * sd(change) / sqrt(1000))

# ---- Step 6: all settings of the figure (optional) -----------------------------------------------

# You can stop here. The steps from here on repeat the calculation for all settings of the figure at
# once, to check its numbers.

# One row per setting. n1 to n4: patients with a predicted risk of 5, 10, 25 and 50 per cent.
# r1 to r4: readmitted patients among them. threshold in per cent. update: "none", "average" (new
# intercept) or "spread" (new intercept and slope).
settings <- data.table(
  case = c("default", "small-study", "small-study-spread", "another-hospital", "new-intercept",
    "ward", "messages", "own-hospital", "own-hospital-intercept", "own-hospital-spread",
    "order-without-size", "size-without-order", "break-even"),
  n1 = c(400, 400, 400, 400, 400,   0, 400, 400, 400, 400, 400, 400, 400),
  n2 = c(300, 300, 300, 300, 300,   0, 300, 300, 300, 300, 300, 300, 300),
  n3 = c(200, 200, 200, 200, 200, 500, 200, 200, 200, 200, 200, 200, 200),
  n4 = c(100, 100, 100, 100, 100, 500, 100, 100, 100, 100, 100, 100, 100),
  r1 = c( 20,  44,  44,  12,  12,   0,  20,  10,  10,  10,   0,  60,  20),
  r2 = c( 30,  39,  39,  18,  18,   0,  30,  15,  15,  15,   0,  45,  30),
  r3 = c( 50,  36,  36,  30,  30, 125,  50,  25,  25,  25,  10,  30,  50),
  r4 = c( 50,  31,  31,  30,  30, 250,  50,  25,  25,  25,  40,  15,  50),
  threshold = c(20, 20, 20, 20, 20, 20, 4, 20, 20, 20, 20, 20, 15),
  update = c("none", "none", "spread", "none", "average", "none", "none", "none", "average",
    "spread", "none", "none", "none")
)

# Four rows for each setting, one per group. rbind() puts the four tables below each other.
cells <- rbind(
  settings[, .(case, threshold, update, predicted = 0.05, patients = n1, readmitted = r1)],
  settings[, .(case, threshold, update, predicted = 0.10, patients = n2, readmitted = r2)],
  settings[, .(case, threshold, update, predicted = 0.25, patients = n3, readmitted = r3)],
  settings[, .(case, threshold, update, predicted = 0.50, patients = n4, readmitted = r4)]
)
cells[, others := patients - readmitted]
cells[, log_odds := qlogis(predicted)]

# The updates. A loop goes through the settings, because each one needs its own regression.
# `risk` is the predicted risk after the update.
cells[, risk := predicted]
for (one_case in settings[update == "average", case]) {
  shift <- glm(cbind(readmitted, others) ~ 1 + offset(log_odds), family = binomial,
    data = cells[case == one_case])
  cells[case == one_case, risk := plogis(log_odds + coef(shift)[["(Intercept)"]])]
}
for (one_case in settings[update == "spread", case]) {
  shift <- glm(cbind(readmitted, others) ~ log_odds, family = binomial,
    data = cells[case == one_case])
  cells[case == one_case, risk := fitted(shift)]
}

# ---- Step 7: order -------------------------------------------------------------------------------

# Every group of readmitted patients meets every group of others in the same setting. The number of
# pairs is the product of both numbers. merge() builds these combinations.
pairs <- merge(cells[, .(case, risk_readmitted = risk, readmitted)],
  cells[, .(case, risk_others = risk, others)], by = "case", allow.cartesian = TRUE)
pairs[, number := readmitted * others]

# fcase() returns the value behind the first condition that is true
pairs[, right := fcase(risk_readmitted > risk_others, 1, risk_readmitted == risk_others, 0.5,
  risk_readmitted < risk_others, 0)]
order_of_risks <- pairs[, .(c = sum(number * right) / sum(number)), by = case]

# ---- Step 8: size --------------------------------------------------------------------------------

# O/E, and the slope from one regression for each setting. The log odds belong to the updated risk.
size <- cells[, .(oe = sum(readmitted) / sum(patients * risk)), by = case]
for (one_case in settings$case) {
  line <- glm(cbind(readmitted, others) ~ qlogis(risk), family = binomial,
    data = cells[case == one_case & patients > 0])
  size[case == one_case, slope := coef(line)[[2]]]
}

# ---- Step 9: use ---------------------------------------------------------------------------------

# Everything counts per 1,000 patients. A patient is called if the risk reaches the threshold. The
# small number protects against rounding errors of the computer.
cells[, called := 100 * risk >= threshold - 1e-9]
use <- cells[, .(
  calls = 1000 * sum(patients[called]) / sum(patients),
  reached = 1000 * sum(readmitted[called]) / sum(patients),
  all_readmitted = 1000 * sum(readmitted) / sum(patients)
), by = .(case, threshold)]

# The odds of the threshold are the weight of an unneeded call
use[, odds := threshold / (100 - threshold)]
use[, net := reached - (calls - reached) * odds]
use[, everyone := all_readmitted - (1000 - all_readmitted) * odds]

# ---- Step 10: results ----------------------------------------------------------------------------

# One row per setting with all numbers of the figure
wide <- merge(merge(order_of_risks, size, by = "case"),
  use[, .(case, calls, reached, net, everyone)], by = "case")
wide[settings$case, on = "case"]

# melt() turns the table: one row per setting and number
results <- melt(wide, id.vars = "case", variable.name = "quantity", variable.factor = FALSE)
