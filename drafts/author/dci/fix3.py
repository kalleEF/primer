import sys, re, json; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/decomposing-the-concentration-index/"; P = "/home/claude/work/v16/p/dci/"
edit(D + "practice/practice.Rmd", [
 ("and test what a contribution means. The practice takes about 35 minutes. A good place for a break is before \"The rest, and a trick\".", "calculate intervals, and test what a contribution means. The practice takes about 45 minutes. A good place for a break is before \"How sure are the parts?\"."),
 ("The file `inactivity.csv` holds people aged 25 to 64 who answered for themselves:", "The file `inactivity.csv` holds 11,301 people aged 25 to 64 who answered for themselves. Another 1,143 were left out because an answer was missing, mostly the one on income:"),
 ("The public file of the survey gives five brackets. Here, it is the middle of the bracket divided by the square root of the number of people in the household.", "The public file of the survey gives five brackets. Here, each bracket has one typical value (800, 1,375, 1,975, 3,050 or 5,000 euros), divided by the square root of the number of people in the household. For the lowest and the highest bracket, this value is a choice of the author."),
 ("Long-term illness is about equally frequent at all incomes in this age group, with an own index of +0.02. So its rectangle has almost no height. People born abroad are concentrated among lower incomes, with an own index of −0.31. Their contribution is 10 per cent of the index.\n:::\n\nLow education has the largest contribution. It goes along with 30 per cent of all inactivity and is unequally spread. Almost half of the index, −0.09 of −0.18, does not go along with any of the characteristics.",
  "Long-term illness is about equally frequent at all incomes in this age group, with an own index of +0.02. A product with a number close to zero stays small. This index is unusual, since most illness is more frequent among poorer people. The question of the survey also covers mild problems that a doctor has to find first, which is one possible reason. People born abroad are concentrated among lower incomes, with an own index of −0.31. Their contribution is 10 per cent of the index.\n:::\n\nThree things help to read this table.\n\n- **Two rows for education.** Each compares one level with high education, so a single row depends on this choice. The first task shows it. Only the sum of both rows describes education.\n- **Shares below zero.** Being a man goes along with −5 per cent of all inactivity, age with −10 per cent. If the column counted women, the share would be +5 per cent, and the own index would change its sign as well. The product stays the same.\n- **Living alone** is also a part of the ranking, because income is divided by the size of the household. Its contribution is therefore hard to interpret.\n\nAlmost half of the index, −0.09 of −0.18, does not go along with any of the characteristics."),
 ("The contribution of low education fell from 39 to 32 per cent. Which of the two numbers is the right one?\n+++\nBoth are correct answers to different questions. The first one compares people with the same illness, age and so on. The second one also compares people at the same place in the line. If education works through better paid jobs, the second number leaves this way out. Say in a report which characteristics the model contains.\n:::\n",
  """The contribution of being born abroad fell from 10 to 6 per cent. Which of the two numbers is the right one?
+++
Both are correct answers to different questions. The first one compares people with the same education, age and so on. The second one compares people who are also at the same place in the line. A part of the link between being born abroad and inactivity may run by way of low incomes, and the second number leaves it out. Say in a report which characteristics the model contains.
:::

## How sure are the parts? {#intervals}

Index, coefficients and means come from a sample. The bootstrap draws new samples of people and repeats everything, also the line by income. For this, the whole calculation has to stand in one function. It adds up the two rows of education.

```{r function}
decompose <- function(d, formula) {
  # Rank of each person in this table, as above
  line <- d[, .(weight = sum(weight)), keyby = income]
  line[, rank := (cumsum(weight) - weight / 2) / sum(weight)]
  rank <- line$rank[match(d$income, line$income)]
  absolute <- function(x) 2 * sum(d$weight * x * (rank - 0.5)) / sum(d$weight)

  # Columns of the characteristics, the outcome, and the coefficients. lm.wfit() is the fast
  # core of lm().
  x <- model.matrix(formula, d)
  y <- model.response(model.frame(formula, d))
  b <- lm.wfit(x, y, d$weight)$coefficients[-1]

  # Index and contributions, with one number for education as a whole
  index <- absolute(y) / weighted.mean(y, d$weight)
  part <- b * apply(x[, -1], 2, absolute) / weighted.mean(y, d$weight)
  c(index = index, education = sum(part[c("educationmedium", "educationlow")]),
    abroad = part[["abroad"]], rest = index - sum(part))
}

# The same numbers as above
for_inactivity <- inactive ~ education + abroad + ill + alone + sex + age
decompose(people, for_inactivity)
```

```{r bootstrap}
# 200 new samples of the same size. .N is the number of people, and sample() draws their row
# numbers with repetition, so that some people come twice and others not at all.
set.seed(1)
draws <- replicate(200, decompose(people[sample(.N, replace = TRUE)], for_inactivity))

# Limits of the middle 95 per cent: first in units of the index, then in per cent of it
limits <- function(x) quantile(x, probs = c(0.025, 0.975))
t(apply(draws, 1, limits))
t(apply(100 * t(draws) / draws["index", ], 2, limits))
```

The index of −0.180 has an interval from about −0.201 to −0.162. Education as a whole goes along with 42 per cent of it (37 to 47), being born abroad with 10 (7 to 13), and 48 per cent belong to none of the characteristics (43 to 53). This bootstrap treats people as drawn one by one. The survey drew areas and households first, so the intervals can be too narrow.
"""),
 ("How much of the inequality goes along with education as a whole? And how large is the rest in per cent? Use the table `parts`.\n\n```{r whole-variable, exercise=TRUE, eval=FALSE}\n# Add up the rows of education\neducation_per_cent <- parts[term %like% \"education\", ____]\n\n# The rest in per cent of the index\nrest_per_cent <- ____\nc(education = education_per_cent, rest = rest_per_cent)\n```\n",
  """The two rows of education compare low and medium with high education. Leave out low education in place of high, and compare the rows of both versions.

```{r whole-variable, exercise=TRUE, eval=FALSE}
# The same people, with low education as the first level
people[, education_2 := factor(education, levels = c(____))]
model_2 <- lm(inactive ~ education_2 + abroad + ill + alone + sex + age, people,
  weights = weight)

# Contributions in per cent of the index
columns_2 <- model.matrix(model_2)[, -1]
part_2 <- coef(model_2)[-1] * apply(columns_2, 2, absolute_index) / average
per_cent_2 <- 100 * part_2 / index

# The rows of education in both versions
parts[term %like% "education", .(term, per_cent)]
per_cent_2[c("education_2medium", "education_2high")]

# Education as a whole in both versions
education_before <- parts[term %like% "education", sum(____)]
education_after <- sum(____)
c(before = education_before, after = education_after)
```
"""),
 ("Now without a template. Decompose the concentration index of daily smoking with the same characteristics and without the rank. Store the index in `smoking_index`, the contribution of education in `smoking_education` and the one of being born abroad in `smoking_abroad`, both in units of the index. One of them points against the inequality. What does this mean?",
  "Now without a template. Decompose the concentration index of daily smoking with the same characteristics and without the rank. Store the contribution of education in `smoking_education` and the one of being born abroad in `smoking_abroad`, both in units of the index. Then store the interval of the first one in `smoking_limits`: two numbers, the lower limit first. The function `decompose()` helps.\n\nOne of the contributions points against the inequality. Write two sentences for a report on this result before you open the explanation."),
 ("# Index of smoking, and the contributions of education and of being born abroad\nsmoking_index <- NULL\nsmoking_education <- NULL\nsmoking_abroad <- NULL\n____\n", "# Contributions of education and of being born abroad to the index of smoking, and an interval\nsmoking_education <- NULL\nsmoking_abroad <- NULL\nsmoking_limits <- NULL\n____\n"),
 ("- For an outcome of yes or no, the script uses a linear model. The contributions then add up, and they do not depend on the categories that are left out.\n- The intervals come from a bootstrap of single people. If your sample has clusters, they are too narrow.",
  "- For an outcome of yes or no, the script uses a linear model and needs the values 1 and 0. The contributions then add up, and the one of a whole variable does not depend on the category that is left out.\n- The index is the usual, relative one. The contributions in per cent are the same for the other versions.\n- The intervals come from a bootstrap of single people. If your sample has clusters, they can be too narrow. For a paper, take 500 new samples or more."),
 ("# Fixed names for the outcome, the ranking and the weight\nown[, y := as.numeric(own[[my_outcome]])]\nown[, place := as.numeric(own[[my_ranking]])]\nown[, w := if (is.null(my_weight)) 1 else as.numeric(own[[my_weight]])]\nstopifnot(\n  \"Weights have to be positive\" = all(own$w > 0),\n  \"The mean of the outcome must not be zero\" = mean(own$y) != 0\n)\n",
  "# The outcome and the ranking have to be numbers. An outcome of yes or no is coded 1 and 0.\noutcome <- own[[my_outcome]]\nstopifnot(\n  \"The outcome is no number\" = is.numeric(outcome),\n  \"The ranking is no number, for example a bracket as text\" = is.numeric(own[[my_ranking]]),\n  \"An outcome with two values needs 1 for yes and 0 for no\" =\n    uniqueN(outcome) > 2 || all(outcome %in% c(0, 1)),\n  \"The outcome needs values of 0 or more, and a mean above 0\" =\n    min(outcome) >= 0 && mean(outcome) > 0\n)\n\n# A small table with fixed names\nbase <- data.table(y = outcome, place = own[[my_ranking]],\n  w = if (is.null(my_weight)) 1 else as.numeric(own[[my_weight]]))\nstopifnot(\"Weights have to be positive\" = all(base$w > 0))\n"),
 ("# All columns of numbers are made once, so that every sample has the same ones\ncolumns <- model.matrix(reformulate(my_variables), own)\n", "# All columns of numbers are made once, so that every sample has the same ones\ncolumns <- model.matrix(reformulate(my_variables), own)\n\n# The variable of each column: a variable with several categories has several columns\nbelongs_to <- rep(my_variables, sapply(my_variables,\n  function(v) ncol(model.matrix(reformulate(v), own)) - 1))\n"),
 ("  d <- own[rows, .(y, place, w)]\n", "  d <- base[rows]\n"),
 ("  part <- b * apply(x[, -1, drop = FALSE], 2, absolute) / weighted.mean(d$y, d$w)\n  index <- absolute(d$y) / weighted.mean(d$y, d$w)\n  c(index = index, part, rest = index - sum(part))\n", "  part <- b * apply(x[, -1, drop = FALSE], 2, absolute) / weighted.mean(d$y, d$w)\n  index <- absolute(d$y) / weighted.mean(d$y, d$w)\n\n  # One number for each variable, and all of them in per cent of the index as well\n  whole <- c(tapply(part, belongs_to, sum)[my_variables], rest = index - sum(part))\n  c(index = index, whole, setNames(100 * whole / index, paste(names(whole), \"in %\")))\n"),
 ("result <- cbind(estimate, t(apply(draws, 1, quantile, c(0.025, 0.975))),\n  per_cent = 100 * estimate / estimate[[\"index\"]])\nround(result, 3)\n", "round(cbind(estimate, t(apply(draws, 1, quantile, c(0.025, 0.975)))), 3)\n"),
 ("estimate <- decompose(seq_len(nrow(own)))\n", "estimate <- decompose(seq_len(nrow(base)))\n"),
 ("draws <- replicate(my_draws, decompose(sample(nrow(own), replace = TRUE)))", "draws <- replicate(my_draws, decompose(sample(nrow(base), replace = TRUE)))"),
 ("Add up the rows of a variable with several categories before you interpret them. Give the characteristics of the model with every contribution.", "Each variable has one row, already added up over its categories. Give the characteristics of the model with every contribution."),
])
s = open(D + "practice/solutions.R").read()
i = s.index("## ---- whole-variable ----"); j = s.index("## ---- even-spread ----"); k = s.index("## ---- smoking ----")
s = s[:i] + '''## ---- whole-variable ----
# The same people, with low education as the first level
people[, education_2 := factor(education, levels = c("low", "medium", "high"))]
model_2 <- lm(inactive ~ education_2 + abroad + ill + alone + sex + age, people,
  weights = weight)

# Contributions in per cent of the index
columns_2 <- model.matrix(model_2)[, -1]
part_2 <- coef(model_2)[-1] * apply(columns_2, 2, absolute_index) / average
per_cent_2 <- 100 * part_2 / index

# The rows of education in both versions
parts[term %like% "education", .(term, per_cent)]
per_cent_2[c("education_2medium", "education_2high")]

# Education as a whole in both versions
education_before <- parts[term %like% "education", sum(per_cent)]
education_after <- sum(per_cent_2[c("education_2medium", "education_2high")])
c(before = education_before, after = education_after)

''' + s[j:k] + '''## ---- smoking ----
# The same characteristics, with smoking as the outcome
for_smoking <- smokes ~ education + abroad + ill + alone + sex + age
smoking <- decompose(people, for_smoking)
smoking

# In per cent of the index
round(100 * smoking / smoking[["index"]], 1)
smoking_education <- smoking[["education"]]
smoking_abroad <- smoking[["abroad"]]

# Interval of the contribution of education from 200 new samples
set.seed(1)
smoking_draws <- replicate(200, decompose(people[sample(.N, replace = TRUE)], for_smoking))
smoking_limits <- quantile(smoking_draws["education", ], probs = c(0.025, 0.975))
smoking_limits
'''
open(D + "practice/solutions.R", "w").write(s)
r = open(D + "practice/second_route.R").read()
a = r.index("# All values in the order of the tasks")
r = r[:a] + '''# Interval of one contribution in another way: a jackknife, in which each of 100 random blocks of
# people is left out once, and a normal approximation
set.seed(3)
everybody <- people
block <- sample(rep(1:100, length.out = nrow(everybody)))
without <- sapply(1:100, function(k) {
  people <<- everybody[block != k, ]
  contribution("smokes", "education")
})
people <- everybody

# Standard error, and 1.96 of them to each side
smoking <- contribution("smokes", "education")
se <- sqrt(99 / 100 * sum((without - mean(without))^2))
limits <- smoking + c(-1.96, 1.96) * se

# All values in the order of the tasks
education <- 100 * inactive[["education"]] / index
results <- data.table(
  task = c("whole-variable", "whole-variable", "even-spread", rep("smoking", 4)),

  # Names of the checks, as in tasks.json
  check = c("Education, high left out", "Education, low left out",
    "Index with education spread evenly", "Contribution of education to smoking",
    "Contribution of being born abroad to smoking", "Lower limit for education",
    "Upper limit for education"),
  value = c(education, education, index - inactive[["education"]], smoking,
    contribution("smokes", "abroad"), limits)
)
results
'''
open(D + "practice/second_route.R", "w").write(r)
t = open(P + "build.py").read()
i = t.index('p.task("whole-variable"'); j = t.index('p.write(["data.table"])')
t = t[:i] + '''p.task("whole-variable", "Another category is left out", "G2",
  ["Which level has to stand first, and which rows belong to education?",
   "The first level is left out: low, then medium and high. In both versions, add up the two rows of education.",
   "per_cent_2 has names. The line above the sums shows how to pick the two rows of education from it."],
  [c("Education, high left out", "education_before", "a number `education_before` in per cent of the index", 42.19661, 0.2, [(38.868, "This is the row of low education only. Add the one of medium education."), (-0.0757685, "This is the contribution in units of the index. Take the column per_cent.")]),
   c("Education, low left out", "education_after", "a number `education_after` in per cent of the index", 42.19661, 0.2, [(45.7, "This is the row of high education only. Add the one of medium education."), (52.106, "This is the sum over all characteristics. Take the two rows of education only.")])],
  "With high education left out, the rows are 39 per cent for low and 3 for medium education. With low education left out, they are 46 for high and −4 for medium education. A report that reads single rows would find either low or high education most important, and medium education on both sides of zero. The sum is 42 per cent in both versions, and this is the number to report.",
  ["C5"])
p.task("even-spread", "Education spread evenly", "G4",
  ["The variable even has the same mean as inactive. How did you calculate the concentration index of inactive?",
   "Use the function absolute_index() with the new column, and divide by the weighted mean of the new column.",
   "Take the line that begins with index in the first step, and put the new column in both places."],
  [c("Index with education spread evenly", "even_index", "a number `even_index`", -0.1037911, 0.0005, [(-0.0293, "The division by the mean is missing."), (-0.1795588, "This is the index of inactivity itself. Use the column even."), (-0.0757677, "This is the difference, the contribution of education. The question asks for the new index.")])],
  "With education spread evenly, the index would be −0.104 in place of −0.180. The difference, −0.076, is exactly the contribution of education. This is what the number says, and nothing more: the total stays, the ranking stays, and all other characteristics stay. In reality, people with more education may also earn more and move in the line.",
  ["C3", "C8"])
p.task("smoking", "The same for smoking", "G2",
  ["What changes in decompose() if the outcome is smokes?",
   "Only the left side of the formula changes. The result has the names index, education, abroad and rest.",
   "For the interval, repeat the step with replicate() with the new formula, and take the row education of the result."],
  [c("Contribution of education to smoking", "smoking_education", "a number `smoking_education` in units of the index", -0.0634822, 0.0005, [(-0.0571, "This is low education only. Add the row of medium education."), (74.998, "This is per cent of the index. Give units of the index.")]),
   c("Contribution of being born abroad to smoking", "smoking_abroad", "a number `smoking_abroad` in units of the index", 0.0287259, 0.0005, [(-0.0287259, "Mind the sign: a negative coefficient times a negative index."), (-33.937, "This is per cent of the index. Give units of the index.")]),
   c("Lower limit for education", "smoking_limits[[1]]", "two numbers in `smoking_limits`", -0.0735, 0.005, [(58.7, "This is a limit in per cent. Give units of the index."), (-0.110, "This is a limit of the index. Take the row education.")]),
   c("Upper limit for education", "smoking_limits[[2]]", "two numbers in `smoking_limits`", -0.0544, 0.005, [(104.4, "This is a limit in per cent. Give units of the index.")])],
  "Daily smoking is concentrated among poorer people as well, with an index of −0.085. Education goes along with −0.063 of it (−0.074 to −0.055), or 75 per cent. Being born abroad contributes +0.029, or −34 per cent: people born abroad smoke less at the same education and have lower incomes. The same characteristic adds to the inequality in inactivity and works against the one in smoking. A report could say: \\"In a model with six characteristics, education goes along with 75 per cent of the income-related inequality in smoking. Without people born abroad, who smoke less and have lower incomes, smoking would be more concentrated among poorer people.\\"",
  ["C3"])
''' + t[j:]
t = t.replace('"minutes": {"explainer": 20, "toy": 18, "case": 12, "quiz": 24, "practice": 35}', '"minutes": {"explainer": 25, "toy": 18, "case": 15, "quiz": 28, "practice": 48}')
t = t.replace('Income: the middle of the bracket in the public file (800, 1,375, 1,975, 3,050 and 5,000 euros a month for the household)', 'Income: one typical value for each bracket in the public file (800, 1,375, 1,975, 3,050 and 5,000 euros a month for the household; the lowest and the highest one are choices)')
t = t.replace('"Monthly net income in euros, middle of the bracket, adjusted for the size of the household"', '"Monthly net income in euros, typical value of the bracket, adjusted for the size of the household"')
i = t.index('"open_points": ['); j = t.index("]})", i)
points = ["Chapter 13 of the handbook of the World Bank and the working paper from Lund were read in excerpts. The original article of 2003 by Wagstaff, van Doorslaer and Watanabe was not read.",
 "The article of Heckley, Gerdtham and Kjellsson in the Journal of Health Economics (2016) is not freely available. The numbers on the Swedish twins come from their working paper, revised in April 2015, and can differ slightly from the article.",
 "In the real-world example, the version of the index is inferred. The article does not name it, but the index calculated from its first table only fits the printed one after division by 1 minus the mean. The shares in one version were calculated by the author of the primer.",
 "The rows of the real-world example were added up from the published table, so rounding can move them by a tenth of a per cent.",
 "Which regression suits an outcome of yes or no is disputed. The practice uses the linear model. With its data, a binomial model with identity link gives education 42.0 in place of 42.2 per cent.",
 "Income in the practice rests on five brackets with one value each. With other values for the lowest and the highest bracket (550 to 1,000 and 4,400 to 7,000 euros), a reviewer found an index from -0.174 to -0.181.",
 "The intervals of the practice treat people as drawn one by one. The Spanish survey drew areas and households first, so the true intervals can be wider.",
 "The minutes are estimated from the length of the texts and the number of questions and steps. Nobody has measured them."]
t = t[:i] + '"open_points": ' + json.dumps(points, ensure_ascii=False) + "})" + t[j + 3:]
k = t.index('save("verification.json"'); t = t[:k] + "# verification.json is written by records2.py\n"
open(P + "build.py", "w").write(t)
