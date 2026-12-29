import sys, re, json; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/oaxaca-blinder-decomposition/"; P = "/home/claude/work/v16/p/oax/"
edit(D + "practice/practice.Rmd", [("It is not adjusted for the number of people in the household, other than in the explainer.", "It is not adjusted for the number of people in the household, unlike the income in the explainer.")])
edit(P + "build.py", [
 ('"Differences in the measured characteristics made up 28.6 to 51.2 per cent of the gap in daily smoking between apprentices and pupils in 2008 and 2017, depending on the sample and the model."', '"Differences in the measured characteristics made up 28.6 to 51.2 per cent of the gap in daily smoking between apprentices and pupils in 2008 and 2017, depending on the sample and the model. The largest contributions were cannabis use in the past month (12.9 to 16.9 per cent), money received (8.7 to 12.8), alcohol use (4.3 to 8.0), and smoking of the mother (4.4 to 5.2) and the father (3.4 to 4.9). Without cannabis and alcohol, the characteristics made up 17.9 to 34.8 per cent."'),
 ('and Table 3")])\np.claim("C3"', 'and Tables 3 and 4")])\np.claim("C3"'),
 ('all characteristics are groups and the regressions are linear, the Oaxaca-Blinder decomposition and the Kitagawa decomposition give the same result."', 'all characteristics are groups, the regressions are linear and the averages of both groups are the weights, the Oaxaca-Blinder decomposition and the Kitagawa decomposition give the same result."'),
 ('and the difference of the intercepts. The composition part does not change."', 'and the difference of the intercepts. According to Jann, these rows can only be interpreted for variables with a natural zero. The composition part does not change."'),
 ('sports events 0.9 and trust in health care 1.7 points."', 'sports events 0.9 and trust in health care 1.7 points. At the 5 per cent level, the article marks education, financial strain, trust in others, sports events and trust in health care."'),
 # Q3 Q4 Q6 Q7 Q9 Q11 Q12 Q15
 ('("Because each line runs through the mean of x and the mean of y of its group", True,', '("Because each line runs through the means of its group", True,'),
 ('("People in A are taller, which goes along with larger lungs. With equal height, the gap would be about 60 ml larger.", True,', '("With equal height, the gap would be about 60 ml larger.", True,'),
 ('("People in A are smaller, and this makes up 60 ml of the gap.", False,', '("People in A are smaller, which makes up 60 ml of the gap.", False,'),
 ('("Income and education go along with each other. In the first model, income stood for some of the education as well.", True, "Yes.', '("In the first model, income also stood for some of the education.", True, "Yes. Both go along with each other.'),
 ('In the article, the authors used the coefficients of the district in which income matters most.', 'In the article, the authors used the coefficients of the district with the steeper line for income.'),
 ('in the district in which income matters most. Seen from the other district', 'and they took the line of the district in which health differs most by income. Seen from the other district'),
 ('"In a study of wages, 9 per cent of a gap of 20 per cent remain after education, age and profession. Which statement do the numbers support?"', '"In a study, women earn 20 per cent less than men. After education, age and profession, 9 of these 20 points remain. Which statement do the numbers support?"'),
 ('("At the same education, age and profession, a difference remains. It can contain discrimination and all characteristics that were not measured.", True, "Yes. This is all that the remaining part shows."),', '("Women and men who are alike in the three characteristics still differ.", True, "Yes. Discrimination and all characteristics that were not measured can stand in this part."),'),
 ('("The discrimination is 9 per cent.", False,', '("Discrimination of women makes up 9 of the 20 points.", False,'),
 ('("There is no discrimination in the other 11 per cent, because they are explained.", False,', '("The other 11 points are fair, because education, age and profession explain them.", False,'),
 ('("Visits to a psychiatrist in the last year", True, "Yes. The visits are a consequence of the depression, so they \\"explain\\" it without telling anything about work."),', '("Visits to a psychiatrist", True, "Yes. The visits are a consequence of the depression, so they \\"explain\\" it without telling anything about work."),'),
 ('("Country of birth", False,', '("Country of birth of the mother", False,'),
 ('A characteristic belongs into the model only if it can come before the outcome.', 'A characteristic belongs in the model only if it can come before the outcome.'),
 ('("Without it, the coefficients of the characteristics take over a piece of the gap, and the composition part comes out too large.", True, "Yes. A characteristic', '("Without it, the composition part comes out too large.", True, "Yes. The other coefficients take over a piece of the gap. A characteristic'),
 ('("The variable makes the remaining part zero.", False,', '("With it, the remaining part of the gap becomes zero.", False,'),
 ('("Otherwise the smaller group does not count.", False,', '("Without it, the smaller group does not count in the regression.", False,'),
 # tasks
 ('"levels = c(\\"high\\", \\"medium\\", \\"low\\") and sum(composition) in both lines"', '"Write the three names in quotation marks, beginning with high. The two sums differ only in the table they come from."'),
 ('0.03419076, 0.0005, [(-0.1995, "This is the sum of the remaining part.', '0.03419377, 0.0005, [(-0.1995, "This is the sum of the remaining part.'),
 ('0.03419076, 0.0005, [(0.2036, "This is the sum of the remaining part.', '0.03419377, 0.0005, [(0.2036, "This is the sum of the remaining part.'),
 ('"sum(mean_2 * coefficient_1)"]', '"The blank is a sum() over a product of two columns."]'),
 ('p.task("women", "Women and men", "G4",', 'p.task("women", "Women and men", "G1",'),
 ('"split_gap(distress ~ work + income + support + partner + education + age, distress[sex == \\"female\\"], distress[sex == \\"male\\"])"]', '"The first table holds the rows with sex equal to female, the second one those with male. limits_of() takes the same three inputs as split_gap(), and its row composition holds the two limits."]'),
 ('0.1656, 0.002, [(-0.1656, "The sign is turned round: women minus men."), (0.1656+0.1702, "This is the whole gap.")]),', '0.1658984, 0.002, [(-0.1658984, "The sign is turned round: women minus men."), (0.1658984+0.1696042, "This is the whole gap.")]),'),
 ('0.1702, 0.002, [(-0.1702, "The sign is turned round: women minus men."), (0.1702+0.1656, "This is the whole gap.")])],', '0.1696042, 0.002, [(-0.1696042, "The sign is turned round: women minus men."), (0.1696042+0.1658984, "This is the whole gap.")]),\n   c("Lower limit of the composition part", "women_limits[[1]]", "two numbers in `women_limits`", 0.102, 0.02, [(0.01, "This is a limit of the remaining part or of income. Take the row composition.")]),\n   c("Upper limit of the composition part", "women_limits[[2]]", "two numbers in `women_limits`", 0.236, 0.025, [(0.31, "This is a limit of the remaining part. Take the row composition.")])],'),
 ('"Women report 0.34 signs of distress more than men. Half of it, 0.17 points, goes along with the six characteristics. The largest row is workother with +0.19: 21 per cent of the women and 6 per cent of the men have neither a job nor look for one, and these people report more distress. Unemployment works in the other direction with −0.04, because fewer women were unemployed in this group. Be careful with a cause here. Some people have no job because they are ill, and caring for others can lead to both."',
  '"Women report 0.34 signs of distress more than men. Half of it, 0.17 points (0.10 to 0.24), goes along with the six characteristics. Almost all of this belongs to work: +0.15 for its two rows together. The single rows, +0.19 and −0.04, depend on the category that is left out, so nobody should read them. Of the women, 21 per cent have neither a job nor look for one, against 6 per cent of the men. The other half of the gap is less certain (0.00 to 0.31). A report could say: \\"Of the gap of 0.34 points, 0.17 (95 per cent interval 0.10 to 0.24) go along with the measured characteristics, mainly with work.\\" Whether work or illness came first stays open."'),
 # package
 ('"minutes": {"explainer": 21, "toy": 18, "case": 10, "quiz": 24, "practice": 40}', '"minutes": {"explainer": 26, "toy": 18, "case": 12, "quiz": 28, "practice": 46}'),
 ('"The income of the practice is the middle of a bracket, and a quarter of the people did not state it. People without an answer were left out."', '"The income of the practice is the middle of a bracket, and it is not adjusted for the size of the household. A quarter of the people did not state it and were left out."'),
 ('"The Swedish article prints its results as log odds. Its numbers, such as 0.286 and 0.142, can only be shares of people. The primer reads them as percentages."', '"The Swedish article prints its results as log odds. Its numbers, such as 0.286 and 0.142, can only be shares of people. The primer reads them as percentages. The text of the article says that education increased the gap, although its contribution has a minus sign. The primer follows the table."'),
])
t = open(P + "build.py").read()
i = t.index('p.number("Q1"')
t = t[:i] + '''p.claim("C22", "fact", "The authors calculated the decomposition with the logit and the pooled option of a program for Stata. They describe the pooled option as a pooled model \\"as an additional variable\\", whose coefficients serve as the reference.", [("S7", "Methods, Analysis, last paragraph")])
p.claim("C23", "number", "At the age of 40 to 65, the study contained 234 unemployed men, 57.6 per cent of the unemployed. So 172 were women.", [("S7", "Table 1")], "computed", "234 / 0.576 = 406 unemployed people, and 406 - 234 = 172.")

''' + t[i:]
k = t.index('save("verification.json"'); t = t[:k] + "# verification.json is written by records2.py\n"
open(P + "build.py", "w").write(t)
edit(D + "sheet.md", [
 ("[Many outcomes of yes or no: a version with logistic regression.]{C13}", "[Outcomes of yes or no that are rare or very frequent: a version with logistic regression.]{C13}"),
 ("$b^*_j$ is the coefficient of A, of B or their average, from a regression in each group.", "$b^*_j$ comes from a regression in each group. Coefficients of A: what would A gain or lose with the means of B? Of B: the reverse. Average: no direction. [Pooled: only with a variable for the group.]{C9}"),
 ("""# dt: rows of people. group: 1 or 2, outcome, weight, and the variables
f <- outcome ~ x1 + x2
stopifnot(!anyNA(dt), all(dt$weight > 0))
X <- model.matrix(f, dt)
# Means and coefficients of one group
side <- function(k) {
  r <- dt$group == k
  w <- dt$weight[r]
  b <- lm.wfit(X[r, ], dt$outcome[r], w)$coefficients
  list(b = b, mean = colSums(X[r, ] * w) / sum(w))
}
one <- side(1); two <- side(2)
# Contribution of each column with average coefficients
each <- (one$mean - two$mean) * (one$b + two$b) / 2
gap <- sum(one$mean * one$b) - sum(two$mean * two$b)
c(each[-1], composition = sum(each), remaining = gap - sum(each))
# Other choices: the coefficients of group 1 or of group 2
c(sum((one$mean - two$mean) * one$b), sum((one$mean - two$mean) * two$b))
# Interval: repeat with new samples of people from both groups, 500 times
""", """# dt: rows of people. group: 1 or 2, outcome, weight, and the variables
f <- outcome ~ x1 + x2
stopifnot(!anyNA(dt), all(dt$weight > 0))
X <- model.matrix(f, dt)
# Means and coefficients for the row numbers r
side <- function(r) list(mean = colSums(X[r, ] * dt$weight[r]) / sum(dt$weight[r]),
  b = lm.wfit(X[r, ], dt$outcome[r], dt$weight[r])$coefficients)
parts <- function(r1, r2) {
  a <- side(r1); b <- side(r2); d <- a$mean - b$mean
  # Contribution of each column with average coefficients
  each <- d * (a$b + b$b) / 2
  gap <- sum(a$mean * a$b) - sum(b$mean * b$b)
  c(each[-1], composition = sum(each), remaining = gap - sum(each),
    with_1 = sum(d * a$b), with_2 = sum(d * b$b)) # coefficients of 1 or of 2
}
r1 <- which(dt$group == 1); r2 <- which(dt$group == 2)
# Intervals from 500 new samples of people (with clusters: whole clusters)
draws <- replicate(500, parts(sample(r1, replace = TRUE), sample(r2, replace = TRUE)))
result <- parts(r1, r2)
cbind(estimate = result, t(apply(draws, 1, quantile, c(0.025, 0.975))))
"""),
])
edit(D + "practice/sheet_test.R", [
 ("  value = c(sum(each), gap - sum(each), sum((one$mean - two$mean) * one$b),\n    sum((one$mean - two$mean) * two$b)),", "  value = c(result[[\"composition\"]], result[[\"remaining\"]], result[[\"with_1\"]],\n    result[[\"with_2\"]]),"),
])
edit(D + "practice/second_route.R", [
 ("# All values in the order of the tasks\n", """# Interval of the composition part in another way: normal approximation with a jackknife over
# 100 random blocks of people, where each block is left out once
set.seed(3)
block <- sample(rep(1:100, length.out = nrow(people)))
formula_6 <- update(formula, ~ . + work)
without <- sapply(1:100, function(k) {
  rest <- people[block != k, ]
  composition_of(formula_6, rest[rest$sex == "female", ], rest[rest$sex == "male", ])
})
se <- sqrt(99 / 100 * sum((without - mean(without))^2))
limits <- composition + c(-1.96, 1.96) * se

# All values in the order of the tasks
"""),
 ('task = c("category", "category", "borrowed-means", "women", "women"),', 'task = c("category", "category", "borrowed-means", rep("women", 4)),'),
 ('"Composition part, women minus men", "Remaining part, women minus men"),', '"Composition part, women minus men", "Remaining part, women minus men",\n    "Lower limit of the composition part", "Upper limit of the composition part"),'),
 ("value = c(education, education, borrowed, composition, gap - composition)", "value = c(education, education, borrowed, composition, gap - composition, limits)"),
])
edit(D + "tutor.md", [
 ("The mean that comes out lies between the two real means, and it separates the parts.", "The mean that comes out usually lies between the two real means, and it separates the parts. If both parts have different signs, it lies outside."),
 ("Experiments: 1. With 2,800 euros, single parents reach 67.2, and 2.8 points remain. 2. Counting from 1,500 euros changes only the rows: level from 8.4 to 5.4, slope from −4.4 to −1.4. 3.", "The start shows the families of the explainer. Experiments: 1. Two other groups, 54.4 and 65.8 points. With 1,200 euros and their own line, couples reach 61.6, and 7.2 points remain, more than the remaining part of 4.4. 2. The same groups: counting from 1,500 euros changes only the rows, level from 12.0 to 6.0, slope from −7.6 to −1.6. 3."),
 ("With the line of the single parents, 2.8 points remain, and not 4.0. The first experiment shows this.", "With the line of the single parents, 2.8 points remain, and not 4.0. The first experiment shows the same with other numbers."),
 ("The article prints its results as log odds.", "The coefficients come from a pooled model. The authors write that it was a model \"as an additional variable\", which most likely means that the group was in it {C22}. The article prints its results as log odds."),
 ("- **Q8:** a wrong sign is common.", "- **Q6:** ask what the coefficient of income compares, once education is in the model.\n- **Q8:** a wrong sign is common."),
 ("- **women:** composition +0.17, remaining +0.17. The largest row is `workother` with +0.19: 21 per cent of the women and 6 per cent of the men are neither employed nor unemployed, and these people report more distress. Fewer women are unemployed, which gives −0.04.", "- **women:** composition +0.17 (about 0.10 to 0.24), remaining +0.17 (about 0.00 to 0.31). The variable work contributes most, +0.15 for its two rows together. If the learner reads `workother` or `workunemployed` alone, let them leave out another category: the rows change, and the sum stays.\n- **intervals:** the limits differ a little with every seed. The checks allow for it."),
])
