## Question

Do groups of people differ in the traces that long strain leaves in several systems of the body?

## You need

Biomarkers from more than one system, age, medicines, and the design of the survey (weights, strata, areas). [Johnson and colleagues ask for a marker of the HPA axis]{C23}, such as cortisol.

## You get

A score per person, from 0 to the number of biomarkers, and a mean per group with its interval.

## Another method

Single biomarkers for one system. For the gradient of a count over all income groups: the slope index or the concentration index.

## Formula

$$S_i = \sum_{j=1}^{k} h_{ij}$$

$S_i$ is the score of person $i$, and $k$ the number of biomarkers. $h_{ij}$ is 1 for a high-risk value of biomarker $j$, otherwise 0. [Systems with many biomarkers count more.]{C19} The rule decides what can be compared:

| Rule | Compares groups in |
| :-- | :-- |
| [Quartiles: the riskiest quarter of the sample]{C8} | one sample |
| [Clinical limits: CRP from 3 mg/L, pulse from 90, HDL below 40 mg/dL, waist/height from 0.60, HbA1c from 6.5 per cent]{C32 C33 C34} | [also samples or years, with the same limits]{C15} |
| z-scores: average of (value − mean) / standard deviation, with the sign of HDL turned | one sample, if the distance matters |

## In R

```r
# dt: data.table, one row per person, missing as NA, only the columns group,
# weight, age_group, stratum, area and markers. High = risk: low_hdl is -hdl
systems <- c(crp = "immune", pulse = "heart", low_hdl = "metabolism",
  waist_height = "metabolism", hba1c = "metabolism")
dt <- droplevels(na.omit(dt))[, c("score", "by_system") := 0]
stopifnot("A group has nobody of some age" = table(dt$group, dt$age_group) > 0)
# from: the first value beyond three quarters of the people. Clinical limits:
# c(crp = 3, pulse = 90, low_hdl = -39.99, waist_height = 0.6, hba1c = 6.5)[[m]]
for (m in names(systems)) {
  from <- dt[order(dt[[m]])][cumsum(weight) > 0.75 * sum(weight)][[m]][1]
  dt[dt[[m]] >= from, `:=`(score = score + 1,  # by_system: 0 to 1 per system
    by_system = by_system + 1 / sum(systems == systems[[m]]))]
}
equal_ages <- function(w, data, column) {  # mean of each group at equal ages
  n <- xtabs(w ~ group + age_group, data)
  means <- xtabs(w * data[[column]] ~ group + age_group, data) / n
  means <- drop(means %*% colSums(n)) / sum(n)
  c(means, first_minus_last = means[[1]] - means[[length(means)]])
}
library(survey)  # jackknife: leaves out one area at a time
sets <- as.svrepdesign(svydesign(~area, strata = ~stratum, weights = ~weight,
  data = dt, nest = TRUE))
result <- withReplicates(sets, equal_ages, column = "score")  # or "by_system"
cbind(mean = coef(result), confint(result, df = degf(sets)))
```

## Reading the result

Compare only groups with the same cut-offs. [With the quartiles of its own sample, each sample has a mean score of about a quarter of the number of biomarkers, whatever its health.]{C18} [Scores rise with age]{C30}, so compare at equal age. If they rise evenly, the points per year of age turn a difference into years. [In one Scottish study, people with less education had 0.59 points (0.39 to 0.80) more than people of the same age with more education, and the score rose by 0.051 per year: 11.6 years]{C30}, 8 to 16 by the interval. A weak rise inflates the years.

## Typical mistakes

- Calling a score a measure of stress. [Genes, diet, alcohol, tobacco and exercise contribute to the same values.]{C5}
- Separate quartiles for women and men in a comparison of the two. This removes the difference.
- Showing the sum alone. The same score can hide different burdens.
- Ignoring medicines. [Studies treat them in different ways]{C20}, so name your rule.
- [Counting a missing value as no risk.]{C29} The score is then too low if the value was high.

## In a paper

Among people without missing values, we counted how many of five biomarkers (CRP, pulse, HDL cholesterol, waist-to-height ratio, HbA1c) lay in the riskiest quarter of the sample. Women and men share the cut-offs, and treated people count with their measured values. No primary mediator such as cortisol was measured, so we speak of biological risk. We compare people of equal age, with jackknife intervals, repeat the analysis with clinical limits and with equal weights for the systems, and show each biomarker.

## References

S2 S5 S6
