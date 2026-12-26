# Slope and relative index of inequality: the toy example in R
# Run it from top to bottom. Each step adds one column to the table of groups.
library(data.table)

# ---- 1. The cases -------------------------------------------------------------------------------
# One row per case and education group, from the highest (A) to the lowest education (D).
# size = per cent of the population, smoking = smokers in per cent of the group.
# The model is a straight line or a curve on a log scale.
cases <- rbindlist(list(
  data.table(case = "default", model = "line", size = 25, smoking = c(12, 20, 28, 36)),
  data.table(case = "four points less", model = "line", size = 25, smoking = c(8, 16, 24, 32)),
  data.table(case = "older generation", model = "line", size = c(10, 20, 30, 40),
    smoking = c(12, 20, 28, 36)),
  data.table(case = "younger generation", model = "line", size = c(40, 30, 20, 10),
    smoking = c(12, 20, 28, 36)),
  data.table(case = "only the lowest group", model = "line", size = 25,
    smoking = c(12, 12, 12, 36)),
  data.table(case = "rare outcome", model = "line", size = 25, smoking = c(1, 2, 4, 9)),
  data.table(case = "rare outcome, log scale", model = "log", size = 25, smoking = c(1, 2, 4, 9)),
  data.table(case = "frequent outcome", model = "line", size = 25, smoking = c(30, 40, 50, 60)),
  data.table(case = "both ends high", model = "line", size = 25, smoking = c(20, 10, 10, 20)),
  data.table(case = "middle groups apart", model = "line", size = 25, smoking = c(12, 12, 36, 36)),
  data.table(case = "start, log scale", model = "log", size = 25, smoking = c(12, 20, 28, 36)),
  data.table(case = "younger generation, log scale", model = "log", size = c(40, 30, 20, 10),
    smoking = c(12, 20, 28, 36))
))
cases[, group := rep(c("A", "B", "C", "D"), times = .N / 4)]

# ---- 2. Shares and ranks ------------------------------------------------------------------------
# Share of each group in its population. `by = case` repeats the step for every case.
cases[, share := size / sum(size), by = case]

# The rank is everyone in front plus half of the group itself. cumsum() includes the group, so half
# of it goes off again.
cases[, rank := cumsum(share) - share / 2, by = case]

# ---- 3. The straight line -----------------------------------------------------------------------
# Slope by weighted least squares: do rank and smoking lie on the same side of their means? The
# mean of the ranks is always 0.5.
lines <- cases[model == "line", .(
  mean = sum(share * smoking),
  slope = sum(share * (rank - 0.5) * (smoking - sum(share * smoking))) /
    sum(share * (rank - 0.5)^2)
), by = case]

# The line passes through the mean at rank 0.5. Half of the slope lies on each side.
lines[, top := mean - slope / 2]
lines[, bottom := mean + slope / 2]

# ---- 4. The model on a log scale ----------------------------------------------------------------
# glm() with the Poisson family draws a curve that rises by the same factor from step to step.
# quasipoisson() accepts shares, and epsilon lets the calculation run until nothing changes.
curves <- cases[model == "log", {
  fit <- glm(smoking ~ rank, family = quasipoisson(link = "log"), weights = share,
    control = glm.control(epsilon = 1e-15, maxit = 100))
  # exp() leads back from the log scale: the intercept belongs to rank 0, both coefficients
  # together belong to rank 1
  .(mean = sum(share * smoking), top = exp(coef(fit)[[1]]), bottom = exp(sum(coef(fit))))
}, by = case]

# ---- 5. Both indices ----------------------------------------------------------------------------
# From here on, line and curve are treated alike: both have a value at the top and at the bottom
ends <- rbind(lines[, .(case, mean, top, bottom)], curves)

# Slope index: the difference of both ends, in percentage points
ends[, SII := bottom - top]

# Relative index: their ratio. 0 stands for "none", because a ratio needs two positive ends.
ends[, RII := fifelse(top > 0 & bottom > 0, bottom / top, 0)]

# For comparison: difference and ratio of the outer groups, which ignore B and C
outer_groups <- cases[, .(
  difference = smoking[4] - smoking[1],
  ratio = smoking[4] / smoking[1]
), by = case]
ends <- merge(ends, outer_groups, by = "case")
ends

# ---- 6. The same line from data on people -------------------------------------------------------
# In a survey, each person is a row. 100 people per group make the shares of the start: 12, 20, 28
# and 36 smokers.
start <- cases[case == "default"]
people <- start[, .(smoker = rep(c(1, 0), times = c(smoking, 100 - smoking))), by = .(group, rank)]

# The regression on the rank of the group returns the slope index as a share: 0.32
coef(lm(smoker ~ rank, data = people))[["rank"]]

# ---- 7. All values in one table -----------------------------------------------------------------
results <- melt(ends, id.vars = "case", variable.name = "quantity", value.name = "value")
results
