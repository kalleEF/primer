# Occupational class: the toy example in R
# Run it from top to bottom. A town with 1,000 adults, and what a survey reports on their health.
library(data.table)

# ---- 1. The cases -------------------------------------------------------------------------------
# ill_a, ill_b, ill_c: per cent in poor health among managers, self-employed people and workers.
# left_a, left_c: per cent of those in poor health who have left work (left_a: also self-employed).
# healthy: per cent of the people in good health who have left work.
# count: 1 for everybody by the last job, 0 for people at work. code: 1 for the job code alone.
cases <- data.table(
  case = c("default", "only people at work", "before the pension", "after the pension", "job alone",
    "no gap at work", "everybody leaves alike", "self-employed less healthy", "both at once"),
  ill_a = 10,
  ill_b = c(15, 15, 15, 15, 15, 15, 15, 35, 15),
  ill_c = 25,
  left_a = c(30, 30, 30, 30, 30, 30, 40, 30, 30),
  left_c = c(60, 60, 40, 80, 60, 77, 40, 60, 60),
  healthy = c(10, 10, 10, 10, 10, 10, 40, 10, 10),
  count = c(1, 0, 0, 0, 1, 0, 0, 1, 0),
  code = c(0, 0, 0, 0, 1, 0, 0, 1, 1)
)

# ---- 2. One row for each group of people ----------------------------------------------------------
town <- cases[, .(
  group = c("managers", "self-employed", "workers"),
  people = c(300, 200, 500),
  ill = c(ill_a, ill_b, ill_c),
  left = c(left_a, left_a, left_c)
), by = .(case, healthy, count, code)]

# People whom the survey counts: all of them, or only those at work
town[, sick := people * ill / 100 * fifelse(count == 1, 1, 1 - left / 100)]
town[, well := people * (1 - ill / 100) * fifelse(count == 1, 1, 1 - healthy / 100)]

# ---- 3. The class that the survey knows ------------------------------------------------------------
# With the job code alone, the self-employed craftspeople count as workers
town[, class := fifelse(code == 1 & group == "self-employed", "workers", group)]
town[, rate := 100 * sum(sick) / sum(sick + well), by = .(case, class)]

# ---- 4. What the survey reports -------------------------------------------------------------------
results <- town[, .(
  rateA = rate[group == "managers"],
  rateB = rate[group == "self-employed"],
  rateC = rate[group == "workers"],
  gap = rate[group == "workers"] - rate[group == "managers"],
  real = ill[group == "workers"] - ill[group == "managers"],
  missing = 1000 - sum(sick + well)
), by = case]
results

# ---- 5. All values in one table -----------------------------------------------------------------
# melt() turns the columns of results into rows
results <- melt(results, id.vars = "case", variable.name = "quantity", value.name = "value")
results
