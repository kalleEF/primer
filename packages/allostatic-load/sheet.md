## Question

Do groups of people differ in the traces that long strain leaves in several systems of the body?

## You need

Several biomarkers for each person, from more than one system, with age and medicines. [Johnson and colleagues want the name allostatic load for scores that include a marker of the central stress axis]{C23}, such as cortisol, a primary mediator.

## You get

A score for each person and a mean for each group. A count of high-risk values runs from 0 to the number of biomarkers.

## Another method

Single biomarkers for one system, or for the way from stress to a disease. Data on the challenges themselves for a statement about stress.

## Formula

$$S_i = \sum_{j=1}^{k} h_{ij}$$

$S_i$ is the score of person $i$, and $k$ the number of biomarkers. $h_{ij}$ is 1 for a high-risk value of biomarker $j$, and 0 otherwise. [Systems with many biomarkers count more.]{C19} The rule for high risk decides what can be compared:

| Rule | Compare |
| :-- | :-- |
| [Quartiles: the quarter of the sample with the highest risk]{C8} | groups within one sample |
| [Clinical limits: CRP from 3 mg/L, pulse from 90, HDL below 40 mg/dL, waist/height from 0.60, HbA1c from 6.5 per cent]{C32 C33 C34} | [also samples or years, if all use the same limits]{C15} |
| z-scores: average distance from the mean | groups within one sample, if the distance matters |

## In R

```r
# dt: data.table, one row per person with group, weight and the markers. High
# values mean risk: turn others round, dt[, low_hdl := -hdl]
markers <- c("crp", "pulse", "low_hdl", "waist_height", "hba1c")
dt <- na.omit(dt, cols = c("group", "weight", markers))  # unknown: left out
dt[, score := 0]
for (marker in markers) {
  # Cut-off: the first value beyond three quarters of the people. With clinical
  # limits: cutoff <- c(3, 90, -39.99, 0.6, 6.5)[markers == marker]
  setorderv(dt, marker)
  cutoff <- dt[cumsum(weight) > 0.75 * sum(weight)][[marker]][1]
  # One point for each value from the cut-off on
  dt[dt[[marker]] >= cutoff, score := score + 1]
}
# Mean scores. Equal age: add age groups to keyby. Intervals: see the practice
means <- dt[, .(score = sum(weight * score) / sum(weight)), keyby = group]
means
```

## Reading the result

Compare only groups with the same cut-offs. [With the quartiles of its own sample, each sample has a mean score of about a quarter of the number of biomarkers, whatever its health.]{C18} [Scores rise with age]{C30}, so compare people of the same age. Differences between groups become years: [0.59 points, at 0.051 points per year of age in the same score, are 11.6 years.]{C30} This holds for no single person.

## Typical mistakes

- Calling a score a measure of stress. [Genes, diet, alcohol, tobacco and exercise contribute to the same values.]{C5}
- Using separate quartiles for women and men in a comparison of women and men. This removes the difference.
- Ignoring medicines. [Studies treat them in different ways.]{C20} Name your rule: treated people as high risk show the burden that has built up, their measured values the state of today.
- [Counting a missing value as no risk.]{C29} The score is then too low if the value was high.

## In a paper

We compare groups within one sample. For each person without missing values, we counted how many of five biomarkers (CRP, resting pulse, HDL cholesterol, waist-to-height ratio, HbA1c) lay in the quarter of the sample with the highest risk. Women and men share the cut-offs, and treated people count with their measured values. None of the five is a primary mediator, such as cortisol, so we speak of biological risk. We compare people of equal age, with jackknife intervals, and repeat the analysis with clinical limits and with equal weights for the three systems.

## References

S2 S5 S6
