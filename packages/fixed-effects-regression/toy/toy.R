# Three towns in three years: the calculations behind the figure
# data.table keeps the numbers in tables. Its grammar is table[rows, columns, by].
library(data.table)

# ---- The first region ----

# One row per town and year. Lanes are kilometres, and both numbers refer to 10,000 residents.
region <- data.table(
  town = rep(c("A", "B", "C"), each = 3),
  year = rep(1:3, times = 3),
  lanes = c(1, 1, 1, 3, 4, 5, 5, 7, 9),
  injured = c(8, 8, 8, 14, 12, 10, 20, 16, 12)
)
region

# Simple regression through all nine points. Its slope rises.
coef(lm(injured ~ lanes, data = region))

# Step 1: the mean of each town. The sign := adds a column, and by = town works in each town separately.
region[, lanes_mean := mean(lanes), by = town]
region[, injured_mean := mean(injured), by = town]

# Step 2: subtract it. What stays the same in a town has gone.
region[, lanes_within := lanes - lanes_mean]
region[, injured_within := injured - injured_mean]
region

# Step 3: the slope is the sum of the products divided by the sum of the squares
region[, sum(lanes_within * injured_within) / sum(lanes_within^2)]

# The same slope with an indicator variable for each town. R creates them because `town` is a text.
coef(lm(injured ~ lanes + town, data = region))

# With indicators for the years as well. factor() tells R that a year is a category.
coef(lm(injured ~ lanes + town + factor(year), data = region))

# ---- All settings of the figure ----

# One row per setting. base: injured cyclists without any lanes. build: new kilometres per year.
# trend: change in all towns per year. extra: change that comes with each new kilometre.
settings <- data.table(
  case = c("default", "more-cyclists", "safer-cars", "two-way", "campaign", "register", "hidden",
    "balance", "cancelled"),
  base_a = 10, base_b = 20, base_c = c(30, 40, 30, 30, 30, 30, 24, 30, 30),
  build_a = 0, build_b = 1, build_c = c(2, 2, 2, 2, 2, 2, 2, -1, 2),
  trend = c(0, 0, -2, 0, 0, 0, 0, 3, 0),
  extra = c(0, 0, 0, 0, -1, 0, 0, 0, 2),
  errors = c(0, 0, 0, 0, 0, 1, 0, 0, 0)
)

# Three rows for each setting, one per town
towns <- rbind(
  settings[, .(case, town = "A", start = 1, base = base_a, build = build_a, trend, extra, errors)],
  settings[, .(case, town = "B", start = 3, base = base_b, build = build_b, trend, extra, errors)],
  settings[, .(case, town = "C", start = 5, base = base_c, build = build_c, trend, extra, errors)]
)

# Three rows for each town, one per year. `time` counts the years since the start.
panel <- towns[rep(seq_len(nrow(towns)), each = 3)]
panel[, time := rep(0:2, times = nrow(towns))]

# The kilometres, and the injured: each kilometre truly prevents 2 of them
panel[, built := build * time]
panel[, lanes := start + built]
panel[, injured := base - 2 * lanes + trend * time + extra * built]

# Errors of the register. They add up to 0 in each town.
panel[errors == 1 & town == "B", lanes := lanes + c(1, -2, 1)]
panel[errors == 1 & town == "C", lanes := lanes + c(-1, 2, -1)]

# Deviations from the overall mean of a setting, for the simple regression
panel[, x := lanes - mean(lanes), by = case]
panel[, y := injured - mean(injured), by = case]

# Mean of each town, as a deviation from the overall mean
panel[, x_town := mean(x), by = .(case, town)]
panel[, y_town := mean(y), by = .(case, town)]

# Without the mean of the town
panel[, x_within := x - x_town]
panel[, y_within := y - y_town]

# Without the mean of each year as well. This order works because every town has all three years.
panel[, x_both := x_within - mean(x_within), by = .(case, time)]
panel[, y_both := y_within - mean(y_within), by = .(case, time)]

# The four slopes of each setting, and the share of the variation that lies within the towns
slopes <- panel[, .(
  pooled = sum(x * y) / sum(x^2),
  between = sum(x_town * y_town) / sum(x_town^2),
  within = sum(x_within * y_within) / sum(x_within^2),
  twoway = sum(x_both * y_both) / sum(x_both^2),
  share = 100 * sum(x_within^2) / sum(x^2)
), by = case]
slopes

# The slope through all points is the average of the slopes between and within the towns,
# weighted by where the lanes vary
slopes[, average := share / 100 * within + (1 - share / 100) * between]
stopifnot(all.equal(slopes$pooled, slopes$average))
slopes[, average := NULL]

# One row for each value, as the check of this package expects it. melt() turns columns into rows.
results <- melt(slopes, id.vars = "case", variable.name = "quantity", value.name = "value")
results
