# Second route: calculates every expected value of tasks.json in a different way, and all intervals.
#
# It uses matrices in base R. The standard errors come from a jackknife:
# leave out one sampled area at a time, give its share to the other areas of the same stratum,
# repeat the whole calculation, and see how much the result moves. The cut-offs are part of this,
# because they come from the same data. This respects the survey design, because people from the
# same area enter and leave together. The practice treats the cut-offs as known, so its intervals
# differ a little.
# To use it for your own survey, adapt the name of the file, the columns in `markers`, the limits,
# the groups `income` and `age_group`, and the columns stratum, cluster and sample_weight.
# The end of this file shows how the data file was made.
library(data.table)

# The same data, read with base R. One row per person and one column per biomarker.
people <- read.csv("data/adults.csv")
markers <- c("crp", "heart_rate", "hdl", "waist_height", "hba1c")
adults <- people[complete.cases(people[, markers]), ]

# A high number means more risk in every column
risk <- as.matrix(adults[, markers])
risk[, "hdl"] <- -risk[, "hdl"]

# Clinical limits on the same scale. HDL is a whole number, so below 40 means 39 or less.
limits <- c(3, 90, -39, 0.6, 6.5)

# Groups of people. findInterval() returns 1, 2 or 3 for the position between the limits.
income <- findInterval(adults$income_ratio, c(1.3, 3.5)) + 1
age_group <- findInterval(adults$age, c(40, 60)) + 1

# TRUE for the people who belong to each comparison. People without an income belong to none.
known <- !is.na(income)
low <- known & income == 1
high <- known & income == 3
women <- adults$sex == "female"

# Weighted mean of the chosen people
mean_of <- function(x, weight, rows) sum(x[rows] * weight[rows]) / sum(weight[rows])

# Points with the quartiles of the chosen people as cut-offs
points <- function(weight, rows) {
  total <- rep(0, nrow(risk))
  for (marker in markers) {
    # The first value beyond three quarters of these people
    sorted <- order(risk[, marker])
    sorted <- sorted[rows[sorted] & weight[sorted] > 0]
    reached <- cumsum(weight[sorted]) / sum(weight[sorted])
    cutoff <- risk[sorted[which(reached > 0.75)[1]], marker]
    total <- total + (risk[, marker] >= cutoff)
  }
  total
}

# All results that the texts report. `weight` changes in the jackknife below.
estimates <- function(weight) {
  everyone <- rep(TRUE, nrow(risk))
  shared <- points(weight, everyone)
  own <- ifelse(women, points(weight, women), points(weight, !women))
  clinical <- rowSums(t(t(risk) >= limits))

  # z-scores: distance from the weighted mean in weighted standard deviations
  z <- rep(0, nrow(risk))
  for (marker in markers) {
    x <- risk[, marker]
    centre <- mean_of(x, weight, everyone)
    spread <- sqrt(mean_of((x - centre)^2, weight, everyone))
    z <- z + (x - centre) / spread / length(markers)
  }

  # Weights that give every income group the ages of the whole population. This replaces the
  # average of the cells in the task.
  standard <- weight
  for (i in 1:3) for (a in 1:3) {
    cell <- known & income == i & age_group == a
    share <- sum(weight[known & age_group == a]) / sum(weight[known])
    standard[cell] <- weight[cell] / sum(weight[cell]) * share
  }

  c(
    # Low minus high incomes with quartiles and with z-scores
    gap_shared = mean_of(shared, weight, low) - mean_of(shared, weight, high),
    gap_z = mean_of(z, weight, low) - mean_of(z, weight, high),
    # The same with clinical limits
    mean_clinical = mean_of(clinical, weight, everyone),
    gap_clinical = mean_of(clinical, weight, low) - mean_of(clinical, weight, high),
    # At the same ages
    low_same_age = mean_of(shared, standard, low),
    gap_same_age = mean_of(shared, standard, low) - mean_of(shared, standard, high),
    clinical_same_age = mean_of(clinical, standard, low) - mean_of(clinical, standard, high),
    # Women minus men, and the income gap with cut-offs for each sex
    sexes_shared = mean_of(shared, weight, women) - mean_of(shared, weight, !women),
    sexes_own = mean_of(own, weight, women) - mean_of(own, weight, !women),
    incomes_own = mean_of(own, weight, low) - mean_of(own, weight, high),
    # The income gap among women and among men, with shared cut-offs
    incomes_women = mean_of(shared, weight, low & women) - mean_of(shared, weight, high & women),
    incomes_men = mean_of(shared, weight, low & !women) - mean_of(shared, weight, high & !women)
  )
}

# Sampled areas: clusters within strata. Degrees of freedom: areas minus strata.
areas <- unique(adults[, c("stratum", "cluster")])
freedom <- nrow(areas) - length(unique(areas$stratum))

# The jackknife for any function that starts from the weights
jackknife <- function(calculate) {
  estimate <- calculate(adults$sample_weight)
  variance <- 0
  for (i in seq_len(nrow(areas))) {
    same_stratum <- adults$stratum == areas$stratum[i]
    left_out <- same_stratum & adults$cluster == areas$cluster[i]
    number <- sum(areas$stratum == areas$stratum[i])

    # Weights without this area. The rest of the stratum takes over its share.
    weight <- adults$sample_weight
    weight[same_stratum] <- weight[same_stratum] * number / (number - 1)
    weight[left_out] <- 0
    variance <- variance + (number - 1) / number * (calculate(weight) - estimate)^2
  }

  # Standard errors and 95 per cent intervals
  standard_error <- sqrt(variance)
  data.table(result = names(estimate), estimate = estimate, standard_error = standard_error,
    lower = estimate - qt(0.975, freedom) * standard_error,
    upper = estimate + qt(0.975, freedom) * standard_error)
}

# With cut-offs that are calculated anew in each round
uncertainty <- jackknife(estimates)
uncertainty

# With the cut-offs of all people as known values, as in the practice. The intervals in the texts of
# the practice come from this table, with one exception: the interval with cut-offs that are
# calculated anew comes from `uncertainty`.
everyone <- rep(TRUE, nrow(risk))
shared_points <- points(adults$sample_weight, everyone)
own_points <- ifelse(women, points(adults$sample_weight, women),
  points(adults$sample_weight, !women))

# Points with the clinical limits, and with 10 mg/L for CRP and 100 beats for the pulse
clinical_points <- rowSums(t(t(risk) >= limits))
strict_points <- rowSums(t(t(risk) >= c(10, 100, limits[3:5])))
mean_strict <- mean_of(strict_points, adults$sample_weight, everyone)

# The same two limits together with 5.7 per cent for HbA1c, as in the Scottish study
scottish_points <- rowSums(t(t(risk) >= c(10, 100, limits[3:4], 5.7)))

# Mean z-score, with mean and standard deviation of all people as known values
centre <- colSums(risk * adults$sample_weight) / sum(adults$sample_weight)
spread <- sqrt(colSums(t(t(risk) - centre)^2 * adults$sample_weight) / sum(adults$sample_weight))
z_known <- rowMeans(t((t(risk) - centre) / spread))

# One column with 0 and 1 for each biomarker, for the question which of them carry the gap
first_beyond <- sapply(markers, function(marker) {
  sorted <- order(risk[, marker])
  reached <- cumsum(adults$sample_weight[sorted]) / sum(adults$sample_weight)
  risk[sorted[which(reached > 0.75)[1]], marker]
})
beyond <- t(t(risk) >= first_beyond) * 1
middle <- known & income == 2

# The gap between low and high incomes with the ages of the population, and the other differences
known_cutoffs <- function(weight) {
  standard <- weight
  for (i in 1:3) for (a in 1:3) {
    cell <- known & income == i & age_group == a
    share <- sum(weight[known & age_group == a]) / sum(weight[known])
    standard[cell] <- weight[cell] / sum(weight[cell]) * share
  }

  # A function for each comparison of two groups
  between <- function(x, w, one, two) mean_of(x, w, one) - mean_of(x, w, two)

  # The gap in the share of people beyond the cut-off, one number per biomarker
  single <- sapply(markers, function(marker) between(beyond[, marker], weight, low, high))
  names(single) <- paste0("gap_", markers)

  # Mean of low and of high incomes, and low minus high incomes
  c(low = mean_of(shared_points, weight, low),
    high = mean_of(shared_points, weight, high),
    gap = between(shared_points, weight, low, high),
    low_same_age = mean_of(shared_points, standard, low),
    high_same_age = mean_of(shared_points, standard, high),
    gap_same_age = between(shared_points, standard, low, high),
    # z-scores, and the single biomarkers
    gap_z = between(z_known, weight, low, high),
    single,
    hba1c_middle_low = between(beyond[, "hba1c"], weight, middle, low),
    # Women minus men with both kinds of cut-offs, then low minus high incomes with own cut-offs
    sexes_shared = between(shared_points, weight, women, !women),
    sexes_own = between(own_points, weight, women, !women),
    incomes_own = between(own_points, weight, low, high),
    # The income gap among women and among men, with shared cut-offs
    incomes_women = between(shared_points, weight, low & women, high & women),
    incomes_men = between(shared_points, weight, low & !women, high & !women),
    # How much the two gaps differ, and people of 60 or older minus people under 40
    gap_women_men = between(shared_points, weight, low & women, high & women) -
      between(shared_points, weight, low & !women, high & !women),
    old_young = between(shared_points, weight, age_group == 3, age_group == 1),
    # Low divided by high incomes, for the three counts
    ratio_shared = mean_of(shared_points, weight, low) / mean_of(shared_points, weight, high),
    ratio_clinical = mean_of(clinical_points, weight, low) /
      mean_of(clinical_points, weight, high),
    ratio_strict = mean_of(strict_points, weight, low) / mean_of(strict_points, weight, high),
    # Clinical limits: mean of all and gap, also at the same ages, then the same with the stricter
    # limits of the last task and with all Scottish limits
    mean_clinical = mean_of(clinical_points, weight, everyone),
    gap_clinical = between(clinical_points, weight, low, high),
    clinical_same_age = between(clinical_points, standard, low, high),
    # Stricter limits for two biomarkers, then all limits of the Scottish study
    mean_strict = mean_of(strict_points, weight, everyone),
    gap_strict = between(strict_points, weight, low, high),
    mean_scottish = mean_of(scottish_points, weight, everyone),
    gap_scottish = between(scottish_points, weight, low, high))
}
as_in_practice <- jackknife(known_cutoffs)
as_in_practice

# One row for each check of tasks.json
results <- data.table(
  task = rep(c("clinical-limits", "same-age", "own-cutoffs", "stricter-limits"), c(2, 3, 3, 2)),
  # The labels of the checks, task by task
  check = c(
    "Mean score", "Gap between low and high incomes",
    "Low incomes, same ages", "Gap at the same age", "Upper limit of the interval",
    "Women minus men, shared cut-offs", "Women minus men, own cut-offs",
    "Low minus high incomes, own cut-offs",
    "Mean score with the stricter limits", "Gap between low and high incomes"
  ),
  # The values in the same order
  value = c(
    uncertainty[match(c("mean_clinical", "gap_clinical", "low_same_age", "gap_same_age"),
      result), estimate],
    as_in_practice[result == "gap_same_age", upper],
    # Women and men, and the last task
    uncertainty[match(c("sexes_shared", "sexes_own", "incomes_own"), result), estimate],
    mean_strict, as_in_practice[result == "gap_strict", estimate]
  )
)
results

# How data/adults.csv was made from two R packages: NHANES 2.1.4 from CRAN, and BioAge 0.2.1 from
# github.com/dayoonkwon/BioAge. To repeat it, copy these lines into a new script, remove the first
# # of each line, and compare.
#
#   library(data.table)
#   library(NHANES)
#   library(BioAge)
#   # CRP (mg/dL), HbA1c and waist (cm) of the round 2009-2010
#   blood <- as.data.table(NHANES4)[year == 2009, .(
#     ID = as.integer(sub("^2009_", "", sampleID)), crp, hba1c, waist
#   )]
#   # All other variables. A weight above zero marks people who were examined.
#   raw <- as.data.table(NHANESraw)[SurveyYr == "2009_10" & Age >= 20 & WTMEC2YR > 0]
#   raw <- merge(raw, blood, by = "ID", all.x = TRUE)
#   raw <- raw[is.na(PregnantNow) | PregnantNow != "Yes"]
#   file <- raw[, .(
#     sex = as.character(Gender), age = Age, income_ratio = Poverty,
#     crp = round(crp * 10, 1), heart_rate = Pulse, hdl = round(DirectChol * 38.67),
#     waist_height = round(waist / Height, 3), hba1c,
#     sample_weight = round(WTMEC2YR, 1), stratum = SDMVSTRA, cluster = SDMVPSU
#   )]
#   setorder(file, stratum, cluster, age, sex, income_ratio, sample_weight)
#   all.equal(file, fread("data/adults.csv"), check.attributes = FALSE)
