import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/absolute-and-relative-inequality/"; P = "/home/claude/work/v16/p/abs/"
edit(D + "practice/practice.Rmd", [
 ("People in the same area resemble each other, and this can make intervals wider. The public file of 2023 does not say who lives in the same area, so this step has to ignore it. For 2012, the areas are known, and they change the limits of the difference by less than a tenth of a point.",
  "People in the same area resemble each other, and this can make intervals wider. The public file of 2023 does not say who lives in the same area, so this step has to ignore it. For 2012, the author knew the areas and compared both ways: with them, the interval of the difference runs from 13.8 to 20.0 points, and without them as well."),
 ("# The two years, connected by an arrow\nend <- gap[year == 2023]\narrows(100 * start$high, 100 * start$low, 100 * end$high, 100 * end$low, length = 0.1, lwd = 2)\npoints(100 * gap$high, 100 * gap$low, pch = 19, cex = 1.3)\ntext(100 * gap$high, 100 * gap$low, gap$year, pos = 4)",
  "# An arrow in another colour from 2012 to 2023. It ends a little before the second point.\nend <- gap[year == 2023]\nreach <- 0.88\narrows(100 * start$high, 100 * start$low,\n  100 * (start$high + reach * (end$high - start$high)),\n  100 * (start$low + reach * (end$low - start$low)), length = 0.1, lwd = 3, col = \"firebrick\")\n\n# The points and their years, the first on the right and the second on the left\npoints(100 * gap$high, 100 * gap$low, pch = 19, cex = 1.3)\ntext(100 * gap$high, 100 * gap$low, gap$year, pos = c(4, 2))"),
 ("The difference has changed by 0.7 points, with an interval from −3.6 to 4.9. The ratio has become 1.19 times as large, with an interval from 0.99 to 1.42. Chance could explain both changes, the second one only just. An honest sentence is therefore: \"The absolute gap changed little, the relative gap has probably grown, and chance cannot be excluded for either.\"",
  "The difference has changed by 0.7 points, with an interval from −3.6 to 4.9. The ratio has become 1.19 times as large, with an interval from 0.99 to 1.42. An honest sentence is therefore: \"The estimate of the absolute gap hardly moved, and the data allow a fall by 4 as well as a rise by 5 points. The relative gap points upwards, by 19 per cent (−1 to 42).\""),
 ("## Tasks {#tasks}\n\nSmoking has another history among women. Calculate both measures for women, and the change of the ratio with its interval.",
  """## The same age {#age}

In both years, the men with low education are three years older on average than those with high education. Does this change the comparison? A model with age groups compares men of the same age.

```{r same-age}
# Four age groups, added to the design. In the model, the coefficient of low now compares men
# in the same age group.
design <- update(design, ages = cut(age, c(24, 34, 44, 54, 64)))
same_age <- svyglm(smokes_daily ~ low * factor(year) + ages * factor(year), design = design)

# The difference in 2012, and its change until 2023, in percentage points
100 * coef(same_age)[c("low", "low:factor(year)2023")]
100 * confint(same_age)["low:factor(year)2023", ]
```

At the same age, the difference is 18.2 points in 2012 and hardly another one in 2023. Among men, age makes little difference here. In the first task, it does.

## Tasks {#tasks}

Smoking has another history among women. Calculate both measures for women, the change of the ratio with its interval, and the change of the difference at the same age."""),
 ("# Shares per year, and both measures\ngap_women <- women[, .(\n  low = sum(weight * smokes_daily * low) / sum(weight * low),\n  high = sum(weight * smokes_daily * (1 - low)) / sum(weight * (1 - low))\n), keyby = year]",
  "# Shares per year, side by side. Multiplying by low keeps the women with low education, because\n# low is 0 for the others. Multiplying by 1 - low keeps the others.\ngap_women <- women[, .(\n  low = sum(weight * smokes_daily * low) / sum(weight * low),\n  high = sum(weight * smokes_daily * (1 - low)) / sum(weight * (1 - low))\n), keyby = year]"),
 ("change_women <- exp(c(coef(model_women)[[4]], confint(model_women)[4, ]))\nchange_women\n```", "change_women <- exp(c(coef(model_women)[[4]], confint(model_women)[4, ]))\nchange_women\n\n# Change of the difference in points, among women of the same age group\ndesign_women <- update(design_women, ages = cut(age, c(24, 34, 44, 54, 64)))\nmodel_age <- svyglm(smokes_daily ~ low * factor(year) + ____, design = design_women)\nsame_age_women <- 100 * c(coef(model_age)[[\"low:factor(year)2023\"]],\n  confint(model_age)[\"low:factor(year)2023\", ])\nsame_age_women\n```"),
 ("Ten minutes are normal for this task.", "Then write two sentences for a report before you open the explanation. Ten to fifteen minutes are normal for this task."),
 ("The table with the shares belongs into every report. If one group has fewer than about ten people with the outcome at one point in time, trust neither interval of this comparison, and give the numbers of cases.",
  "The table with the shares belongs in every report. As a rule of thumb, trust neither interval if one group has fewer than about ten people with the outcome at one point in time, and give the numbers of cases. For rates with cases and person-years, use a Poisson model with the logarithm of the person-years as offset."),
])
edit(D + "practice/solutions.R", [
 ("change_women <- exp(c(coef(model_women)[[4]], confint(model_women)[4, ]))\nchange_women\n", "change_women <- exp(c(coef(model_women)[[4]], confint(model_women)[4, ]))\nchange_women\n\n# Change of the difference in points, among women of the same age group\ndesign_women <- update(design_women, ages = cut(age, c(24, 34, 44, 54, 64)))\nmodel_age <- svyglm(smokes_daily ~ low * factor(year) + ages * factor(year),\n  design = design_women)\nsame_age_women <- 100 * c(coef(model_age)[[\"low:factor(year)2023\"]],\n  confint(model_age)[\"low:factor(year)2023\", ])\nsame_age_women\n"),
])
edit(D + "sheet.md", [
 ("A yes/no outcome or a rate, and two groups chosen before the analysis. For intervals: standard errors, or single persons with weights and clusters.", "A yes/no outcome or a rate, and two groups chosen before the analysis. For intervals: standard errors, or single persons with weights and clusters. A rate with $D$ cases has a standard error of about rate ÷ $\\sqrt{D}$."),
 ("[The interval of the ratio is calculated on the log scale.]{C14}", "[The interval of the ratio is calculated on the log scale.]{C14} These formulas need two independent samples."),
 ("# dt: people, nothing missing. outcome: 0/1, group, year, weight, cluster\n# (without weights: weight 1; without clusters: cluster .I)\nlibrary(data.table); library(survey)\n", "# dt: people. outcome: 0/1, group, year, weight, cluster (weight 1 and\n# cluster .I if there are none)\nlibrary(data.table); library(survey)\nstopifnot(!anyNA(dt), all(dt$outcome %in% 0:1), all(dt$weight > 0))\n"),
 ("two <- dt[group %in% c(\"low\", \"high\")]        # your two groups\ntwo[, worse := as.numeric(group == \"low\")]    # 1: worse off, 0: better off\n", "two <- dt[group %in% c(\"low\", \"high\")]  # your two groups\ntwo[, worse := as.numeric(group == \"low\")]  # 1: worse off\n"),
 ("# Two years: change of the difference, and ratio of both ratios\nchange <- list(points = svyglm(outcome ~ worse * factor(year), design),\n  ratio = svyglm(outcome ~ worse * factor(year), design,\n    family = quasipoisson()))\n100 * c(change = coef(change$points)[[4]], confint(change$points)[4, ])\nexp(c(change = coef(change$ratio)[[4]], confint(change$ratio)[4, ]))",
  "# Exactly two years: change of the difference, and ratio of both ratios\nstopifnot(uniqueN(two$year) == 2)\nf <- outcome ~ worse * factor(year)\nm <- svyglm(f, design); r <- svyglm(f, design, family = quasipoisson())\n100 * c(change = coef(m)[[4]], confint(m)[4, ])\nexp(c(change = coef(r)[[4]], confint(r)[4, ]))"),
 ("- Choosing groups, side or measure after the result.", "- Choosing groups, side or measure after the result.\n- Groups of different age: add age to the model, or [standardise](primer:age-standardisation).\n- Intervals with fewer than about ten cases in a group."),
 ("with 95 per cent confidence intervals from linear and Poisson regression with sample weights.", "with 95 per cent confidence intervals from linear and Poisson regression with sample weights and design-based standard errors."),
])
edit(D + "tutor.md", [
 (" Low and Low add that a policy that wants the health of the poorest to improve fastest needs relative targets.", ""),
])
B = P + "build.py"
edit(B, [
 ('p.claim("C1", "fact", "In 1985, the World Health Organization introduced', 'p.claim("C1", "fact", "Reducing inequalities in health between socioeconomic groups is one of the great challenges for public health, even in the welfare states of Europe. In 1985, the World Health Organization introduced'),
 ('and both rise if it falls further behind."', 'and both rise if it falls further behind, as long as the order of the groups stays the same."'),
 ('("S5", "Methods, fourth paragraph")', '("S5", "Methods, fourth paragraph")') if False else ('p.claim("C18", "position", "Moonesinghe and Beckles hold that relative measures may be more useful if the question is whether a gap is being eliminated.', 'p.claim("C18", "position", "Moonesinghe and Beckles hold that absolute measures may be most useful for progress in reducing a gap, and relative ones for the question whether it is being eliminated.'),
 ('"The analyses by education cover the ages 35 to 79 years. All rates', '"The analyses by education cover the ages 35 to 79 years, with some exceptions. All rates'),
 ('Lithuania 569 and 1722. Ratio:', 'Lithuania 569 and 1722. Ratio:') if False else ('"Difference and ratio contain both rates: the rate of the group with high education is the difference divided by the ratio minus 1.', '"Difference and ratio of the same two rates contain both of them: the rate of the group with high education is the difference divided by the ratio minus 1.'),
 ('"The authors also calculated the relative and the slope index of inequality, which take the sizes of the groups into account. The patterns were similar."', '"The authors also calculated the relative and the slope index of inequality, which take the sizes of the groups into account. The patterns were similar, but the changes of both indices were often more favourable, because the group with low education had become smaller."'),
 ('For Lithuania, the authors lowered the first values, because its older data were known to overestimate inequality."', 'For Lithuania, the authors lowered the first values, because its older data were known to overestimate inequality, and deaths between 70 and 79 years are missing."'),
 ('[("S1", "Methods, section Data")])', '[("S1", "Methods, section Data, and Discussion, limitations")])'),
 ('[("S13", "legal notice of the Ministry of Health, www.sanidad.gob.es/avisoLegal")]', '[("S15", "legal notice, section on reuse")]'),
 ('# ---- statements', 'p.source("S15", "data", False, ["Ministerio de Sanidad"], 2026, "Aviso legal", "Ministerio de Sanidad", url="https://www.sanidad.gob.es/avisoLegal", read="part", used_for="The terms for the reuse of the Spanish survey data.", registry="Publisher page")\n\n# ---- statements'),
 # quiz
 ('("Damp homes are 18 per cent more frequent among tenants.", False,', '("The share is 18 per cent higher among tenants than among owners.", False,'),
 ('("Damp homes are 18 percentage points more frequent among tenants, and 2.5 times as frequent as among owners.", True,', '("The share is 18 percentage points higher among tenants.", True,'),
 ('("Damp homes are 250 per cent more frequent among tenants.", False,', '("The share is 250 per cent higher among tenants than among owners.", False,'),
 ('("Damp homes are 2.5 percentage points more frequent among tenants.", False,', '("The share is 2.5 percentage points higher among tenants.", False,'),
 ('two numbers for deaths of the heart:', 'two numbers for deaths from heart disease, both from the same rates:'),
 ('Difference and ratio together always contain both rates.', 'Difference and ratio of the same two rates always contain both of them.'),
 ('("The gap has grown, because the ratio rose from 2.5 to 3.0.", False,', '("The gap has grown: the ratio rose from 2.5 to 3.0, so people with low income fell further behind.", False,'),
 ('("The gap has shrunk, because the difference fell from 18 to 12 points.", False,', '("The gap has shrunk: the difference fell from 18 to 12 points, so the city has become more equal.", False,'),
 ('("Long waiting became rarer in both groups. The difference fell from 18 to 12 points, while the ratio rose from 2.5 to 3.0.", True,', '("Waiting became rarer in both groups. The difference fell to 12 points, and the ratio rose to 3.0.", True,'),
 ('("The gap is unchanged, because one measure rose and the other fell.", False,', '("The gap is unchanged: one measure rose and the other one fell, so that they cancel each other out.", False,'),
 ('(14.2, "You used the variance in place of the standard error, or forgot a root. Check: the standard errors of the two shares are 2.40 and 2.00 points.")', '(15.8, "You used the variances in place of the standard errors. Take the root of their sum: it is 0.0312, or 3.12 points.")'),
 ('Here, its interval runs from about 1.02 to 1.91, so chance alone is an unlikely explanation, although the two intervals overlap.', 'A published interval gives the standard error: (ln 1.9 − ln 1.2) ÷ 3.92 = 0.117 for 2005 and (ln 2.6 − ln 1.7) ÷ 3.92 = 0.108 for 2020. The interval of 1.4 then runs from about 1.02 to 1.91. It does not contain 1, so the data fit badly with an unchanged ratio, although the two intervals overlap.'),
 ('("Inequality is the same in both regions, and so is the number of people behind it.", False,', '("Inequality is the same in both regions, and so is the number of people behind it.", False,') if False else ('("The gap between the two groups is the same. In A, it concerns many more people, and in B, the lowest group may be a more extreme one.", True,', '("The gap is the same, but it concerns ten times as many people in A.", True,'),
 ('("The regions cannot be compared at all.", False,', '("The two regions cannot be compared, because their groups differ in size.", False,'),
 ('Both groups fell by nearly the same number of points, 15 and 10. This is 30 per cent of the higher and 50 per cent of the lower starting value. So the difference shrank and the ratio grew.', 'The group with low income fell by more points, 15 against 10, but by a smaller percentage, 30 against 50. So the difference shrank and the ratio grew.'),
 ('"In two groups, an outcome falls by the same number of percentage points. What is always true?"', '"Two groups have different shares of an outcome, and both fall by the same number of percentage points. What is always true?"'),
 ('("The size of the risk in at least one of the two groups.", True,', '("The size of the risk in one of the two groups", True,'),
 ('("The p value.", False,', '("The p value of the comparison of both groups", False,'),
 ('("The odds ratio.", False,', '("The odds ratio in place of the ratio of the risks", False,'),
 ('("The number of areas in the study.", False,', '("The number of areas and of people in the study", False,'),
 ('("Has the difference between the two groups changed since the last report?", False, "With both reports and the interval of the change, this can be answered.")', '("In which of the two fifths is the outcome more frequent?", False, "The two shares show it. The report can answer it.")'),
 # tasks
 ('"The formula is the one of the step \\"Has the gap changed?\\": the outcome on the left, low * factor(year) on the right."', '"The first model has the formula of the step \\"Has the gap changed?\\", the second one that of the step \\"The same age\\"."'),
 ('"low = 1 - low, high = 1 - high"', '"All men together are 1. Subtract the share of the smokers from it, in both columns."'),
 ('"The shares are sum(weight * no_exercise * low) / sum(weight * low) for low education, and the same with (1 - low) for high education. The change of a difference comes from the linear model, without exp()."', '"The first task shows how to put the shares of both groups side by side. The change of a difference comes from the linear model, without exp()."'),
 ('"Among women, daily smoking is rarer, and so is the gap: 13.2 per cent with high and 21.2 per cent with low education in 2023, a difference of 8.0 points and a ratio of 1.61. In 2012, it was 7.1 points and 1.33. The ratio became 1.21 times as large, with an interval from 0.99 to 1.47. Both measures point upwards, and chance could still explain the change."',
  '"Among women, daily smoking is rarer and the gap is smaller: 13.2 per cent with high and 21.2 per cent with low education in 2023, a difference of 8.0 points and a ratio of 1.61. In 2012, it was 7.1 points and 1.33, so both measures seem to point upwards. At the same age, the picture turns round: the difference falls by 2.7 points, with an interval from −6.9 to 1.4. In 2012, women with low education were 7 years older than those with high education, and older women of that time had rarely smoked. This hid a part of the gap. A report should give the numbers at the same age, and say that the data show no clear change."'),
 ('(1.4168014, "This is the limit for men.")])],', '(1.4168014, "This is the limit for men.")]),\n   c("Change of the difference at the same age", "same_age_women[[1]]", "three numbers in `same_age_women`, in percentage points", -2.708873, 0.01, [(0.9494889, "This is the change without age. The model needs the age groups."), (-0.02708873, "Multiply by 100 for percentage points.")])],'),
])
edit(D + "package.json", [
 ("\"The rates in the real-world example are recalculated from published differences and ratios with two decimals, so they are exact to about 1 per cent.\"", "\"The rates in the real-world example are recalculated from published differences and ratios with two decimals. For Finland, Switzerland, Scotland and Norway, they are exact to about 1 per cent. For the first years of Lithuania, this is not possible, because the authors corrected both measures.\""),
 ("\"The survey of 2023 was the first one with answers on the internet. How far this explains a change since 2011/12 is not known to the author.\"", "\"In 2023, people could answer on the internet, in 2011/12 interviewers visited everybody. How far this explains a change is not known to the author.\""),
 ("For men in 2011/12, the areas change the limits of the difference by less than a tenth of a point.", "For men in 2011/12, the author repeated the calculation with the areas, and the interval of the difference stayed the same (13.8 to 20.0 points)."),
])
edit(P + "toy.html", [
 ("The ratio says something else. In town A, the illness is 3.00 times as frequent in one group as in the other, in town B 1.50 times. The chances of a child depend more on the family in A, and more children pay for it in B.", "The ratio says something else. In town A, the illness is 3.00 times as frequent in one group as in the other, in town B 1.50 times. The two groups differ more in proportion in A, and more of 100 children are ill beyond the level of the other group in B."),
 ("      <span><svg viewBox=\"0 0 30 8\" aria-hidden=\"true\"><path class=\"guide\" d=\"M0 4H30\"/></svg>no inequality</span>\n", "      <span><svg viewBox=\"0 0 30 8\" aria-hidden=\"true\"><path class=\"guide\" d=\"M0 4H30\"/></svg>no inequality</span>\n      <span><svg viewBox=\"0 0 30 8\" aria-hidden=\"true\"><path class=\"way\" d=\"M0 4H30\"/></svg>way from the first to the second place</span>\n      <span><svg viewBox=\"0 0 30 8\" aria-hidden=\"true\"><rect class=\"zone\" width=\"30\" height=\"8\"/></svg>smaller difference, larger ratio</span>\n"),
 ("figure.line([[other.high, other.low], [now.high, now.low]], \"fit other\");", "figure.line([[other.high, other.low], [now.high, now.low]], \"way\");"),
 ("comment: \"You are in the wedge between the two lines. Here, one newspaper can report that the gap has shrunk and another one that it has grown.\"", "comment: \"Compared with 20 and 40 per cent, your place has a smaller difference and a larger ratio. One newspaper can report that the gap has shrunk, and another one that it has grown.\""),
 ("hint: \"Where on the map does a small step change the ratio most?\"", "hint: \"Where on the map does a small step change the ratio most? Half points are possible.\""),
 ("change({ high: within(a, { min: 1, max: 99 }), low: within(b, { min: 1, max: 99 }) })", "change({ high: within(a, { min: 0.5, max: 99.5, step: 0.5 }), low: within(b, { min: 0.5, max: 99.5, step: 0.5 }) })"),
])
