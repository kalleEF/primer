# Solutions for the practice of the package "Allostatic load".
# Each section replaces the task with the same name in practice.Rmd.

## ---- clinical-limits ----
# One limit per biomarker, added to every row
limits <- data.table(marker = markers, limit = c(3, 90, 40, 0.6, 6.5))
long[limits, on = "marker", limit := i.limit]

# 1 for a value beyond the limit. For HDL, the risk lies below the limit. For the other four, it
# starts at the limit.
long[, clinical := as.numeric(fifelse(marker == "hdl", value < limit, value >= limit))]

# Share of the population beyond each limit
long[, .(beyond = sum(sample_weight * clinical) / sum(sample_weight)), by = marker]

# The score of each person is the sum of the points, added to the table with the first score
clinical_scores <- long[, .(clinical = sum(clinical)), by = person]
scores[clinical_scores, on = "person", clinical := i.clinical]

# Mean score of everyone
mean_clinical <- scores[, sum(sample_weight * clinical) / sum(sample_weight)]
mean_clinical

# Both means and the gap, with intervals. scores has a new column, so the sets of weights are built
# again.
by_limits <- withReplicates(sets_of_weights(scores), income_means, column = "clinical")
gap_clinical <- coef(by_limits)[["gap"]]
cbind(estimate = coef(by_limits), confint(by_limits, df = 16))

## ---- same-age ----
# Everyone with a known income
known <- scores[!is.na(income)]

# Share of each age group among all of them
ages <- known[, .(share = sum(sample_weight) / sum(known$sample_weight)), keyby = age_group]

# Mean score in each combination of income and age, with the age shares in a further column
cells <- known[, .(mean = sum(sample_weight * score) / sum(sample_weight)),
  keyby = .(income, age_group)]
cells[ages, on = "age_group", share := i.share]

# One mean per income group: the shares are the same for all three groups, so age cannot differ
same_age <- cells[, .(score = sum(share * mean)), keyby = income]
same_age

# Gap between low and high incomes
gap_same_age <- same_age[income == "low", score] - same_age[income == "high", score]

# For the interval, the same steps as a function of the weights w and of the column with the score
same_age_gap <- function(w, data, column) {
  one <- data.table(income = data$income, age_group = data$age_group, points = data[[column]],
    w = w)[!is.na(income)]
  shares <- one[, .(share = sum(w) / sum(one$w)), keyby = age_group]
  means <- one[, .(mean = sum(w * points) / sum(w)), keyby = .(income, age_group)]
  means[shares, on = "age_group", share := i.share]

  # One mean per income group, then the gap. The last line of a function is its result. It gets a
  # name, because older versions of survey give no interval for a result without one.
  result <- means[, .(score = sum(share * mean)), keyby = income]
  c(gap = result[income == "low", score] - result[income == "high", score])
}

# The 95 per cent interval. The sets of weights are built again, because the table scores has the
# age group now.
interval_same_age <- confint(
  withReplicates(sets_of_weights(scores), same_age_gap, column = "score"), df = 16)
c(gap = gap_same_age, lower = interval_same_age[[1]], upper = interval_same_age[[2]])

## ---- own-cutoffs ----
# Share of the population within each biomarker and sex: the count starts again for the men
long[, share_sex := cumsum(sample_weight) / sum(sample_weight), by = .(marker, sex)]

# One cut-off per biomarker and sex
cutoffs_sex <- long[share_sex > 0.75, .(cutoff_sex = risk[1]), by = .(marker, sex)]

# This table needs five rows. With fewer, the count has not started again for each biomarker.
dcast(cutoffs_sex, marker ~ sex, value.var = "cutoff_sex")

# A point for every value at the cut-off for the person's own sex or beyond
long[cutoffs_sex, on = .(marker, sex), cutoff_sex := i.cutoff_sex]
own_scores <- long[, .(own = sum(risk >= cutoff_sex)), by = person]
scores[own_scores, on = "person", own := i.own]

# Three differences as a function of the weights: women minus men with shared and with own cut-offs,
# then low minus high incomes with own cut-offs
three_gaps <- function(w, data) {
  # c() joins the three numbers and gives them names
  c(
    sexes_shared = average(w, data, "score", data$sex == "female") -
      average(w, data, "score", data$sex == "male"),
    # The same with the cut-offs of each sex
    sexes_own = average(w, data, "own", data$sex == "female") -
      average(w, data, "own", data$sex == "male"),
    incomes_own = average(w, data, "own", data$income == "low") -
      average(w, data, "own", data$income == "high")
  )
}

# With their 95 per cent intervals. scores has a new column, so the sets of weights are built again.
gaps <- withReplicates(sets_of_weights(scores), three_gaps)
cbind(difference = coef(gaps), confint(gaps, df = 16))

## ---- stricter-limits ----
# The five limits, with the two of the Scottish study, added to every row
strict_limits <- data.table(marker = markers, strict_limit = c(10, 100, 40, 0.6, 6.5))
long[strict_limits, on = "marker", strict_limit := i.strict_limit]

# The points: below the limit for HDL, from the limit upwards for the other four
long[, strict := as.numeric(fifelse(marker == "hdl", value < strict_limit, value >= strict_limit))]

# The score of each person, added to scores
strict_scores <- long[, .(strict = sum(strict)), by = person]
scores[strict_scores, on = "person", strict := i.strict]

# Mean score of everyone, then both means and the gap with their intervals
mean_strict <- scores[, sum(sample_weight * strict) / sum(sample_weight)]
by_strict <- withReplicates(sets_of_weights(scores), income_means, column = "strict")
mean_strict
cbind(estimate = coef(by_strict), confint(by_strict, df = 16))

# How many times the points of high incomes? One function for all three counts. A mean z-score has
# no such ratio, because its 0 is only the average of the population.
ratio <- function(w, data, column) {
  means <- income_means(w, data, column)
  c(ratio = means[["low"]] / means[["high"]])
}

# Ratio and 95 per cent interval with quartiles, with the limits of the first task and with the
# stricter ones. intersect() leaves out the second one if you have not solved the first task.
design <- sets_of_weights(scores)
counts <- intersect(c("score", "clinical", "strict"), names(scores))
sapply(counts, function(column) {
  one <- withReplicates(design, ratio, column = column)
  ends <- confint(one, df = 16)
  c(coef(one), lower = ends[1], upper = ends[2])
})
