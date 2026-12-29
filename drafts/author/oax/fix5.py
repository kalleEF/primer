import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/oaxaca-blinder-decomposition"; P = "/home/claude/work/v16/p/oax/"
edit(D + "/explainer.md", [
 ("[Cannabis came first, with 13 to 17 per cent of the gap, followed by the money that the young people receive, by alcohol and by parents who smoke. All measured characteristics together made up 29 to 51 per cent, depending on the year and the model. Without cannabis and alcohol, it was 18 to 35 per cent.]{C2}",
  "[Cannabis came first, with 13 to 17 per cent of the gap, and the money that the young people receive second, with 9 to 13 per cent.]{C2} [The place of money is uncertain, because its intervals contain 0.]{C24} [All measured characteristics together made up 29 to 51 per cent, depending on the year and the model. Without cannabis and alcohol, it was 18 to 35 per cent.]{C2}"),
 ("Now count the income from 2,000 euros on. What do both rows of the remaining part become, and their sum?", "Now count the income from 2,200 euros on, the average of both groups. What do both rows of the remaining part become, and their sum?"),
 ("At 2,000 euros, the lines stand at 62.4 and 66.8 points, so the row of the levels is +4.4. The average income is 0.2 thousand euros above the new zero, so the row of the slopes is −2 × 0.2 = −0.4. The sum is 4.0 again. With this zero, income seems to have nothing to do with the remaining part.",
  "At 2,200 euros, the lines stand at 63.6 and 67.6 points, so the row of the levels is +4.0. The average income lies at the new zero, so the row of the slopes is −2 × 0 = 0. The sum is 4.0 again. With this zero, income seems to have nothing to do with the remaining part. With the first one, its row was −4.4."),
 ("The overview primer on causal questions in this area is about them.", "They are the topic of the primer \"Causal questions in social epidemiology\" in this area."),
])
edit(D + "/case.md", [
 ("Log odds of 0.286 would mean that 57 per cent of the women are in distress, so the numbers can only be shares.", "Log odds are the logarithm of share ÷ (1 − share), so the way back is exp(0.286) ÷ (1 + exp(0.286)) = 0.57. This would mean that 57 per cent of the women are in distress, so the numbers can only be shares."),
 ("In this model, women with less education report distress less often, at the same income, support and so on. Since unemployed women have less education, this makes the gap smaller than it could be.", "The row is a product: the difference in education between the two groups, times the coefficient. The article shows the education of the unemployed for women and men together, and it is lower. If this also holds for women, the minus sign means that women with less education report distress less often in this model, at the same income, support and so on. Then their lower education makes the gap smaller than it could be."),
 ("behind the table above stand [172 unemployed women.]{C23}", "behind the table above stand [at most 172 unemployed women, and fewer after people with missing answers were left out.]{C23}"),
])
edit(D + "/practice/practice.Rmd", [
 ("The practice takes about 40 minutes.", "The practice takes about 45 minutes."),
 ("People chose one of ten brackets, and the file holds the middle of the bracket. A quarter of the people did not answer.", "People chose one of ten brackets, and the file holds the middle of the bracket. The outer brackets have no real middle. The author set the lowest one (up to 550 euros) to 450 and the highest one (more than 3,450) to 4,200. A quarter of the people did not answer."),
 ('''  both <- merge(one_side(formula, first), one_side(formula, second), by = "term",
    suffixes = c("_1", "_2"), sort = FALSE)
''', '''  a <- one_side(formula, first)
  b <- one_side(formula, second)
  stopifnot("A category is missing in one of the groups" = setequal(a$term, b$term))
  both <- merge(a, b, by = "term", suffixes = c("_1", "_2"), sort = FALSE)
'''),
])
edit(D + "/sheet.md", [
 ('''# dt: rows of people. group: 1 or 2, outcome, weight, and the variables
stopifnot(!anyNA(dt), all(dt$weight > 0))
X <- model.matrix(outcome ~ x1 + x2, dt)
''', '''# dt: rows of people. group: 1 or 2, outcome, weight, and the variables
x <- c("x1", "x2")  # your variables
stopifnot(!anyNA(dt), all(dt$weight > 0))
X <- model.matrix(reformulate(x), dt)
# Number of columns of each variable: 1, or the categories minus 1
k <- sapply(x, function(v) ncol(model.matrix(reformulate(v), dt)) - 1)
'''),
 ('''  # Contribution of each column with average coefficients
  each <- d * (a$b + b$b) / 2
  gap <- sum(a$mean * a$b) - sum(b$mean * b$b)
  c(each[-1], composition''', '''  # Average coefficients. One contribution for each variable
  each <- d * (a$b + b$b) / 2
  gap <- sum(a$mean * a$b) - sum(b$mean * b$b)
  c(tapply(each[-1], factor(rep(x, k), x), sum), composition'''),
])
edit(D + "/tutor.md", [
 ("- **If `merge()` returns no rows,** the two groups have different columns, for example because a category is missing in one of them.", "- **If `split_gap()` stops with \"A category is missing in one of the groups\",** the two regressions have different columns. Join categories, or leave the variable out. Without this check, `merge()` would drop the row, and both parts would no longer add up to the gap."),
])
edit(P + "build.py", [
 ('p.claim("C2", "number", "Differences in the measured characteristics made up 28.6 to 51.2 per cent of the gap in daily smoking between apprentices and pupils in 2008 and 2017, depending on the sample and the model. The largest contributions were cannabis use in the past month (12.9 to 16.9 per cent), money received (8.7 to 12.8), alcohol use (4.3 to 8.0), and smoking of the mother (4.4 to 5.2) and the father (3.4 to 4.9). Without cannabis and alcohol, the characteristics made up 17.9 to 34.8 per cent.", [("S5", "Results, Oaxaca blinder decomposition analyses, and Tables 3 and 4")])',
  'p.claim("C2", "number", "Differences in the measured characteristics made up 28.6 to 51.2 per cent of the gap in daily smoking between apprentices and pupils in 2008 and 2017, depending on the sample and the model. The largest contributions were cannabis use in the past month (12.9 to 16.9 per cent), money received (8.7 to 12.8), alcohol use (4.3 to 8.0), and smoking of the mother (4.4 to 5.2) and the father (3.4 to 4.9). Without cannabis and alcohol, the characteristics made up 17.9 to 34.8 per cent.", [("S5", "Results, Oaxaca blinder decomposition analyses, and Tables 3 and 4")])\np.claim("C24", "number", "The contribution of the money received has wide intervals that contain 0: 8.7 per cent of the gap in 2008 (-1.1 to 14.8) and 12.8 per cent in 2017 (-7.7 to 20.0).", [("S5", "Table 3")])'),
 ("So 172 were women.", "So 172 were women. The table counts people before those with missing answers were left out of the decomposition."),
 ("1.822546, 0.01,", "1.8233482, 0.005,"), ("(1.320234,", "(1.320208,"), ("0.1658984, 0.002, [(-0.1658984,", "0.1658980, 0.002, [(-0.1658980,"), ("0.1696042, 0.002, [(-0.1696042,", "0.1696037, 0.002, [(-0.1696037,"),
 ("Income is the middle of the stated bracket of the monthly net income of the household, in the highest bracket (more than 3,450 euros) 4,200 euros.", "Income is the middle of the stated bracket of the monthly net income of the household. Two values are assumptions of the author: 450 euros for the lowest bracket (550 euros or less) and 4,200 for the highest (more than 3,450)."),
 ("Reuse allowed with the source: Ministerio de Sanidad and Instituto Nacional de Estadística, Encuesta Nacional de Salud 2011/12. Public file as in the R package enseResp, copied on 29 December 2026. A selection of rows and columns. The ministry takes no part in this use and does not support it.", "Reuse allowed if source and date are named and nothing is distorted (legal notice, Ministry of Health of Spain). Source: INE, Ministerio de Sanidad, ENSE 2011-2012, from R package enseResp (changed 3 June 2026), retrieved 29 December 2026. A selection of rows and columns. The ministry does not support this use."),
 ("The income of the practice is the middle of a bracket, and it is not adjusted for the size of the household.", "The income of the practice is the middle of a bracket, and it is not adjusted for the size of the household. The values for the lowest and the highest bracket (450 and 4,200 euros) are assumptions. With 275 euros for the lowest one, the composition part would be 0.376 in place of 0.363."),
])
