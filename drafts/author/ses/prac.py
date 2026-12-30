"""Second half of the practice on indices of socioeconomic status."""
P = "/home/claude/work/v16/draft/indices-of-socioeconomic-status/practice/practice.Rmd"
t = open(P).read()
def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a); t = t.replace(a, b)
sub("14,349", "14,331", 2)
sub("holds 14,331 people aged 25 to 64.\n", "holds 14,331 people aged 25 to 64. Another 96 did not answer a question on education, smoking or health and were left out.\n")
sub("TEXT_POINTS", """Row 2 shows the way: vocational education (2.24), an occupation with 23.6 points of ISEI (1.97) and an income in the upper part (5.5) add up to 9.71. The highest possible score is 21.""")
sub("TEXT_WHO", """Of 14,331 people, 12,623 have an index (88 per cent). The others lack a job, an income or both. Keep them in mind, the last task comes back to them.

From the lowest to the highest group, the share of smokers falls from 42 to 15 per cent, and dissatisfaction with health from 17 to 5 per cent. This is the kind of result that a health report shows.""")
sub("People with 10 to 12 points stand in the middle of the index. But they get there in different ways. We separate those with at least two points more for schooling than for income from those with the opposite profile.",
    "People with 10 to 12 points stand in the middle of the index. But they get there in different ways. We separate those with at least one and a half points more for education than for income from those with the opposite profile.")
sub("edu_points - income_points >= 2, \"more schooling\"", "edu_points - income_points >= 1.5, \"more education\"")
sub("income_points - edu_points >= 2, \"more income\"", "income_points - edu_points >= 1.5, \"more income\"")
sub("TEXT_ALT", "Pairs of bars for three profiles with the same score. Smoking: 26 per cent for even profiles, 15 for more education, 32 for more income. Dissatisfied with health: 9, 13 and 7 per cent.")
sub("TEXT_PROFILES", """All three groups have 11 points on average. Yet people with more income than education smoke twice as often as those with the opposite profile (32 against 15 per cent). With health, it is the other way round: 7 against 13 per cent are dissatisfied. The middle of the index holds people whose lives differ a lot. The group with more education has 201 people only, so its numbers are uncertain.

::: check
A report writes: "People with a medium status smoke less often than those with a low status." Which people does the sentence describe well, and which badly?
+++
It fits people whose education and income both lie in the middle. For people with little education and a high income, it is misleading: they have a medium score, and 32 per cent of them smoke, which is not far from the 42 per cent in the lowest group.
:::

## Index or parts? {#gradients}

Which measure shows the social gradient best? For a fair comparison, all four measures have to describe the same people, in the same unit. So we take only people with all three parts, and one [standard deviation](primer:occupational-status-and-prestige#use) as the unit.

```{r standardise}
# Only people with an index
complete <- people[!is.na(index)]

# Distance from the mean in standard deviations. x: values, w: weights
standardise <- function(x, w) {
  distance <- x - weighted.mean(x, w)
  distance / sqrt(weighted.mean(distance^2, w))
}
complete[, index_z := standardise(index, weight)]
complete[, edu_z := standardise(edu_points, weight)]
complete[, job_z := standardise(job_points, weight)]
complete[, income_z := standardise(income_points, weight)]

# Smoking along the index, among people of the same sex and age. The outcome is 0 or 1, so 100
# turns differences of shares into percentage points.
model <- lm(smokes ~ index_z + sex + age, data = complete, weights = weight)
100 * coef(model)[["index_z"]]
```

One standard deviation higher on the index goes along with 8.7 percentage points less smoking. Now the same for each part, and for dissatisfaction with health.

```{r gradients}
# reformulate() builds a formula from names, and sapply() repeats the step for each measure
measures <- c("index_z", "edu_z", "job_z", "income_z")
gradients <- function(d, outcome) {
  sapply(measures, function(m) {
    100 * coef(lm(reformulate(c(m, "sex", "age"), outcome), data = d, weights = weight))[[m]]
  })
}
rbind(smokes = gradients(complete, "smokes"),
  dissatisfied = gradients(complete, "dissatisfied"))
```

For smoking, education alone shows a steeper gradient (9.5 points) than the index (8.7). For dissatisfaction with health, income alone does (4.0 against 3.5). The index comes second both times, and nothing in its number tells which part stands behind it.

::: check
The index contains education. How can education alone show a steeper gradient in smoking than the index?
+++
The index adds two more parts. They also separate people who smoke about equally often, such as people with the same education and different incomes. These differences widen the scale and do not go along with much more or less smoking. So one standard deviation of the index carries less information on smoking than one of education.
:::

## How sure are we? {#intervals}

All measures come from the same people, so each new sample has to give the gradients and their differences together. The survey drew whole households, and the bootstrap does the same.

```{r intervals}
# For one table: smoking along index and education, health along index and income, and both
# differences (index minus part)
compare <- function(d) {
  s <- gradients(d, "smokes")
  h <- gradients(d, "dissatisfied")
  c(smokes_index = s[["index_z"]], smokes_education = s[["edu_z"]],
    smokes_difference = s[["index_z"]] - s[["edu_z"]],
    health_index = h[["index_z"]], health_income = h[["income_z"]],
    health_difference = h[["index_z"]] - h[["income_z"]])
}

# 200 new samples: draw households with repetition, and take all their people. A household that is
# drawn twice comes in twice, which data.table only does with allow.cartesian = TRUE.
households <- unique(complete$household)
setkey(complete, household)
set.seed(1)
draws <- replicate(200,
  compare(complete[.(sample(households, replace = TRUE)), allow.cartesian = TRUE]))

# Estimate, and limits of the middle 95 per cent
cbind(estimate = compare(complete), t(apply(draws, 1, quantile, probs = c(0.025, 0.975))))
```

TEXT_INTERVALS

## Tasks {#tasks}

In the index, one point of education is worth as much as one point of income. This is a decision. Give education twice the weight, and calculate both gradients with the new index.

```{r weights, exercise=TRUE, eval=FALSE}
# Education counts twice
complete[, index_2 := ____]
complete[, index_2_z := standardise(index_2, weight)]

# Both gradients in percentage points per standard deviation
model_smokes <- lm(____, data = complete, weights = weight)
smokes_2 <- 100 * coef(model_smokes)[["index_2_z"]]
model_health <- lm(____, data = complete, weights = weight)
health_2 <- 100 * coef(model_health)[["index_2_z"]]
c(smokes = smokes_2, health = health_2)
```

Who gives no income? Compare smoking among people with and without this answer. Then calculate the gradient of smoking along education twice: among everybody, and among the people with an index.

```{r no-income, exercise=TRUE, eval=FALSE}
# Per cent of smokers among people without (TRUE) and with (FALSE) an empty income
by_answer <- people[, .(people = .N, smokes = ____), keyby = .(no_income = is.na(income))]
by_answer

# Education in standard deviations of everybody
people[, edu_all_z := standardise(edu_points, weight)]

# Points of smoking per standard deviation, among everybody and among people with an index
slope_all <- 100 * coef(lm(smokes ~ edu_all_z + sex + age, data = people,
  weights = weight))[["edu_all_z"]]
slope_index <- 100 * coef(lm(smokes ~ edu_all_z + sex + age, data = ____,
  weights = weight))[["edu_all_z"]]
c(everybody = slope_all, with_index = slope_index)
```

Now without a template. Some studies fill an empty part with the average of the other two parts of the same person. Do this for the people without an income but with a job. Calculate the index for everybody with a job, standardise it among these people, and store the gradient of smoking in `filled`. Then find the interval of the difference between this gradient and the one of the complete cases (filled minus complete, 200 new samples of households), and store both limits in `limits`.

Write two sentences for a methods section before you open the explanation. Fifteen minutes are normal for this task.

```{r fill-in, exercise=TRUE, eval=FALSE}
# Index with filled income points, its gradient, and the limits of the difference
filled <- NULL
limits <- NULL
____
```
""")
open(P, "w").write(t)
