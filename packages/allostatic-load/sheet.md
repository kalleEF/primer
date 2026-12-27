## Question

Do groups of people differ in the traces that long strain leaves in several systems of the body?

## You need

Several biomarkers per person, from more than one system, with age and medicines. [Johnson and colleagues ask for a marker of the central stress axis among them]{C23}, such as cortisol.

## You get

A score per person and a mean per group. A count of high-risk values runs from 0 to the number of biomarkers.

## Another method

Single biomarkers for one system, or for the way from stress to disease. Data on the challenges for a statement about stress.

## Formula

$$S_i = \sum_{j=1}^{k} h_{ij}$$

$S_i$ is the score of person $i$, and $k$ the number of biomarkers. $h_{ij}$ is 1 for a high-risk value of biomarker $j$, and 0 otherwise. [Systems with many biomarkers count more.]{C19} The rule for high risk decides what can be compared:

| Rule | Compare |
| :-- | :-- |
| [Quartiles: the quarter of the sample with the highest risk]{C8} | groups within one sample |
| [Clinical limits: CRP from 3 mg/L, pulse from 90, HDL below 40 mg/dL, waist/height from 0.60, HbA1c from 6.5 per cent]{C32 C33 C34} | [also samples or years, if all use the same limits]{C15} |
| z-scores: average of (value − mean) / standard deviation, with the sign of HDL turned | groups within one sample, if the distance matters |

## In R

```r
# dt: data.table, one row per person with group, weight, age_group (factor) and
# the markers. High values mean risk: turn others round, dt[, low_hdl := -hdl]
systems <- c(crp = "immune", pulse = "heart", low_hdl = "metabolism",
  waist_height = "metabolism", hba1c = "metabolism")
markers <- names(systems)
dt <- na.omit(dt, cols = c("group", "weight", "age_group", markers))
dt[, c("score", "by_system") := 0]
for (marker in markers) {
  # Cut-off: the first value beyond three quarters of the people. By clinical
  # limits (HDL below 40): c(3, 90, -39.99, 0.6, 6.5)[markers == marker]
  setorderv(dt, marker)
  cutoff <- dt[cumsum(weight) > 0.75 * sum(weight)][[marker]][1]
  # One point from the cut-off on. by_system: each system adds from 0 to 1
  dt[dt[[marker]] >= cutoff, `:=`(score = score + 1,
    by_system = by_system + 1 / sum(systems == systems[[marker]]))]
}
sampled <- dt[, .(score = weighted.mean(score, weight)), keyby = group]
# Equal ages: weight the age groups with their shares among all people
cells <- dt[, .(score = weighted.mean(score, weight)), .(group, age_group)]
ages <- dt[, .(share = sum(weight) / sum(dt$weight)), keyby = age_group]
equal <- cells[ages, on = "age_group"][, .(equal = sum(share * score)), group]
sampled[equal, on = "group"]
# Intervals: function same_age_gap() and jackknife in the practice
```

## Reading the result

Compare only groups with the same cut-offs. [With the quartiles of its own sample, each sample has a mean score of about a quarter of the number of biomarkers, whatever its health.]{C18} [Scores rise with age]{C30}, so compare at equal age. Divided by the points per year of age in the same data, a difference between groups becomes years. [In one Scottish study, people with less education had 0.59 points more, and the score rose by 0.051 per year: 11.6 years.]{C30} This describes groups only.

## Typical mistakes

- Calling a score a measure of stress. [Genes, diet, alcohol, tobacco and exercise contribute to the same values.]{C5}
- Using separate quartiles for women and men in a comparison of women and men. This removes the difference.
- Ignoring medicines. [Studies treat them in different ways.]{C20} Name your rule: counting treated people as high risk shows the burden that has built up, their measured values show today.
- [Counting a missing value as no risk.]{C29} The score is then too low if the value was high.

## In a paper

We compare groups within one sample. Among people without missing values, we counted how many of five biomarkers (CRP, resting pulse, HDL cholesterol, waist-to-height ratio, HbA1c) lay in the quarter of the sample with the highest risk. Women and men share the cut-offs, and treated people count with their measured values. None of the five is a primary mediator, such as cortisol, so we speak of biological risk. We compare people of equal age, with jackknife intervals, and repeat the analysis with clinical limits and with equal weights for the three systems.

## References

S2 S5 S6
