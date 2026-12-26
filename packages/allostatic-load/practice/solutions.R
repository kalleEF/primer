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

# Mean of all, mean of each income group, and the gap between low and high incomes
mean_clinical <- scores[, sum(sample_weight * clinical) / sum(sample_weight)]
by_income <- scores[, .(clinical = sum(sample_weight * clinical) / sum(sample_weight)),
  keyby = income]
gap_clinical <- by_income[income == "low", clinical] - by_income[income == "high", clinical]
by_income
c(mean = mean_clinical, gap = gap_clinical)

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

# The same steps as a function of the weights w, for the jackknife. data.table() makes a copy.
same_age_gap <- function(w, data) {
  one <- data.table(data)[, w := w][!is.na(income)]
  shares <- one[, .(share = sum(w)), keyby = age_group]
  means <- one[, .(mean = sum(w * score) / sum(w)), keyby = .(income, age_group)]

  # The shares have to add up to 1. Then the weighted mean of each income group, and the gap.
  means[shares, on = "age_group", share := i.share / sum(shares$share)]
  result <- means[, .(score = sum(share * mean)), keyby = income]
  result[income == "low", score] - result[income == "high", score]
}

# The 95 per cent interval. The sets of weights are built again, because the table scores has the
# age group now.
interval_same_age <- confint(withReplicates(sets_of_weights(scores), same_age_gap), df = 16)
c(gap = gap_same_age, lower = interval_same_age[[1]], upper = interval_same_age[[2]])

## ---- own-cutoffs ----
# Share of the population within each biomarker and sex: the count starts again for the men
long[, share_sex := cumsum(sample_weight) / sum(sample_weight), by = .(marker, sex)]

# One cut-off per biomarker and sex
cutoffs_sex <- long[share_sex > 0.75, .(cutoff_sex = risk[1]), by = .(marker, sex)]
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
