# Occupational status and prestige: the toy example in R
# Run it from top to bottom. Eight invented occupations, two scales, and health along both.
library(data.table)

# ---- 1. The occupations -------------------------------------------------------------------------
# schooling: average years. pay: average in 1,000 euros a month. prestige: as rated in a survey.
# poor: per cent in poor health. Each occupation has equally many people.
occupations <- data.table(
  name = c("Cleaner", "Farmer", "Driver", "Carpenter", "Clerk", "Nurse", "Developer", "Doctor"),
  schooling = c(9, 10, 10, 11, 13, 16, 15, 19),
  pay = c(1.5, 1.6, 2.3, 2.4, 2.6, 2.9, 5, 7),
  prestige = c(20, 44, 32, 37, 42, 54, 51, 78),
  poor = c(26, 30, 22, 19, 14, 11, 8, 6)
)

# ---- 2. The cases -------------------------------------------------------------------------------
# scale: 0 = prestige, 1 = status score. weight: per cent of the score that comes from schooling.
# farmers: per cent of the farmers in poor health. counted: 0 if farmers are left out.
# nurse_pay: pay of the nurses in 1,000 euros a month.
cases <- data.table(
  case = c("default", "status score", "healthy farmers", "without farmers", "schooling counts most",
    "average farmers", "very healthy farmers", "pay rise for nurses", "pay alone"),
  scale = c(0, 1, 1, 1, 1, 1, 1, 1, 1),
  weight = c(50, 50, 50, 50, 85, 50, 50, 50, 0),
  farmers = c(30, 30, 10, 30, 30, 18, 7, 30, 30),
  counted = c(1, 1, 1, 0, 1, 1, 1, 1, 1),
  nurse_pay = c(2.9, 2.9, 2.9, 2.9, 2.9, 2.9, 2.9, 5, 2.9)
)

# One row for each occupation in each case, with the values that the case changes
all <- cases[, copy(occupations), by = cases]
all[name == "Farmer", poor := farmers]
all[name == "Nurse", pay := nurse_pay]

# ---- 3. The status score ------------------------------------------------------------------------
# Both ingredients run from 0 (lowest occupation) to 100 (highest): 9 to 19 years of schooling,
# and 1,500 to 7,000 euros of pay. The score is their weighted average.
all[, schooling_100 := 100 * (schooling - 9) / (19 - 9)]
all[, pay_100 := 100 * (pay - 1.5) / (7 - 1.5)]
all[, status := (weight * schooling_100 + (100 - weight) * pay_100) / 100]

# ---- 4. Health along both scales ----------------------------------------------------------------
# lm() draws the straight line. The slope times the standard deviation gives the points of poor
# health per standard deviation. sd() divides by n - 1, so we divide by n ourselves.
used <- all[name != "Farmer" | counted == 1]
spread <- function(x) sqrt(mean((x - mean(x))^2))
lines <- used[, .(
  slope_prestige = coef(lm(poor ~ prestige))[[2]],
  level_prestige = coef(lm(poor ~ prestige))[[1]],
  slope_status = coef(lm(poor ~ status))[[2]],
  level_status = coef(lm(poor ~ status))[[1]],
  spread_prestige = spread(prestige),
  spread_status = spread(status)
), by = .(case, scale)]
lines[, linkPrestige := slope_prestige * spread_prestige]
lines[, linkStatus := slope_status * spread_status]

# The line of the scale that is shown in the second picture
lines[, slope := fifelse(scale == 1, slope_status, slope_prestige)]
lines[, level := fifelse(scale == 1, level_status, level_prestige)]

# ---- 5. All values in one table -----------------------------------------------------------------
scores <- all[, .(farmer = status[name == "Farmer"], nurse = status[name == "Nurse"],
  developer = status[name == "Developer"]), by = case]
results <- scores[lines[, .(case, linkPrestige, linkStatus, slope, level)], on = "case"]
results

# melt() turns the columns of results into rows
results <- melt(results, id.vars = "case", variable.name = "quantity", value.name = "value")
results
