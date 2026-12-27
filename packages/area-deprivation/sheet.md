## Question

How deprived is a place, and how does health differ between more and less deprived places?

## You need

A published index, with data from before the outcome (same years for a description), and each person's home area: small areas as a proxy for people. [The authors of the GISD prefer socioeconomic indices to explain health, and wider ones for the need for care.]{C68}

## You get

A score, a rank or a fifth for each area. It describes the place: [people with and without deprivation live in every fifth.]{C27}

## Another method

If you know the income or education of the people themselves, use that. [Areas hide differences between the people in them, and more so the larger they are.]{C29} To ask whether the place matters in addition, put index and personal data into one multilevel model, a regression that separates differences between areas from those between their people.

## Formula

$$S_a = \sum_{d} w_d\, D_{ad}$$

$S_a$ is the score of area $a$, $D_{ad}$ its value in domain $d$, such as income or work, and $w_d$ the weight of the domain. A simple recipe:

1. Turn each indicator $x$ so that high values mean deprivation, and standardise it: $z = {(x - \bar{x}) / s}$, with mean and standard deviation of all areas.
2. Average the z-scores of a domain ([the GISD weights them by a principal component analysis]{C15}). Rescale the averages from 0 (least) to 1 (most deprived area).
3. Add the domains with their weights. [Every weighting is a value judgement, equal weights included.]{C9}

## In R

```r
# dt: data.table, one row per area (code: area), nothing missing. High values of
# all indicators mean deprivation. Turn others: dt[, low_income := -log(income)]
domains <- list(income = c("low_income", "debt"),
  work = c("unemployment", "low_earnings"))
w <- c(income = 0.5, work = 0.5)
dt[, score := 0]
for (d in names(domains)) {
  # Mean z-score of the domain, rescaled from 0 to 1, times its weight
  dt[, z := rowMeans(scale(.SD)), .SDcols = domains[[d]]]
  dt[, score := score + w[[d]] * (z - min(z)) / (max(z) - min(z))]
}
# Fifths of the areas (not of the people): 5 is the most deprived
dt[, fifth := ceiling(5 * frank(score) / .N)]
# Link own or published fifths to people (columns: area as text, outcome)
people[dt, on = "area", fifth := i.fifth]
people[, .(people = .N, outcome = mean(outcome)), keyby = fifth]
# Fifth 5 minus fifth 1 with interval: second row. Each area is one block
library(survey)
outer <- people[fifth %in% c(1, 5)]
design <- svydesign(ids = ~area, weights = ~1, data = outer)
gap <- svyglm(outcome ~ I(fifth == 5), design)
cbind(estimate = coef(gap), confint(gap))
```

## Reading the result

[Ranks do not say by how much areas differ]{C20}, and a score of 0.6 is not twice the deprivation of 0.3. Look up the direction: [fifth 5 is the most deprived in studies with the German GISD, tenth 1 in the English index.]{C53} Name the distance: a gap from score 0 to 1 is larger than one between the outer fifths. [If a score is rescaled every year, as in the GISD, a lower one in a later year need not mean less deprivation.]{C22}

## Typical mistakes

- [Concluding from areas to individuals.]{C28} Write "people living in deprived districts".
- [Explaining health with an index that contains health]{C31}, such as the English one. Show the result without this domain as well.
- [Comparing scores or fifths of two countries.]{C24}
- Taking a fifth of the areas for a fifth of the people.

## In a paper

We assigned each person the fifth of their home municipality in the German Index of Socioeconomic Deprivation (GISD, release 2026, values of 2022), as a proxy for the social position that our data lack. Fifth 5 contains the most deprived fifth of all municipalities. [The index combines education, employment and income with equal weight and contains no health indicators.]{C15} The gap between fifth 5 and fifth 1 has a 95 per cent interval with municipalities as clusters. We repeated the analysis with districts. The results compare people by where they live and do not show the effect of their own income.

## References

S3 S4 S2
