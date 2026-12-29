import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/absolute-and-relative-inequality/"; P = "/home/claude/work/v16/p/abs/"
edit(D + "explainer.md", [
 ("Of 100 people with low income, four times as many are affected beyond the level of the others, although the relative gap is the same.", "Of 100 people with low income, four times as many are affected beyond the level of the others in the second country as in the first, although the relative gap is the same."),
 ("Between these two cases lies a corridor in which the difference falls and the ratio rises.", "Between these two cases lies a wedge in which the difference falls and the ratio rises."),
 ("This is the same corridor in the other direction.", "This is the same wedge in the other direction."),
 ("[Across 43 countries with low and middle incomes, the ratio tended to be larger where an outcome was rarer. Still, there were countries with comparatively few deaths of children and a small ratio.]{C35}", "[Tanja Houweling and colleagues (2007) compared 43 countries with low and middle incomes. The ratio tended to be larger where an outcome was rarer. Still, there were countries with comparatively few deaths of children and a small ratio.]{C35}"),
 ("[Tanja Houweling and colleagues (2007) warn against choosing the side by habit.", "[Houweling and colleagues warn against choosing the side by habit."),
 ("Vaccinated: rich divided by poor gives 1.06 in A and 1.20 in B, so B has the larger inequality. Unvaccinated: poor divided by rich gives 10 ÷ 5 = 2.0 in A and 50 ÷ 40 = 1.25 in B, so now it is A.", "Poor divided by rich, as always in this primer. Vaccinated: 90 ÷ 95 = 0.95 in A and 50 ÷ 60 = 0.83 in B. The second lies further from 1, so B has the larger inequality. Unvaccinated: 10 ÷ 5 = 2.0 in A and 50 ÷ 40 = 1.25 in B, so now it is A."),
 ('''A survey has five levels of education. Fix two groups for a report before you look at the last column. Then compare your result with the pair that gives the largest gap.

| Education | Share of the adults | Smokers |
| :-- | --: | --: |
| No certificate | 4% | 45% |
| Lower school certificate | 26% | 36% |
| Vocational training | 40% | 28% |
| Upper school certificate | 12% | 22% |
| Degree | 18% | 14% |
+++
One good plan joins''', '''A report on smoking is planned. The survey has five levels of education, and so far you only know their sizes. Which two groups do you compare, and why? Decide before you open the answer.

| Education | Share of the adults |
| :-- | --: |
| No certificate | 4% |
| Lower school certificate | 26% |
| Vocational training | 40% |
| Upper school certificate | 12% |
| Degree | 18% |
+++
The shares of smokers are, from the first to the last row, 45, 36, 28, 22 and 14 per cent. One good plan joins'''),
])
edit(D + "case.md", [
 ("An arrow parallel to the grey line keeps the difference, and one that points at the lower left corner of a full map keeps the ratio.", "An arrow parallel to the grey line keeps the difference. An arrow that follows a line from the lower left corner, where both rates are 0, keeps the ratio. The thin line shows this for Scotland."),
 ("Three arrows on a map. The horizontal axis shows deaths per 100,000 men with high education, the vertical axis men with low education.", "Three arrows on a map with both axes from 0. The horizontal axis shows deaths per 100,000 men with high education, the vertical axis men with low education."),
 ("and Scotland from 841 and 1522 to 605 and 1107.]", "and Scotland from 841 and 1522 to 605 and 1107, almost along a thin line from the corner on which the ratio is 1.81.]"),
 ("The intervals of Scotland are much wider than those of Switzerland, because fewer people were followed.", "The intervals of Scotland are much wider than those of Switzerland, which points to fewer deaths in its data."),
])
c = open(D + "case.md").read()
import re
for name in ("Finland", "Switzerland", "Scotland", "Lithuania"):
    row = [l for l in c.split("\n") if l.startswith(f"| {name} |")][0]; cells = row.split(" | "); assert len(cells) == 5, cells
    new = " | ".join(cells[:3] + [x.replace("{C24}", "{C39}") for x in cells[3:]]); c = c.replace(row, new)
open(D + "case.md", "w").write(c)
edit(D + "practice/practice.Rmd", [
 ("[The ministry allows everybody to use and pass on the data, if the source is named and the content is not distorted.]{.C32}", "[The ministry allows everybody to use and pass on the data, if the source and the date of the last update are named and the content is not distorted.]{.C32}"),
 ('''In both years, the men with low education are three years older on average than those with high education. Does this change the comparison? A model with age groups compares men of the same age.

```{r same-age}
# Four age groups, added to the design. In the model, the coefficient of low now compares men
# in the same age group.
design <- update(design, ages = cut(age, c(24, 34, 44, 54, 64)))
same_age <- svyglm(smokes_daily ~ low * factor(year) + ages * factor(year), design = design)

# The difference in 2012, and its change until 2023, in percentage points
100 * coef(same_age)[c("low", "low:factor(year)2023")]
100 * confint(same_age)["low:factor(year)2023", ]
```

At the same age, the difference is 18.3 points in 2012, and its change until 2023 is 0.0 points (−4.4 to 4.3). Among men, age makes little difference here. In the first task, it does.
''', '''In both years, the men with low education are three years older on average than those with high education. Does this change the comparison? First look at the gap in each age group.

```{r by-age}
# Four age groups. (24,34] means older than 24 and up to 34.
outer_men[, ages := cut(age, c(24, 34, 44, 54, 64))]

# Daily smokers in per cent, with low and high education side by side, and the gap in points
by_age <- outer_men[, .(smokers = 100 * weighted.mean(smokes_daily, weight)),
  keyby = .(year, ages, education)]
by_age <- dcast(by_age, year + ages ~ education, value.var = "smokers")
by_age[, gap := low - high]
by_age
```

In both years, the gap is more than 20 points among the younger men and 10 or less among the oldest. So the gap for everybody depends on how many older men a group has. [Standardisation for age](primer:age-standardisation) removes this: it gives all four groups the same ages.

```{r same-age}
# The standard: the ages of all these men, both years together
design <- update(design, ages = cut(age, c(24, 34, 44, 54, 64)))
standard <- svytable(~ages, design)

# New weights, so that both groups have these ages in both years
same_ages <- svystandardize(design, by = ~ages, over = ~low + year, population = standard)

# The model from above. The difference in 2012, and its change until 2023, in percentage points
same_age <- svyglm(smokes_daily ~ low * factor(year), design = same_ages)
100 * coef(same_age)[c(2, 4)]
100 * confint(same_age)[4, ]
```

With the same ages, the difference is 17.0 points in 2012, and its change until 2023 is 1.8 points (−2.6 to 6.2). Among men, age makes little difference here. In the first task, watch what it does among women.
'''),
 ("Calculate both measures for women, the change of the ratio with its interval, and the change of the difference at the same age.", "Calculate both measures for women, the change of the ratio with its interval, and the change of the difference with the same ages in all groups."),
 ('''# Change of the difference in points, among women of the same age group
design_women <- update(design_women, ages = cut(age, c(24, 34, 44, 54, 64)))
model_age <- svyglm(smokes_daily ~ low * factor(year) + ____, design = design_women)
same_age_women <- 100 * c(coef(model_age)[["low:factor(year)2023"]],
  confint(model_age)["low:factor(year)2023", ])
same_age_women
''', '''# Change of the difference in points, if both groups had the same ages in both years
design_women <- update(design_women, ages = cut(age, c(24, 34, 44, 54, 64)))
same_ages_women <- svystandardize(design_women, by = ~ages, over = ____,
  population = svytable(~ages, design_women))
model_age <- svyglm(smokes_daily ~ low * factor(year), design = same_ages_women)
same_age_women <- 100 * c(coef(model_age)[[4]], confint(model_age)[4, ])
same_age_women
'''),
 ("with its interval, as three numbers in `change_exercise`: estimate, lower and upper limit.", "with its interval, as three numbers in `change_exercise`: estimate, lower and upper limit. Give shares here as well, such as 0.05 for 5 points."),
 ("- If the survey has drawn areas or clinics first, name the column in `my_cluster`. Without it, the intervals are too narrow.\n", "- If the survey has drawn areas or clinics first, name the column in `my_cluster`. Without it, the intervals are too narrow.\n- If the same people answered at both times (a panel), name the column with their number in `my_cluster`, and write `my_panel <- TRUE`.\n"),
 ('my_cluster <- NULL\n\n# The two groups', 'my_cluster <- NULL\n\n# TRUE if the same people were asked at both times\nmy_panel <- FALSE\n\n# The two groups'),
 ('design <- svydesign(ids = ~cluster, strata = ~time, weights = ~weight, data = dt, nest = TRUE)\n\n# Shares of both groups', '''
# Two separate samples, or one sample that was asked twice
if (my_panel) {
  design <- svydesign(ids = ~cluster, weights = ~weight, data = dt)
} else {
  design <- svydesign(ids = ~cluster, strata = ~time, weights = ~weight, data = dt, nest = TRUE)
}

# Shares of both groups'''),
])
edit(D + "practice/solutions.R", [('''# Change of the difference in points, among women of the same age group
design_women <- update(design_women, ages = cut(age, c(24, 34, 44, 54, 64)))
model_age <- svyglm(smokes_daily ~ low * factor(year) + ages * factor(year),
  design = design_women)
same_age_women <- 100 * c(coef(model_age)[["low:factor(year)2023"]],
  confint(model_age)["low:factor(year)2023", ])
same_age_women
''', '''# Change of the difference in points, if both groups had the same ages in both years
design_women <- update(design_women, ages = cut(age, c(24, 34, 44, 54, 64)))
same_ages_women <- svystandardize(design_women, by = ~ages, over = ~low + year,
  population = svytable(~ages, design_women))
model_age <- svyglm(smokes_daily ~ low * factor(year), design = same_ages_women)
same_age_women <- 100 * c(coef(model_age)[[4]], confint(model_age)[4, ])
same_age_women
''')])
edit(D + "practice/second_route.R", [('''# The difference at the same age: weighted least squares with columns for the age groups, solved by
# the normal equations, once for each year
at_same_age <- function(one_year) {
  d <- people[people$sex == "female" & people$year == one_year &
    people$education %in% c("low", "high") & !is.na(people$smokes_daily), ]

  # Columns: level, low education, and three of the four age groups
  x <- cbind(1, d$education == "low", d$age >= 35 & d$age < 45, d$age >= 45 & d$age < 55,
    d$age >= 55)
  solve(crossprod(x, x * d$weight), crossprod(x, d$weight * d$smokes_daily))[2, 1]
}
same_age <- 100 * (at_same_age(2023) - at_same_age(2012))
''', '''# The difference with the same ages: share of smokers in each cell of year, education and age group
d <- people[people$sex == "female" & people$education %in% c("low", "high") &
  !is.na(people$smokes_daily), ]
group <- findInterval(d$age, c(25, 35, 45, 55))
cells <- list(d$year, d$education, group)
cell_shares <- tapply(d$weight * d$smokes_daily, cells, sum) / tapply(d$weight, cells, sum)

# Average over the age groups, with the ages of all these women as weights
ages <- tapply(d$weight, group, sum) / sum(d$weight)
even <- apply(cell_shares, c(1, 2), function(s) sum(s * ages))
same_age <- 100 * ((even["2023", "low"] - even["2023", "high"]) -
  (even["2012", "low"] - even["2012", "high"]))
'''), ('"Change of the difference at the same age",', '"Change of the difference with the same ages",')])
edit(D + "sheet.md", [
 ("[The interval of the ratio is calculated on the log scale.]{C14} These formulas need two independent samples.", "[The interval of the ratio is calculated on the log scale.]{C14} From a published interval of a ratio: SE = (ln upper − ln lower) ÷ 3.92. [These formulas need two independent samples.]{C20} The change between two years adds the squared SE of both years."),
 ("two[, worse := as.numeric(group == \"low\")]  # 1: worse off\ndesign <- svydesign(", "two[, worse := as.numeric(group == \"low\")]  # 1: worse off\n# The same people in both years (a panel): ids = ~person, without strata\ndesign <- svydesign("),
 ("- Groups of different age: add age to the model, or [standardise](primer:age-standardisation).", "- Groups of different age: [standardise both](primer:age-standardisation), or compare within age groups."),
])
edit(D + "tutor.md", [
 ("- **women:** a ratio of 0.62 means high divided by low education. If `change_women` is 0.19, `exp()` is missing.\n", '''- **women:** a ratio of 0.62 means high divided by low education. If `change_women` is 0.19, `exp()` is missing. If the last value is 0.95, the ages have not been made equal. A model with age groups as further variables gives 0.45 or −2.71, depending on whether age is multiplied by the year. It assumes the same gap at every age, and the table by age shows that this is not so. Ask: which women were older in 2012, and how often did they smoke? From 55 to 64, it was 13 per cent with low and 19 with high education, from 25 to 34 it was 41 and 20.
- **Why standardise in place of adding age to the model?** The gap differs between the age groups. Standardisation says openly which ages count how much. The model chooses weights of its own, and they differ between the years.
'''),
 ("then both models of the change.", "then both models of the change, `by_age` (one row per year and age group), `standard` (the common ages), `same_ages` (the design with new weights) and `same_age`."),
 ("- **Own data:** most errors", "- **Own data:** if the same people were asked twice, `my_panel` has to be TRUE and `my_cluster` the number of the person. Otherwise, the interval of the change is usually too wide. Most errors"),
 ("The numbers of the practice are not adjusted for age: among people aged 25 to 64, those with low education are older on average.", "In the practice, only the step \"The same age\" and the last number of the first task take age into account. All other numbers compare people from 25 to 64 as they are, and those with low education are older on average."),
])
edit(P + "toy.html", [
 ('<span><svg viewBox="0 0 30 8" aria-hidden="true"><path class="way" d="M0 4H30"/></svg>way from the first to the second place</span>', '<span class="compared"><svg viewBox="0 0 30 8" aria-hidden="true"><path class="way" d="M0 4H30"/></svg>way from the first to the second place</span>'),
 ('<span><svg viewBox="0 0 30 8" aria-hidden="true"><rect class="zone" width="30" height="8"/></svg>smaller difference, larger ratio</span>', '<span class="compared"><svg viewBox="0 0 30 8" aria-hidden="true"><rect class="zone" width="30" height="8"/></svg>smaller difference, larger ratio</span>'),
 ("Move the dot, or use the fields below, and watch both measures and the ratio of the healthy.\",", "Move the dot, or use the fields below, and watch both measures and the ratio of the healthy. In the experiments, both lines stay at the first place, so that you see what has changed.\","),
 ("  const hidden = secret(\"ratio\");\n  if (other && !hidden) {", "  const hidden = secret(\"ratio\");\n  // The legend names the way and the wedge only while they are drawn\n  for (const entry of document.querySelectorAll(\".compared\")) entry.hidden = !other || hidden;\n  if (other && !hidden) {"),
])
edit(P + "figures.py", [
 ('m = Map(640, 500, 1100, 1800, x0=400, y0=900)', 'm = Map(640, 540, 1180, 1800)'),
 ('m.axes([400, 600, 800, 1000], [900, 1200, 1500, 1800],', 'm.axes([0, 200, 400, 600, 800, 1000], [0, 300, 600, 900, 1200, 1500, 1800],'),
 ('m.line(900, 900, 1100, 1100, stroke=GREY, stroke_width=1.5); m.text(1000, 1000, "no inequality", dx=-10, dy=-10, anchor="end", fill=GREY)', 'm.line(0, 0, 1180, 1180, stroke=GREY, stroke_width=1.5); m.text(900, 900, "no inequality", dx=10, dy=24, fill=GREY)\nr = 1522 / 841; m.line(0, 0, 1800 / r, 1800, stroke=INK, stroke_width=1.2, stroke_dasharray="2 4"); m.text(330, 330 * r, "ratio 1.81", dx=-12, dy=-4, anchor="end")'),
])
edit(P + "build.py", [
 ('("Waiting became rarer in both groups. The difference fell to 12 points, and the ratio rose to 3.0.", True, "Yes. The sentence gives the level and both measures, and leaves the judgement to the readers."),', '("Waiting became rarer, 18 and 6 per cent are left. The difference fell to 12 points, the ratio rose to 3.0.", True, "Yes. The sentence gives the level and both measures, and leaves the judgement to the readers."),'),
 ("The lowest group holds 40 per cent of the adults in A and 4 per cent in B. What follows?", "Both regions have the same number of adults. The lowest group holds 40 per cent of them in A and 4 per cent in B. What follows?"),
 ('p.claim("C24", "number", "Men, low against high education, deaths per 100,000 person-years, 1990-94 and 2005-09. Difference: Finland 658 and 667, Switzerland 688 and 557, Scotland 681 and 502, Lithuania 569 and 1722. Ratio: Finland 1.66 and 2.06, Switzerland 1.86 and 2.10, Scotland 1.81 and 1.83, Lithuania 1.56 and 2.89.", [("S1", "Table 1")])',
  'p.claim("C24", "number", "Men, low minus high education, deaths per 100,000 person-years with 95 per cent intervals, 1990-94 and 2005-09. Finland 658 (631 to 683) and 667 (647 to 686), Switzerland 688 (663 to 712) and 557 (531 to 585), Scotland 681 (542 to 821) and 502 (419 to 580), Lithuania 569 (521 to 618) and 1722 (1667 to 1776).", [("S1", "Table 1")])\np.claim("C39", "number", "Men, ratio of the death rates with low and with high education, with 95 per cent intervals, 1990-94 and 2005-09. Finland 1.66 (1.62 to 1.70) and 2.06 (2.02 to 2.11), Switzerland 1.86 (1.82 to 1.90) and 2.10 (2.03 to 2.17), Scotland 1.81 (1.56 to 2.15) and 1.83 (1.64 to 2.04), Lithuania 1.56 (1.49 to 1.63) and 2.89 (2.79 to 3.00).", [("S1", "Table 1")])'),
 ('the second one that of the step \\"The same age\\"."],', 'the second one the same. For equal ages, the new weights are made separately for each group in each year, as in the step \\"The same age\\"."],'),
 ('c("Change of the difference at the same age", "same_age_women[[1]]", "three numbers in `same_age_women`, in percentage points", -2.708873, 0.01, [(0.9494889, "This is the change without age. The model needs the age groups."), (-0.02708873, "Multiply by 100 for percentage points.")])],',
  'c("Change of the difference with the same ages", "same_age_women[[1]]", "three numbers in `same_age_women`, in percentage points", -0.059659, 0.01, [(0.9494889, "This is the change without equal ages. Use the standardised design in the model."), (0.452, "This comes from a model with age groups as further variables. It assumes the same gap at every age. Use svystandardize()."), (-2.708873, "This comes from a model with age groups as further variables. It assumes the same gap at every age. Use svystandardize().")])],'),
 ("At the same age, the picture turns round: the difference falls by 2.7 points, with an interval from −6.9 to 1.4. In 2012, women with low education were 7 years older than those with high education, and older women of that time had rarely smoked. This hid a part of the gap. A report should give the numbers at the same age, and say that the data show no clear change.", "With the same ages, the small rise of the difference disappears: it is 8.6 points in both years, a change of −0.1 points (−4.2 to 4.1). In 2012, women with low education were 7 years older than those with high education. Among women from 55 to 64, 13 per cent smoked daily with low and 19 with high education, among those from 25 to 34 it was 41 and 20 per cent. So the many older women hid a part of the gap of 2012. A report should give the numbers with the same ages, and say that the data show no clear change of the difference."),
 ('(0.5732325, "This is the logarithm of the ratio of both ratios. The difference needs the linear model, without a family.")]),\n   c("Upper limit of its interval", "change_exercise[[3]]", "three numbers in `change_exercise`", 0.1696637, 0.0008)],', '(0.5732325, "This is the logarithm of the ratio of both ratios. The difference needs the linear model, without a family."), (12.25695, "This is right in percentage points. The task asks for shares, so divide by 100.")]),\n   c("Upper limit of its interval", "change_exercise[[3]]", "three numbers in `change_exercise`", 0.1696637, 0.0008, [(16.96637, "This is right in percentage points. The task asks for shares, so divide by 100.")])],'),
])
j = open(D + "practice/data.json").read()
old = "Source: INE and Ministerio de Sanidad, ENSE 2011-2012 and ESdE 2023, retrieved on 29 December 2026."
assert j.count(old) == 1; open(D + "practice/data.json", "w").write(j.replace(old, "Source: INE and Ministerio de Sanidad, ENSE 2011-2012 and ESdE 2023, from the R package enseResp, last changed on 3 June 2026, retrieved on 29 December 2026."))
