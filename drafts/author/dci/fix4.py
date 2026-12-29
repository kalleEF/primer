import sys, re, json; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
from resolve import resolve
D = "/home/claude/work/v16/draft/decomposing-the-concentration-index/"; P = "/home/claude/work/v16/p/dci/"
s = open(D + "sheet.md").read()
i = s.index("```r"); j = s.index("```", i + 4)
s = s[:i] + '''```r
# dt: rows of people. outcome (yes/no as 1/0, or a number), income, weight, x1...
library(data.table)
stopifnot(!anyNA(dt), all(dt$weight > 0), is.numeric(dt$income),
  uniqueN(dt$outcome) > 2 || all(dt$outcome %in% 0:1))
X <- model.matrix(outcome ~ x1 + x2, dt)
parts <- function(r) {
  y <- dt$outcome[r]; w <- dt$weight[r]; income <- dt$income[r]
  # Rank: middle of the stretch that people with the same income cover
  g <- data.table(income, w)[, .(w = sum(w)), keyby = income]
  R <- ((cumsum(g$w) - g$w / 2) / sum(g$w))[match(income, g$income)]
  # Index of a column before the division by the mean of the outcome
  absolute <- function(x) 2 * sum(w * x * (R - 0.5)) / sum(w)
  mu <- sum(w * y) / sum(w); C <- absolute(y) / mu
  b <- lm.wfit(X[r, ], y, w)$coefficients[-1]
  part <- b * apply(X[r, -1, drop = FALSE], 2, absolute) / mu
  c(index = C, 100 * c(part, rest = C - sum(part)) / C)
}
n <- nrow(dt); result <- parts(1:n) # the index, then per cent of it
# Intervals from 500 new samples of people (with clusters: whole clusters)
draws <- replicate(500, parts(sample(n, replace = TRUE)))
cbind(result, t(apply(draws, 1, quantile, c(0.025, 0.975))))
''' + s[j:]
open(D + "sheet.md", "w").write(s)
edit(D + "sheet.md", [
 ("- Single categories read alone. Add up the rows of a variable.", "- Single categories read alone. Add up the rows of a variable.\n- Index and contributions from two versions of the index."),
 ("- [Probit models with contributions that depend on the category left out.]{C5}\n", ""),
 ("We decomposed the concentration index of [outcome] with a linear model that contained [characteristics].", "We decomposed the relative concentration index of [outcome] (Wagstaff et al. 2003) with a weighted linear model that contained [characteristics]. [For yes/no outcomes, a binomial model with identity link is an alternative.]{C5}"),
 ("Income was not part of the model. Intervals come from a bootstrap (500 samples).", "Income was not part of the model. Intervals come from a bootstrap (500 samples of the primary units of the survey)."),
 ("S1 S2 S3", "S1 S2 S3 S6 S11"),
])
t = open(D + "practice/sheet_test.R").read()
t = t.replace('two_cov <- function(v) 2 * cov.wt(cbind(v, dt$rank), dt$weight, method = "ML")$cov[1, 2]', '''line <- dt[, .(w = sum(weight)), keyby = income]
line[, rank := (cumsum(w) - w / 2) / sum(w)]
dt[line, rank := i.rank, on = "income"]
two_cov <- function(v) 2 * cov.wt(cbind(v, dt$rank), dt$weight, method = "ML")$cov[1, 2]''')
a = t.index("# The lines of the sheet against the second calculation")
t = t[:a] + '''# The lines of the sheet against the second calculation
second <- c(coef(m)[["x1"]] * two_cov(dt$x1), coef(m)[["x2"]] * two_cov(dt$x2),
  two_cov(residuals(m)))
results <- data.table(
  quantity = c("index", "x1, per cent", "x2, per cent", "rest, per cent"),
  # From the lines of the cheat sheet
  value = c(result[["index"]], result[["x1"]], result[["x2"]], result[["rest"]]),
  # From the covariances. The rest is the index of the residuals.
  expected = c(two_cov(dt$outcome) / mean_y, 100 * second / two_cov(dt$outcome))
)
results
'''
open(D + "practice/sheet_test.R", "w").write(t)
edit(D + "tutor.md", [
 ("- **\"Education explains 39 per cent of the inequality, so education policy would remove 39 per cent.\"**", "- **\"Education explains 42 per cent of the inequality, so education policy would remove 42 per cent.\"**"),
 ("- **\"An index near zero has no parts.\"**", "- **\"One row of a variable tells something of its own.\"** In the practice, medium education goes from +3 to −4 per cent if another level is left out. Only the sum stays {C5}.\n- **\"An index near zero has no parts.\"**"),
 ("Does it matter for health? Do the poor have more of it?", "Does it go along with health? Do poorer people have more of it?"),
 ("Experiments: 1. Strong but even: education contributes 0, the index is −0.047. 2. Jobs for everybody: the index goes from −0.16 to −0.105. 3.", "Experiments: 1. Strong but even: education contributes 0, the index is −0.047. 2. Jobs for everybody: the index goes from −0.16 to −0.105. For the even spread, set the points of no job back to 20 and both sliders to 12 per cent: −0.08. 3."),
 ("The table was made from the article by adding up the rows of each variable. The authors themselves name single categories, such as the poorest fifth with 31 per cent. If the learner finds other numbers in the article, this is the reason.\n\nThe most common error is to call 79 per cent a success. Half of it is income. The second one is to read the 6 per cent for mental health as an effect of treatment. Ask what the coefficient of 0.33 compares: children with and without a prescription, alike in all other characteristics of the model.",
  "The table was made from the article by adding up the rows of each variable. The authors themselves name single categories, such as the poorest fifth with 31 per cent. If the learner finds other numbers in the article, this is the reason.\n\nThe core of the case is the check of the index {C19 C20}. The five shares give −0.16 between the groups, or about −0.165 with the gradient inside them. Divided by 1 − 0.257, this is −0.222, close to the printed −0.224. The contributions, however, are products of the usual kind. The conclusion that two versions were mixed is an inference of the author of the primer. Say so if the learner asks, and mention that the article does not name its version.\n\nA common error is to read the 6 (or 8) per cent for mental health as an effect of treatment. Ask what the coefficient of 0.33 compares: children with and without a prescription, alike in all other characteristics of the model."),
 ("- **Q2:** if −0.4 comes out, the share of the outcome is missing. If 20 comes out, the learner forgot to divide by the mean.\n- **Q5:** the answer needs both ingredients. \"It has no effect\" is only half of it, since the effect is large.\n- **Q8:** the rest is a statement on the model. Ask what income does in the ranking.\n- **Q10:** accept every answer that names association and the fixed ranking.",
  "- **Q1:** −0.0375 comes from coefficient times index. Ask how many adults are obese.\n- **Q2:** 80 compares the two indices and leaves out the share of poor sleep. 2.4 is the contribution times 100, before it is compared with −0.10.\n- **Q4:** three signs belong together: the coefficient, the own index, and the index of obesity.\n- **Q5:** the answer needs both ingredients. \"It has no link\" is wrong, since the link is strong.\n- **Q8:** the rest is a statement on the model. Ask what income does in the ranking.\n- **Q11:** accept every answer that names association and the fixed ranking."),
 ("- **whole-variable:** `sum(per_cent)` gives 42.2. The rest is `100 * (index - sum(parts$contribution)) / index`, 47.9 per cent.", "- **whole-variable:** the rows are 38.9 and 3.3 with high education left out, 45.7 and −3.6 with low education left out. The sum is 42.2 both times."),
 ("- **smoking:** index −0.085, education −0.064 (75 per cent), born abroad +0.029 (−34 per cent).", "- **smoking:** index −0.085, education −0.063 (75 per cent, about 59 to 104), born abroad +0.029 (−34 per cent). The limits of education are about −0.074 and −0.055 in units of the index and differ a little with every seed."),
 ("- **Chronic illness** is slightly more frequent among higher incomes here. The survey asks for any long-term problem, also mild ones that a doctor has to find first.", "- **Chronic illness** is slightly more frequent among higher incomes here. Possible reasons are that the survey asks for any long-term problem, also mild ones that a doctor has to find first, and that people with higher incomes are somewhat older in this group. Nobody has tested them here."),
])
# toy example
edit(P + "toy.html", [
 ("low education, no job, and a rest that everybody shares. The numbers are invented.", "low education, no job, and a level that is the same for everybody. The numbers are invented."),
 ("</svg>everybody alike</span>", "</svg>the same for everybody</span>"), ("</svg>not measured, or rest</span>", "</svg>not measured (in the index: rest)</span>"),
 ("The rectangle is wide, but it has no height, because the characteristic is spread evenly over the incomes. The poor and the rich have the same burden from it.", "The rectangle is wide, but it has no height, because the characteristic is spread evenly over the incomes. It has become a line on the axis."),
 ("The index falls to −0.05, although pain has become more frequent. An important cause of ill health and a characteristic behind the inequality in health are two different things.", "The index falls to −0.05, although pain has become more frequent. What goes along with much pain and what goes along with the inequality in pain are two different things."),
 ("A programme finds a job for everybody, and the pain that goes along with having no job disappears.", "Suppose that a programme finds a job for everybody, that the pain which goes along with having no job really ends with it, and that nobody moves in the ranking by income."),
 ("Pain falls from 10 to 7.6 per cent on average, most of all among the poor.", "Pain falls from 10 to 7.6 per cent on average, most of all in the poorest fifth."),
 ("The contribution of −0.08 answers another question: what if joblessness were spread evenly, 12 per cent in each fifth? Try it: the index is then exactly −0.08. A contribution is about the spread of a characteristic and not about its removal.", "The contribution of −0.08 answers another question: what if joblessness were spread evenly? Try it: set the points of no job back to 20 and both sliders for no job to 12 per cent. The index is then exactly −0.08. A contribution describes an even spread. The removal of a characteristic is another question, and it needs assumptions like the two above."),
 ("In this country, something that nobody has measured also makes pain more frequent among the poor.", "In this country, pain also goes along with something that nobody has measured and that is more frequent among poorer people."),
 ("But the team knows as little as before: whatever makes pain more frequent among the poor now has the name \\\"income\\\", and income is what ranks the people in the index.", "But the team knows as little as before: whatever else goes along with pain and is more frequent among poorer people now has the name \\\"income\\\", and income is what ranks the people in the index."),
 ('{ key: "e1", label: "Points, low education"', '{ key: "e1", label: "Points of pain, low education"'), ('{ key: "e2", label: "Points, no job"', '{ key: "e2", label: "Points of pain, no job"'),
 ('{ key: "base", label: "Points, everybody"', '{ key: "base", label: "Points of pain, everybody"'), ('{ key: "hidden", label: "Not measured"', '{ key: "hidden", label: "Points per step to the poorer fifth, not measured"'),
 ("      areas.bar(from, to, height, `piece ${kind}`, 0);\n      if (to - from > 0.01) areas.text((from + to) / 2, height, plain(3)(contribution), { dy: height < 0 ? 16 : -7 });",
  "      areas.bar(from, to, height, `piece ${kind}`, 0);\n      // A rectangle without height becomes a thick line on the axis\n      if (Math.abs(height) < 0.004 && to - from > 0.01) areas.line([[from, 0], [to, 0]], `flat ${kind}`);\n      const name = kind === \"job\" ? \"no job\" : \"low education\";\n      if (to - from > 0.01) areas.text((from + to) / 2, height, `${name} ${plain(3)(contribution)}`, { dy: height < 0 ? 16 : Math.abs(height) < 0.004 ? -10 : -7 });"),
 (".names {", ".flat { fill: none; stroke-width: 6; }\n.flat.education { stroke: var(--mark); }\n.flat.job { stroke: var(--ink); }\n.names {"),
 ("Less pain for everybody can go along with a larger index. This is the relative side of the concentration index: the same differences count for more if the average is small.", "Less pain for everybody can go along with a larger index. This is the relative side of the concentration index: the same differences count for more if the average is small."),
])
