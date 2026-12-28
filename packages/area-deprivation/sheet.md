## Question

How deprived is a place, and how does health differ between more and less deprived places?

## You need

An index or indicators for every area, from before the outcome (same years to describe a gap). Each person's home area, a small one if the index replaces their social position. [To explain health, the authors of the GISD prefer socioeconomic indices, and for care needs those with more domains.]{C68}

## You get

A score, a rank or a fifth for each area. It describes the place: [people with and without deprivation live in every fifth.]{C27}

## Another method

If you know the income or education of the people themselves, use that. [Areas hide differences between their people.]{C29} Does the place matter in addition? Put both into a multilevel model. One number for the gradient: the [slope index](primer:slope-and-relative-index-of-inequality), or the [concentration index](primer:concentration-index) with the most deprived areas first.

## Formula

$$S_a = \sum_{d} w_d\, D_{ad}$$

$S_a$ is the score of area $a$, $D_{ad}$ its value in domain $d$, such as income or employment, and $w_d$ its weight. Four steps:

1. Choose indicators that mean a lack of resources.
2. Align them: high means deprived.
3. One scale: $z = {(x - \bar{x}) / s}$, mean and standard deviation of all areas.
4. Weight and add: average the z-scores of a domain ([the GISD weights them by a principal component analysis]{C15}), rescale the averages from 0 (least) to 1 (most deprived area), and add the domains with their weights. [Every weighting is a value judgement, equal weights included.]{C9}

## In R

```r
# dt: data.table, one row per area (code: area), nothing missing. High values of
# all indicators mean deprivation. Turn others: dt[, low_income := -log(income)]
domains <- list(income = c("low_income", "debt"),
  employment = c("unemployment", "low_earnings"))
w <- c(income = 0.5, employment = 0.5)
dt[, score := 0]
for (d in names(domains)) {
  # Mean z-score of the domain, rescaled from 0 to 1, times its weight
  dt[, z := rowMeans(scale(.SD)), .SDcols = domains[[d]]]
  dt[, score := score + w[[d]] * (z - min(z)) / (max(z) - min(z))]
}
# Fifths of the areas (not of the people): 5 is the most deprived
dt[, fifth := ceiling(5 * frank(score) / .N)]
# A published index: start here, with its table as dt (columns area and fifth).
# people: area as text, outcome, weight (1 if none). Blocks for the interval are
# districts (not Germany? block = area). Fifths 1 and 5 need 10 or more blocks
people[dt, on = "area", `:=`(fifth = i.fifth, block = substr(area, 1, 5))]
people[, .(blocks = uniqueN(block), people = .N,
  outcome = weighted.mean(outcome, weight)), keyby = fifth]
library(survey)  # fifth 5 minus fifth 1 stands in the second row
design <- svydesign(ids = ~block, weights = ~weight,
  data = people[fifth %in% c(1, 5)])
gap <- svyglm(outcome ~ I(fifth == 5), design)
cbind(estimate = coef(gap), confint(gap))
```

## Reading the result

[Ranks do not say by how much areas differ]{C20}, and a score of 0.6 is not twice the deprivation of 0.3. Look up the direction: [fifth 5 is the most deprived in studies with the German GISD, tenth 1 in the English index.]{C53} Name the distance: a gap from score 0 to 1 is larger than one between the outer fifths. [The GISD is rescaled every year, so a lower score in a later one need not mean less deprivation.]{C22}

## Typical mistakes

- [Concluding from areas to individuals.]{C28} Write "people living in deprived districts".
- [Explaining health with an index that contains health]{C31}, such as the English one. Show the result without it as well.
- [Comparing scores or fifths of two countries.]{C24}
- Taking a fifth of the areas for a fifth of the people.

## In a paper

We assigned each person the fifth of their home municipality in the German Index of Socioeconomic Deprivation (GISD, release 2026, year 2022), as a proxy for social position, which our data lack. Fifth 5 is the most deprived. [The index combines education, employment and income with equal weight and contains no health indicators.]{C15} The gap between fifth 5 and fifth 1 has a 95 per cent confidence interval with districts as clusters. We repeated the analysis with the fifth of the home district. The results compare people by where they live and say nothing on their own income.

## References

S3 S4 S2
