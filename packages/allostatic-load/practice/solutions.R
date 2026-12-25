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

# Gap between low and high incomes, and half the width of its 95 per cent interval: the critical
# value of the t distribution times the standard error
gap_same_age <- same_age[income == "low", score] - same_age[income == "high", score]
margin <- qt(0.975, df = 16) * 0.070
c(gap = gap_same_age, lower = gap_same_age - margin, upper = gap_same_age + margin)

## ---- own-cutoffs ----
# Share of the population within each biomarker and sex: the count starts again for the men
long[, share_sex := cumsum(sample_weight) / sum(sample_weight), by = .(marker, sex)]

# One cut-off per biomarker and sex
cutoffs_sex <- long[share_sex >= 0.75, .(cutoff_sex = risk[1]), by = .(marker, sex)]
dcast(cutoffs_sex, marker ~ sex, value.var = "cutoff_sex")

# A point for every value at the cut-off for the person's own sex or beyond
long[cutoffs_sex, on = .(marker, sex), cutoff_sex := i.cutoff_sex]
own_scores <- long[, .(own = sum(risk >= cutoff_sex)), by = person]
scores[own_scores, on = "person", own := i.own]

# Women and men with both kinds of cut-offs
by_sex <- scores[, .(
  shared = sum(sample_weight * score) / sum(sample_weight),
  own = sum(sample_weight * own) / sum(sample_weight)
), keyby = sex]
by_sex

# Three differences: women minus men with shared and with own cut-offs, and low minus high
# incomes with own cut-offs
sex_shared <- by_sex[sex == "female", shared] - by_sex[sex == "male", shared]
sex_own <- by_sex[sex == "female", own] - by_sex[sex == "male", own]
income_own <- scores[income == "low", sum(sample_weight * own) / sum(sample_weight)] -
  scores[income == "high", sum(sample_weight * own) / sum(sample_weight)]

# With half the width of each interval, as in the last task
data.table(
  comparison = c("sexes, shared", "sexes, own", "incomes, own"),
  difference = c(sex_shared, sex_own, income_own),
  margin = qt(0.975, df = 16) * c(0.036, 0.031, 0.059)
)
