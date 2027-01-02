# Measuring education: the toy example in R
# Run it from top to bottom. A country in one row, three groups by education, and two ways to
# compare the outer ends.
library(data.table)

# ---- 1. The cases -------------------------------------------------------------------------------
# low, high: per cent of the people with low and with high education. bottom, top: per cent in poor
# health at both ends of the row, if nobody had more than low education. gain: points that each level of education takes away.
# two: 1 if middle and high education are one group.
cases <- data.table(
  case = c("default", "low 40, high 10", "low 10, high 40", "school helps, before",
    "school helps, after", "two groups", "large middle group", "much school", "steep line"),
  low = c(40, 40, 10, 50, 20, 40, 10, 10, 45),
  high = c(20, 10, 40, 10, 30, 20, 10, 40, 45),
  bottom = c(55, 55, 55, 55, 55, 55, 55, 55, 60),
  top = c(15, 15, 15, 15, 15, 15, 15, 15, 10),
  gain = c(0, 0, 0, 6, 6, 0, 0, 7, 0),
  two = c(0, 0, 0, 0, 0, 1, 0, 0, 0)
)

# ---- 2. One row for each group ------------------------------------------------------------------
# Every group covers a range of places in the row, from 0 to 1
groups <- cases[, .(
  group = c("low", "middle", "high"),
  from = c(0, low / 100, 1 - high / 100),
  to = c(low / 100, 1 - high / 100, 1),
  level = 0:2
), by = .(case, bottom, top, gain, two)]
groups[, share := to - from]
groups[, place := (from + to) / 2]

# On a straight line, the average of a group is the value in the middle of its places
groups[, poor := bottom + (top - bottom) * place - gain * level]

# ---- 3. Two groups ------------------------------------------------------------------------------
# If middle and high education are one group, both get the average of the joined group
groups[two == 1 & level > 0, `:=`(
  poor = sum(share * poor) / sum(share),
  place = sum(share * place) / sum(share)
), by = case]
groups[, .(case, group, share, place, poor)]

# ---- 4. Both comparisons ------------------------------------------------------------------------
# Between certificates: low minus high. Bottom to top: slope of a weighted line through the middles.
both_ends <- function(poor, place, share) -coef(lm(poor ~ place, weights = share))[["place"]]
results <- groups[, .(
  poorLow = poor[1],
  middle = poor[2],
  high = poor[3],
  all = sum(share * poor),
  gap = poor[1] - poor[3],
  ends = both_ends(poor, place, share)
), by = case]
results

# ---- 5. All values in one table -----------------------------------------------------------------
# melt() turns the columns of results into rows
results <- melt(results, id.vars = "case", variable.name = "quantity", value.name = "value")
results
