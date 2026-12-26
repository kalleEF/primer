## Question

How deprived is a place compared with other places, and how does health differ between people in more and in less deprived places?

## You need

A published index for areas of a suitable size and year, and the home area of each person. To build an index yourself: [indicators that are current, reliable and collected in the same way for all areas]{C84}.

## You get

A score, a rank or a fifth for each area. It describes the place: [people with and without deprivation live in every fifth.]{C27}

## Another method

If you know the income or education of the people themselves, use that. [Areas hide differences between the people in them, and more so the larger they are.]{C29} To ask whether the place matters in addition, put the index and the data on the people into one model.

## Formula

$$S_a = \sum_{d} w_d\, D_{ad}$$

$S_a$ is the score of area $a$, and $D_{ad}$ its value in domain $d$, such as income or work.

1. Turn each indicator $x$ so that a high value means deprivation, and standardise it: $z = {(x - \bar{x}) / s}$, with the mean $\bar{x}$ and the standard deviation $s$ of all areas.
2. Average the z-scores of a domain, and rescale the averages from 0 for the least to 1 for the most deprived area. This gives $D_{ad}$.
3. Add the domains with the weights $w_d$. [Every weighting is a value judgement, equal weights included.]{C9} The lines below also rescale the sum from 0 to 1.

## In R

```r
# dt: one row per area. High values of all indicators have to mean deprivation,
# so turn others round first, for example dt[, low_income := -income]
domains <- list(income = c("low_income", "debt"),
  work = c("unemployment", "low_earnings"))
dt[, score := 0]
for (columns in domains) {
  # Mean z-score of the domain, rescaled from 0 to 1, added with equal weight
  dt[, z := rowMeans(scale(.SD)), .SDcols = columns]
  dt[, score := score + (z - min(z)) / (max(z) - min(z))]
}
dt[, score := (score - min(score)) / (max(score) - min(score))]
# Fifths of the areas: 5 is the most deprived. Each has the same number of areas
dt[, fifth := ceiling(5 * frank(score) / .N)]
fifths <- dt[, .(areas = .N, score = mean(score)), keyby = fifth]
fifths
```

## Reading the result

[Ranks say which of two areas is more deprived and leave open by how much.]{C20} Look up the direction: [fifth 5 is the most deprived in studies with the German GISD, tenth 1 in the English index.]{C53} [If a score is rescaled every year, as in the GISD, a lower score in a later year need not mean less deprivation.]{C22}

## Typical mistakes

- [Concluding from areas to individuals.]{C28} Write "people living in deprived districts".
- [Explaining health with an index that contains health.]{C31} Show the result without this domain as well.
- [Comparing scores or fifths of two countries.]{C24}
- Taking a fifth of the areas for a fifth of the people.

## In a paper

We gave each person the fifth of the German Index of Socioeconomic Deprivation (release 2026, values of 2022) of the home municipality, as a stand-in for their own social position, which our data do not contain. Fifth 5 contains the most deprived fifth of all municipalities. [The index contains no health indicators.]{C15} The results compare people by where they live. They do not show the effect of a person's own income.

## References

S3 S4 S2
