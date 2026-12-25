# Allostatic load: the toy example in R
#
# This script repeats the calculations behind the interactive figure. It runs from top to bottom.
# Change the numbers in step 1 to try an example of your own.

library(data.table)

# ---- Step 1: enter the data ----------------------------------------------------------------------

# Eight invented adults with five biomarkers: C-reactive protein (mg/L), resting pulse (per minute),
# HDL cholesterol (mg/dL), waist divided by height, and HbA1c (per cent). Eva's values change from
# case to case, so she comes in the next table.
adults <- data.table(
  name   = c("Ana", "Ben", "Carla", "Dan", "Finn", "Greta", "Hugo"),
  income = c("low", "low", "low", "low", "high", "high", "high"),
  crp    = c( 6.2,  2.1,  4.8,  0.9,  2.6,  0.5,  3.4),
  heart  = c(  82,   94,   76,   71,   73,   62,   88),
  hdl    = c(  38,   36,   47,   52,   44,   74,   42),
  waist  = c(0.66, 0.57, 0.63, 0.52, 0.61, 0.46, 0.58),
  hba1c  = c( 5.9,  5.6,  7.1,  5.4,  6.8,  5.1,  5.7)
)

# The cases of the figure with Eva's values. better: everyone's values improve by this per cent.
# treated: Finn takes a medicine for diabetes. count: treated people count as high risk.
cases <- data.table(
  case    = c("default", "one year", "two years", "inflammation", "ten years later", "limits",
              "treated", "treated and counted", "pulse", "two limits", "just inside"),
  crp     = c( 1.4,  1.4,  1.4,  5.5,  1.4,  1.4,  1.4,  1.4,  1.4,  4.0,  2.9),
  heart   = c(  68,   68,   68,   68,   68,   68,   68,   68,   95,   68,   89),
  hdl     = c(  61,   61,   61,   61,   61,   61,   61,   61,   61,   61,   40),
  waist   = c(0.49, 0.49, 0.49, 0.49, 0.49, 0.49, 0.49, 0.49, 0.49, 0.61, 0.59),
  hba1c   = c( 5.3,  6.5, 11.0,  5.3,  5.3,  5.3,  5.3,  5.3,  5.3,  5.3,  6.4),
  better  = c(   0,    0,    0,    0,   10,    0,    0,    0,    0,    0,    0),
  treated = c(   0,    0,    0,    0,    0,    0,    1,    1,    0,    0,    0),
  count   = c(   0,    0,    0,    0,    0,    0,    0,    1,    0,    0,    0)
)

# Clinical limits. HDL is the only biomarker with a low value as the risk.
limits <- data.table(
  marker = c("crp", "heart", "hdl", "waist", "hba1c"),
  limit  = c(    3,      90,    40,     0.6,     6.5)
)

# ---- Step 2: one row per case, person and biomarker ----------------------------------------------

# The seven other adults appear in every case. CJ() forms all combinations of case and name.
others <- adults[CJ(case = cases$case, name = adults$name), on = "name"]

# Eva has a row of her own in each case
eva <- cases[, .(case, name = "Eva", income = "high", crp, heart, hdl, waist, hba1c)]
people <- rbind(others, eva, use.names = TRUE)

# Add what happens in the case, then let the treatment lower Finn's HbA1c to 6.1
people <- merge(people, cases[, .(case, better, treated, count)], by = "case")
people[name == "Finn" & treated == 1, hba1c := 6.1]

# melt() puts the five biomarkers below each other
long <- melt(people, measure.vars = limits$marker, variable.name = "marker",
  variable.factor = FALSE, value.name = "value")
long <- merge(long, limits, by = "marker")

# An improvement raises HDL and lowers the other four
long[, value := fifelse(marker == "hdl", value * (1 + better / 100), value * (1 - better / 100))]

# ---- Step 3: one direction -----------------------------------------------------------------------

# With a minus sign in front of HDL, a high number means more risk for every biomarker
long[, risk := fifelse(marker == "hdl", -value, value)]

# ---- Step 4: three rules -------------------------------------------------------------------------

# Rule 1: the two worst of the eight values, a quarter of the group. sort() with decreasing = TRUE
# puts the worst value first, so the second one is the cut-off. .N is the number of people, and
# ceiling() rounds up if a quarter of them is no whole number.
long[, cutoff := sort(risk, decreasing = TRUE)[ceiling(.N / 4)], by = .(case, marker)]
long[, quarter := as.numeric(risk >= cutoff)]

# Rule 2: values beyond the clinical limit. The small number 1e-9 absorbs rounding inside the
# computer, for example if 10 per cent are taken off.
long[, clinical := as.numeric(
  fifelse(marker == "hdl", value < limit - 1e-9, value >= limit - 1e-9)
)]

# If treated people count as high risk, Finn keeps his point for HbA1c
long[name == "Finn" & marker == "hba1c" & treated == 1 & count == 1, clinical := 1]

# Rule 3: distance from the mean of the eight in standard deviations
long[, z := (risk - mean(risk)) / sd(risk), by = .(case, marker)]

# ---- Step 5: one score per person ----------------------------------------------------------------

# The counts are added up. The z-scores are averaged.
scores <- long[, .(quarter = sum(quarter), clinical = sum(clinical), z = mean(z)),
  by = .(case, name, income)]

# The start in a table that is easy to read
scores[case == "default"]

# ---- Step 6: compare the income groups -----------------------------------------------------------

# Mean of all eight, and mean with low income minus mean with high income
groups <- scores[, .(
  mean_q = mean(quarter),
  mean_c = mean(clinical),
  gap_q = mean(quarter[income == "low"]) - mean(quarter[income == "high"]),
  gap_c = mean(clinical[income == "low"]) - mean(clinical[income == "high"]),
  gap_z = mean(z[income == "low"]) - mean(z[income == "high"])
), by = case]

# ---- Step 7: collect the results -----------------------------------------------------------------

# Single scores that the figure shows in its table
single <- scores[, .(
  eva_q = quarter[name == "Eva"],
  eva_c = clinical[name == "Eva"],
  eva_z = z[name == "Eva"],
  carla_q = quarter[name == "Carla"],
  hugo_q = quarter[name == "Hugo"]
), by = case]

# One row per case, to compare with the figure
together <- merge(single, groups, by = "case")
print(together)

# The same with one row per case and quantity
results <- melt(together, id.vars = "case", variable.name = "quantity", value.name = "value")
