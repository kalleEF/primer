## Question

Do groups of people differ in the traces that long strain leaves in several systems of the body?

## You need

Several biomarkers for each person, from more than one system, with age and medicines. [Johnson and colleagues want the name allostatic load for scores that include a marker of the central stress axis, such as cortisol.]{C23}

## You get

A score for each person and a mean for each group. If it counts high-risk values, it runs from 0 to the number of biomarkers.

## Another method

For a single system, or for the way from stress to a disease, use the single biomarkers. For a statement about stress itself, collect data on the challenges that people face.

## Formula

$$S_i = \sum_{j=1}^{k} h_{ij}$$

$S_i$ is the score of person $i$, and $k$ the number of biomarkers. $h_{ij}$ is 1 if the value of biomarker $j$ lies on the side of the risk from the cut-off onwards, and 0 otherwise. For HDL cholesterol, low values are the risk. The rule decides what can be compared:

| Rule | Compare |
| :-- | :-- |
| [Quarter of the sample with the highest risk]{C8} | groups within one sample |
| Clinical limits | [samples or years, if all use the same limits]{C15} |
| Average of the z-scores, without a cut-off | groups within one sample |

## In R

```r
# dt: one row per person with group, weight and the markers, nothing missing.
# High values have to mean risk: turn others round first, dt[, hdl := -hdl]
markers <- c("crp", "pulse", "hdl", "waist", "hba1c")
dt[, score := 0]
for (marker in markers) {
  # Cut-off: the first value at which three quarters of the people are reached
  setorderv(dt, marker)
  cutoff <- dt[cumsum(weight) >= 0.75 * sum(weight)][[marker]][1]
  # One point for each value at the cut-off or beyond
  dt[dt[[marker]] >= cutoff, score := score + 1]
}
# Mean score of each group. Add age groups to keyby to compare at equal age
means <- dt[, .(score = sum(weight * score) / sum(weight)), keyby = group]
means
```

## Reading the result

Compare only groups that share the same cut-offs. [With the quartiles of its own sample, each sample has a mean score of about a quarter of the number of biomarkers, whatever its health.]{C18} [Scores rise with age]{C30}, so compare people of the same age. A difference divided by the rise per year of age becomes a number of years.

## Typical mistakes

- Calling a score a measure of stress. [Genes, diet, alcohol, tobacco and exercise contribute to the same values.]{C5}
- Using separate cut-offs for women and men in a comparison of women and men. This removes most of the difference.
- Passing over medicines. [Studies treat them in different ways]{C20}, so name your rule.
- [Counting a missing value as no risk.]{C29} The score is then too low if the value was high.

## In a paper

For each person, we counted how many of five biomarkers (CRP, resting pulse, HDL cholesterol, waist-to-height ratio, HbA1c) lay in the quarter of the whole sample with the highest risk. Women and men share the cut-offs. People treated for diabetes count as high risk for HbA1c. None of the five is a primary mediator, so we speak of biological risk. We compare groups at equal age and repeat the analysis with clinical limits.

## References

S2 S5 S6
