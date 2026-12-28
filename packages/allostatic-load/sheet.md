## Question

Do groups of people differ in the traces that long strain leaves in several systems of the body?

## You need

Biomarkers from more than one system, the groups, age, medicines, and the design of the survey (weights, strata, areas). [Johnson and colleagues ask for a marker of the HPA axis (central stress axis)]{C23}, such as cortisol.

## You get

A score per person, from 0 to the number of biomarkers, and a mean per group with its interval.

## Another method

Single biomarkers for one system. For the gradient of a count, divide it by the number of biomarkers, then take the [concentration index](primer:concentration-index) or the linear model of the [slope index](primer:slope-and-relative-index-of-inequality) (skip the 0/1 check).

## Formula

$$S_i = \sum_{j=1}^{k} h_{ij}$$

$S_i$ is the score of person $i$, and $k$ the number of biomarkers. $h_{ij}$ is 1 for a high-risk value of biomarker $j$, otherwise 0. [Systems with many biomarkers count more.]{C19} The rule decides what can be compared:

| Rule | Compares groups in |
| :-- | :-- |
| [Quartiles: the riskiest quarter of the sample]{C8} | one sample |
| [Clinical limits: CRP ≥ 3 mg/L, pulse ≥ 90, HDL < 40 mg/dL, waist/height ≥ 0.60, HbA1c ≥ 6.5%]{C32 C33 C34} | [also samples or years, with the same limits]{C15} |
| z-scores: average of (value − mean) / standard deviation, with the sign of HDL turned | one sample, if the distance matters |

## In R

```r
# dt: data.table, a row per person, missing as NA. Columns: weight, area, ages
# (age group), stratum, group (factor, in order), biomarkers (high = risk: -hdl)
library(survey)
systems <- c(crp = "immune", pulse = "heart", low_hdl = "metabolism",
  waist_height = "metabolism", hba1c = "metabolism")  # one alone: add ["crp"]
dt <- droplevels(na.omit(dt, c("group", "ages", names(systems))))[, score := 0]
stopifnot("group has to be a factor" = is.factor(dt$group),
  "A group has nobody of some age" = table(dt$group, dt$ages) > 0)
# from: the first value beyond three quarters of the people. Clinical limits:
# c(crp = 3, pulse = 90, low_hdl = -39.99, waist_height = 0.6, hba1c = 6.5)[[m]]
for (m in names(systems)) {
  from <- dt[order(dt[[m]])][cumsum(weight) > 0.75 * sum(weight)][[m]][1]
  dt[dt[[m]] >= from, score := score + 1]
}  # equal weight for each system: score + 1 / sum(systems == systems[[m]])
equal_ages <- function(w, data) {  # mean of each group at equal ages
  n <- xtabs(w ~ group + ages, data)
  m <- (xtabs(w * score ~ group + ages, data) / n) %*% colSums(n) / sum(n)
  c(m[, 1], first_minus_last = m[1] - m[length(m)])
}
sets <- as.svrepdesign(svydesign(~area, strata = ~stratum, weights = ~weight,
  data = dt, nest = TRUE))  # leaves out one area at a time. Without areas:
#   svydesign(~1, weights = ~weight, data = dt), "bootstrap", replicates = 500
result <- withReplicates(sets, equal_ages)
cbind(mean = coef(result), confint(result, df = degf(sets)))
```

## Reading the result

Compare only groups with the same cut-offs. [With quartiles of its own, each sample has a mean of about a quarter of the number of biomarkers, whatever its health.]{C18} [Scores rise with age]{C30}, so compare at equal age. If they rise evenly, the points per year of age turn a difference into years. [In one Scottish study, a gap of 0.59 points (0.39 to 0.80) between two levels of education at equal age and a rise of 0.051 per year make 11.6 years]{C30} (8 to 16).

## Typical mistakes

- Calling a score a measure of stress. [Genes, diet, alcohol, tobacco and exercise contribute to the same values.]{C5}
- Separate quartiles for women and men, if the two are compared: this removes the difference.
- Showing the sum alone: it can hide different burdens.
- Ignoring medicines. [Studies treat them in different ways.]{C20} Counting treated people as high risk shows the burden that has built up, their measured values show the risk today.
- [Counting a missing value as no risk.]{C29} This can make scores too low.

## In a paper

Among people without missing values, we counted how many of five biomarkers (CRP, pulse, HDL cholesterol, waist-to-height ratio, HbA1c) lay in the riskiest quarter of the sample. Women and men share the cut-offs, and treated people count with their measured values. No primary mediator such as cortisol was measured, so we speak of biological risk. We compare people of equal age, with jackknife intervals, repeat the analysis with clinical limits and with equal weights for the systems, and show each biomarker.

## References

S2 S5 S6
