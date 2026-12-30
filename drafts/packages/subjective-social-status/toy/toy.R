# Subjective social status: the toy example in R
# Run it from top to bottom. Two answers of the same people, and what stands behind them.
library(data.table)

# ---- 1. The cases -------------------------------------------------------------------------------
# rung, health: correlation of mood with the rung and with the rating of health, in per cent.
# caught: per cent of the position that the study knows. first: 0 = mood comes before the rung,
# 1 = the rung comes before mood.
cases <- data.table(
  case = c("default", "blood test", "whole position", "rung first", "nothing left", "few measures",
    "noise in the rung", "strong mood", "no mood", "nothing known"),
  rung = c(40, 40, 40, 40, 40, 40, 60, 70, 0, 40),
  health = c(50, 0, 50, 50, 0, 50, 0, 70, 0, 50),
  caught = c(64, 64, 100, 64, 100, 12, 40, 64, 64, 0),
  first = c(0, 0, 0, 1, 0, 0, 0, 0, 0, 0)
)

# Correlation of the position with the rung and with health
position_rung <- 0.5
position_health <- 0.4

# ---- 2. Correlations of everything that the study could measure -----------------------------------
# The measures know a part of the position. Their correlation with something else is the one of the
# position, times the square root of this part. first changes no correlation, so it is not needed.
gradients <- function(rung, health, caught) {
  mood_rung <- rung / 100
  mood_health <- health / 100
  known <- sqrt(caught / 100)
  between <- diag(3)
  dimnames(between) <- list(c("rung", "measures", "mood"), c("rung", "measures", "mood"))
  between["rung", "measures"] <- between["measures", "rung"] <- known * position_rung
  between["rung", "mood"] <- between["mood", "rung"] <- mood_rung

  # Correlation of the rung, the measures and mood with health
  with_health <- c(rung = position_rung * position_health + mood_rung * mood_health,
    measures = known * position_health, mood = mood_health)

  # solve() gives the coefficients of a regression from correlations. The unit: 20 points of health
  # are one standard deviation, and so are 2 rungs.
  slope <- function(others) {
    names_in <- c("rung", others)
    solve(between[names_in, names_in, drop = FALSE], with_health[names_in])[[1]] * 20 / 2
  }
  alone <- slope(character(0))
  beside <- slope("measures")
  list(alone = alone, beside = beside, both = slope(c("measures", "mood")),
    left = 100 * beside / alone)
}

# ---- 3. All cases, and all values in one table ----------------------------------------------------
results <- cases[, gradients(rung, health, caught), by = case]
results

# melt() turns the columns of results into rows
results <- melt(results, id.vars = "case", variable.name = "quantity", value.name = "value")
results
