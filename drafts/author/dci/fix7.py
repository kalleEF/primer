import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/decomposing-the-concentration-index"; P = "/home/claude/work/v16/p/dci/"
edit(D + "/explainer.md", [
 ("and the largest share belongs to income itself.", "and the largest share belongs to a condition that is close to income."),
 ("Pain can only be more frequent among poorer people by way of a characteristic if two things are true. It has to go along with health, and it has to be spread unequally over the incomes.",
  "A characteristic can only make up a part of the inequality if two things are true. It has to go along with pain, and it has to be spread unequally over the incomes."),
 ("Low education and joblessness are concentrated among poorer people themselves, with indices", "Low education and joblessness are themselves concentrated among poorer people, with indices"),
 ("A contribution can point against the inequality. Suppose that people born abroad smoke less and have lower incomes. The link with smoking is negative, and so is their index. The product of two negative numbers is positive, while the index of smoking is negative. Without this characteristic, smoking would be even more concentrated among poorer people.",
  "A contribution can point against the inequality. Suppose that adults under 30 have pain less often than others, and lower incomes. The link with pain is negative, and so is their own index. The product of two negative numbers is positive, while the index of pain is negative. If adults under 30 were spread evenly over the incomes, pain would be even more concentrated among poorer people."),
 ("The article counted only the first row and named age among the important factors.", "The summary of the article counts only the first row and names age among the important factors. Its discussion mentions that the oldest group works against the inequality."),
 ("Vasoontara Yiengprugsawan and colleagues (2010) compared three. [With a probit model, even the sum of a variable depends on the category that is left out. With a linear model, the sum stays the same. The authors reject this model as well, because it ignores that the outcome is yes or no. They recommend a binomial model with an identity link.]{C5} Many studies still use the linear model, and so does the practice. With its data, both of the last two models give education 42 per cent of the index.",
  "Vasoontara Yiengprugsawan and colleagues (2010) compared three:\n\n- **A probit model** bends the line, so that no share leaves the range from 0 to 100 per cent. [In the article, even the sum of a variable then depended on the category that was left out.]{C5} [This happens if the points are calculated for an average person. If they are averaged over all people, the sum stays the same.]{C22}\n- **A linear model** keeps the line straight. [The sum stays the same, but the model ignores that the outcome is yes or no.]{C5}\n- **A binomial model with an identity link** keeps the line straight and takes the kind of outcome into account. [The authors recommend this one.]{C5}\n\nMany studies still use the linear model, and so does the practice. With its data, both of the last two models give education 42 per cent of the index."),
 ("The five shares of the WHO report add up to 100, and one of them is income security. Its text does not say where a rest went.", "The five shares of the WHO report add up to 100, and one of them is income security. The summary in the WHO handbook does not say where a rest went."),
 ("Then the mean of pain would fall as well, and the index is measured in relation to the mean.", "Then the mean of pain would fall as well, and the index is measured in relation to the mean. [For this reason, some authors hold that, strictly speaking, only versions without this mean can be split: the absolute index and the one of Erreygers.]{C23}"),
 ("[The method explains health only and treats the income ranking as given.]{C8} But education also changes incomes. If more people finished school, some of them would move up in the ranking, and the calculation knows nothing about this.",
  "[The regression describes health only and treats the income ranking as given.]{C8} But education may also change incomes. If more people finished school, some of them could move up in the ranking, and the calculation knows nothing about this."),
 ("[In the usual decomposition, education contributed 28 per cent to the inequality in health. A second method, which also lets the ranking change, found no clear link between years of schooling and the index. Within pairs of twins, neither method found one.]{C9}",
  "[In the usual decomposition, education contributed 28 per cent to the inequality in health.]{C9} [The second method, the regression with the recentred influence function, also counts changes of the ranking.]{C24} [It found no clear link between years of schooling and the index. Within pairs of twins, neither method found one.]{C9}"),
 ("In the practice, education goes along with 75 per cent of the inequality in smoking, and the interval reaches from about 59 to 104. The bootstrap repeats the whole calculation with new samples of people, and the practice shows how.",
  "In the practice, education goes along with 42 per cent of the inequality in inactivity, and the interval reaches from about 37 to 47. The bootstrap repeats the whole calculation with new samples of people, and the practice shows how. It also gives an interval for the difference between two groups."),
])
edit(D + "/case.md", [
 ("For outcomes of yes or no, one version of the index divides by 1 minus the mean. Here this is 0.743,", "For outcomes of yes or no, [Wagstaff's version](primer:concentration-index#versions) of the index divides the usual one by 1 minus the mean. Here this is 0.743,"),
 ("- **A pattern among all children born in 1991.** The study covers a whole year of births,", "- **A pattern among all children born in Sweden in 1991.** Children who came to the country later are missing, so the row on the origin of the parents says nothing about them. The study covers a whole year of births,"),
 ("The authors used a probit model. With it, even the contribution of a whole variable depends on the categories that were left out.", "The authors used points from a probit model and do not say how they calculated them. If they belong to an average person, even the contribution of a whole variable depends on the category that was left out."),
])
edit(D + "/practice/practice.Rmd", [
 ("The practice takes about 45 minutes. A good place for a break is before \"How sure are the parts?\".", "The practice takes about 50 minutes. A good place for a break is before \"How sure are the parts?\"."),
 ("- `model.matrix()` turns the variables of a formula into columns of numbers.", "- `parts[term %like% \"education\"]` keeps the rows whose `term` contains the word education.\n- `model.matrix()` turns the variables of a formula into columns of numbers."),
 ("This index is unusual, since most illness is more frequent among poorer people. The question of the survey also covers mild problems that a doctor has to find first, which is one possible reason. People born abroad are concentrated among lower incomes, with an own index of −0.31.",
  "Two things go along with this flat pattern here. People with higher incomes are somewhat older in this group, 47 against 45 years on average. And people born abroad, who have lower incomes, report less long-term illness, 45 against 56 per cent. Being born abroad itself is concentrated among lower incomes, with an own index of −0.31."),
 ('''## Tasks {#tasks}
''', '''Do the contributions differ between women and men? Two intervals side by side do not answer this. Take the difference in each pair of new samples, and then its limits. Each group gets its own line by income, because `decompose()` ranks the people of its table.

```{r two-groups}
# Sex is no characteristic here, since each table holds only women or only men
within_sex <- inactive ~ education + abroad + ill + alone + age
women <- people[sex == "female"]
men <- people[sex == "male"]
rbind(women = decompose(women, within_sex), men = decompose(men, within_sex))

# The difference, women minus men, in 200 pairs of new samples
set.seed(1)
differences <- replicate(200, decompose(women[sample(.N, replace = TRUE)], within_sex) -
  decompose(men[sample(.N, replace = TRUE)], within_sex))
t(apply(differences, 1, limits))
```

Education contributes −0.077 to the index among women, and the same among men. The interval of the difference runs from about −0.017 to 0.018. So the data show no clear difference, and up to 0.02 in either direction would fit them as well.

## Tasks {#tasks}
'''),
 ('''Now without a template. Decompose the concentration index of daily smoking with the same characteristics and without the rank. Store the contribution of education in `smoking_education` and the one of being born abroad in `smoking_abroad`, both in units of the index. Then store the interval of the first one in `smoking_limits`: two numbers, the lower limit first. The function `decompose()` helps.
''', '''Now without a template. Decompose the concentration index of daily smoking with the same characteristics and without the rank.

1. Calculate the contribution of being born abroad yourself, from its ingredients, and store it in `smoking_abroad`.
2. Let `decompose()` check it, and take the contribution of education from its result: `smoking_education`. Both are in units of the index.
3. Store the interval of the contribution of education in `smoking_limits`: two numbers, the lower limit first.
'''),
 ("Ten to fifteen minutes are normal for this task.", "Fifteen minutes are normal for this task."),
 ('''# Contributions of education and of being born abroad to the index of smoking, and an interval
smoking_education <- NULL
smoking_abroad <- NULL
smoking_limits <- NULL
____
''', '''# Contribution of being born abroad to the index of smoking, from its ingredients
smoking_abroad <- NULL
____

# Contribution of education, and its interval
smoking_education <- NULL
smoking_limits <- NULL
____
'''),
 ("- Leave the ranking variable out of the characteristics, or show the result without it as well.\n", "- The ranking runs from worse off to better off: a low value means worse off. For a score of deprivation, put a minus sign in front of it first.\n- Leave the ranking variable out of the characteristics, or show the result without it as well.\n"),
 ("For a paper, take 500 new samples or more.\n", "For a paper, take 500 new samples or more.\n- To compare two groups, such as women and men, run the script once for each and store `draws` under two names. The quantiles of `draws_1 - draws_2` are the limits of the difference. This is right for groups of different people.\n"),
 ("# Names of your columns. Without weights: my_weight <- NULL\n", "# Names of your columns. In the ranking, a low value means worse off. Without weights:\n# my_weight <- NULL\n"),
 ("# Index, contributions and rest for the chosen rows\ndecompose <- function(rows) {", "# Index, contributions and rest for the chosen rows\nparts_of <- function(rows) {"),
 ("estimate <- decompose(seq_len(nrow(base)))\nset.seed(1)\ndraws <- replicate(my_draws, decompose(sample(nrow(base), replace = TRUE)))", "estimate <- parts_of(seq_len(nrow(base)))\nset.seed(1)\ndraws <- replicate(my_draws, parts_of(sample(nrow(base), replace = TRUE)))"),
])
edit(D + "/practice/solutions.R", [
 ('''## ---- smoking ----
# The same characteristics, with smoking as the outcome
for_smoking <- smokes ~ education + abroad + ill + alone + sex + age
smoking <- decompose(people, for_smoking)
smoking

# In per cent of the index
round(100 * smoking / smoking[["index"]], 1)
smoking_education <- smoking[["education"]]
smoking_abroad <- smoking[["abroad"]]
''', '''## ---- smoking ----
# The same characteristics, with smoking as the outcome
for_smoking <- smokes ~ education + abroad + ill + alone + sex + age
model_smoking <- lm(for_smoking, people, weights = weight)

# Being born abroad: its share of all smoking, and its own index
average_smoking <- weighted.mean(people$smokes, people$weight)
average_abroad <- weighted.mean(people$abroad, people$weight)
share_abroad <- coef(model_smoking)[["abroad"]] * average_abroad / average_smoking
index_abroad <- absolute_index(people$abroad) / average_abroad
c(share = share_abroad, own_index = index_abroad)
smoking_abroad <- share_abroad * index_abroad

# The function gives the same number, and education as a whole
smoking <- decompose(people, for_smoking)
smoking
smoking_education <- smoking[["education"]]

# In per cent of the index
round(100 * smoking / smoking[["index"]], 1)
'''),
])
edit(D + "/practice/sheet_test.R", [
 ("## ---- after ----\n", "## ---- after ----\n# The result of the lines, without the intervals\nresult <- parts(1:n)\n\n"),
 ('''  quantity = c("index", "x1, per cent", "x2, per cent", "rest, per cent"),
  # From the lines of the cheat sheet
  value = c(result[["index"]], result[["x1"]], result[["x2"]], result[["rest"]]),
  # From the covariances. The rest is the index of the residuals.
  expected = c(two_cov(dt$outcome) / mean_y, 100 * second / two_cov(dt$outcome))
''', '''  quantity = c("index", "x1", "x2", "rest", "x1, per cent", "x2, per cent", "rest, per cent"),
  # From the lines of the cheat sheet
  value = result[c("C", "x1", "x2", "rest", "per_cent.x1", "per_cent.x2", "per_cent.rest")],
  # From the covariances. The rest is the index of the residuals.
  expected = c(two_cov(dt$outcome) / mean_y, second / mean_y,
    100 * second / two_cov(dt$outcome))
'''),
])
s = open(D + "/sheet.md").read(); a = s.index("```r\n") + 5; b = s.index("```\n", a)
s = s[:a] + '''# dt: rows of people with outcome (yes/no as 1/0, or a number), weight, your
# variables, and income for the ranking: a low value = worse off
library(data.table); x <- c("x1", "x2") # your variables
stopifnot(!anyNA(dt), all(dt$weight > 0), dt$outcome >= 0, is.numeric(dt$income),
  uniqueN(dt$outcome) > 2 || all(dt$outcome %in% 0:1))
X <- model.matrix(reformulate(x), dt)
# Number of columns of each variable: 1, or the categories minus 1
k <- sapply(x, function(v) ncol(model.matrix(reformulate(v), dt)) - 1)
parts <- function(r) {
  y <- dt$outcome[r]; w <- dt$weight[r]; income <- dt$income[r]
  # Rank: middle of the stretch that people with the same income cover
  g <- data.table(income, w)[, .(w = sum(w)), keyby = income]
  R <- ((cumsum(g$w) - g$w / 2) / sum(g$w))[match(income, g$income)]
  # Index of a column, divided by the mean of the outcome
  index <- function(v) 2 * sum(w * v * (R - 0.5)) / sum(w * y)
  each <- lm.wfit(X[r, ], y, w)$coefficients * apply(X[r, ], 2, index)
  # One number for each variable, then the same in per cent of the index
  part <- c(tapply(each[-1], factor(rep(x, k), x), sum),
    rest = index(y) - sum(each[-1]))
  c(C = index(y), part, per_cent = 100 * part / index(y))
}
n <- nrow(dt) # Intervals from 500 new samples of people (with clusters: of these)
draws <- replicate(500, parts(sample(n, replace = TRUE)))
cbind(result = parts(1:n), t(apply(draws, 1, quantile, c(0.025, 0.975))))
''' + s[b:]
for o, n in [("regression with the recentred influence function.]{C9}", "regression with the recentred influence function.]{C24}"),
             ("We decomposed the relative concentration index of [outcome] (Wagstaff et al. 2003) with", "We decomposed the relative concentration index of [outcome] (Wagstaff et al. 2003, *Journal of Econometrics* 112:207–223) with"),
             ("Intervals come from a bootstrap (500 samples of the primary units of the survey).", "Intervals come from a bootstrap (500 new samples of [people, or of the primary units of the survey])."),
             ("S1 S2 S3 S6", "S12 S2 S3 S6"), ("[A contribution of each characteristic in units of the index, and a rest.]{C3} Together they give the index.", "[A contribution of each characteristic in units of the index, and a rest.]{C3} Together they give the index. The same in per cent.")]:
    assert s.count(o) == 1, o; s = s.replace(o, n)
open(D + "/sheet.md", "w").write(s)
edit(D + "/tutor.md", [
 ("People born abroad smoke less at the same education and have lower incomes. Without them, smoking would be more concentrated among poorer people.", "By hand, being born abroad is −0.0941 × 0.207 ÷ 0.212 = −0.092 as share, times −0.313. People born abroad smoke less at the same education and have lower incomes. If they were spread evenly over the incomes, the index would be −0.113. This is no removal: among people born in Spain alone, the index is −0.125, and this number does not follow from the decomposition."),
 ("- **Chronic illness** is slightly more frequent among higher incomes here. Possible reasons are that the survey asks for any long-term problem, also mild ones that a doctor has to find first, and that people with higher incomes are somewhat older in this group. Nobody has tested them here.",
  "- **Long-term illness** is slightly more frequent among higher incomes here (own index +0.021). In a regression of illness on age and being born abroad, age goes along with 0.013 of it and being born abroad with 0.009.\n- **Women and men:** education contributes −0.077 in both groups. The limits of the difference, about −0.017 and 0.018, change a little with every seed. \"No clear difference\" is right, \"no difference\" says too much."),
 ("- **Q11:** accept every answer that names association and the fixed ranking.", "- **Q11:** accept every answer that names association and the fixed ranking. Education *may* change incomes: the primer has no source for the size of this effect."),
])
t = open(P + "toy.html").read()
for o, n in [
 ("The area is the contribution. The third picture puts the parts of the index side by side.", "The area is the contribution. A rectangle hangs down from zero if the characteristic is more frequent among poorer people, because its own index is then negative. The third picture puts the parts of the index side by side, in the same direction."),
 ("  // Two rectangles. An index towards the richer side goes downwards\n", "  // Two rectangles. An index below zero hangs down from the axis, as in the picture of the parts\n"),
 ("  const down = Math.min(values.height1, values.height2) < -0.001 && Math.max(values.height1, values.height2) > 0.001 ? -highest : Math.max(values.height1, values.height2) > 0.001 ? -highest : 0;\n", "  const above = Math.max(values.height1, values.height2) > 0.001 ? highest : 0;\n"),
 ("y: [down, highest], xTicks: [0, 0.25, 0.5, 0.75, 1], yTicks: down < 0 ? [-highest, -highest / 2, 0, highest / 2, highest] : [0, highest / 2, highest], xText: (value) => `${fixed(0)(value * 100)}%`, yText: (value) => plain(1)(-value),", "y: [-highest, above], xTicks: [0, 0.25, 0.5, 0.75, 1], yTicks: above > 0 ? [-highest, -highest / 2, 0, highest / 2, highest] : [-highest, -highest / 2, 0], xText: (value) => `${fixed(0)(value * 100)}%`, yText: plain(1),"),
 ("[[0, values.width1, -values.height1, \"education\", values.education], [values.width1, values.width1 + values.width2, -values.height2, \"job\", values.job]]", "[[0, values.width1, values.height1, \"education\", values.education], [values.width1, values.width1 + values.width2, values.height2, \"job\", values.job]]"),
 ("{ dy: flat ? -10 : height < 0 ? 16 : -7 });", "{ dy: flat ? 18 : height < 0 ? 16 : -7 });"),
]:
    assert t.count(o) == 1, o; t = t.replace(o, n)
open(P + "toy.html", "w").write(t)
