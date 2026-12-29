import sys, re, json; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/decomposing-the-concentration-index/"; P = "/home/claude/work/v16/p/dci/"
t = open(D + "case.md").read()
t = t.replace("{C16}", "{C20}").replace("{C15}", "{C19}").replace("{C17}", "{C16}").replace("The rest is 21 per cent.]{C14}", "The rest is 21 per cent.]{C14 C15}")
open(D + "case.md", "w").write(t)
edit(D + "explainer.md", [("(primer:concentration-index#bounded)", "(primer:concentration-index#versions)")])
edit(P + "build.py", [
 ('"For outcomes of yes or no, contributions from a probit model depend on the choice of the reference groups. Models with a linear link between characteristics and outcome do not have this problem."', '"For an outcome of yes or no, the contribution of a whole variable from a probit model depends on the reference groups. With ordinary least squares and with a binomial model with identity link, only the single rows change and the subtotals stay. The authors reject ordinary least squares for such outcomes, because it ignores their distribution, and recommend the binomial model with identity link."'),
 ('("S6", "Abstract, and Discussion and conclusion")', '("S6", "Abstract, Table 2, and Discussion and conclusion")'),
 ('Kessels and Erreygers call this an artefact, with which nothing has been explained."', 'Kessels and Erreygers call this an artefact, with which nothing has been explained, and including the ranking variable misleading. They advise to leave it out."'),
 ('In the usual decomposition. The regression with the recentred influence function gave a coefficient of 0.001 that was not significant. Within pairs of twins, neither method found a contribution of education."', 'x') if False else ('The regression with the recentred influence function gave a coefficient of 0.001 that was not significant. Within pairs of twins, neither method found a contribution of education."', 'The regression with the recentred influence function gave a coefficient of 0.001 per year of schooling, which was not significant. Within pairs of twins, neither method found a significant contribution of education."'),
 ('"The concentration index of not completing upper secondary school was -0.224 (standard error 0.004)."', '"The concentration index of not completing upper secondary school was -0.224 (standard error 0.004). This gives an interval of about -0.232 to -0.216."'),
 ('"The authors write that the social determinants in the model jointly explained a considerable part of the inequality, 78.87 per cent for all children."', '"According to the authors, the characteristics in the model account together for 78.87 per cent of the inequality among all children, which they call considerable."'),
 ('p.claim("C16", "fact", "The authors state that they did not investigate the causal link between mental health and school completion.", [("S4", "Discussion, Methodological considerations")])',
  'p.claim("C16", "interpretation", "In the results, the authors conclude that a very large part of the inequality would disappear if poorer children had the characteristics of richer ones. In the discussion, they call mental health a central target for reducing it. They also write that their analysis was no study of whether poor mental health causes trouble at school.", [("S4", "Overall assessment of the model, General discussion, and Methodological considerations")])'),
])
t = open(P + "build.py").read()
i = t.index('p.number("Q1"')
t = t[:i] + '''p.claim("C18", "position", "According to the handbook of the World Bank, the rest of the decomposition should be near zero for a well specified model.", [("S1", "chapter 13, p. 159-160")])
p.claim("C19", "number", "Of the children in the five income groups, from the poorest to the richest, 38.6, 29.9, 24.0, 21.5 and 16.8 per cent had not completed upper secondary school, 25.7 per cent of all. The groups had 20,881, 22,875, 23,583, 24,771 and 24,702 children.", [("S4", "Table 1")])
p.claim("C20", "number", "Compared with an index of the usual version, about -0.166, the contributions are income of the parents 52 per cent, their education 25, brothers and sisters 10, mental health of the child 8 and all others 11 per cent. The rest is about -6 per cent.", [("S4", "Tables 1 and 2")], "computed", "From Table 1, the usual index is about -0.165: -0.158 between the five groups, and slightly more with the gradient inside them. Divided by 1 - 0.257, this is -0.222, close to the printed -0.224. The printed contributions are elasticity times index. Their sum of -0.177 is 106 per cent of -0.224 x 0.743 = -0.166.")

''' + t[i:]
j = t.index('p.source("S10"'); e = t.index("\n", j)
t = t[:e + 1] + 'p.source("S11", "methods", False, ["Wagstaff A", "van Doorslaer E", "Watanabe N"], 2003, "On decomposing the causes of health sector inequalities with an application to malnutrition inequalities in Vietnam", "Journal of Econometrics", 112, 1, "207-223", "10.1016/S0304-4076(02)00161-6", "https://doi.org/10.1016/S0304-4076(02)00161-6", open=False, read="not_read", used_for="The article that introduced the method, to be cited in a methods section. It was not read and supports no statement.", registry=X)\n' + t[e + 1:]
k = t.index('p.source("S6"'); q = t.index("\n", k); t = t[:k] + t[k:q].replace('"methods", False,', '"methods", True,') + t[q:]
open(P + "build.py", "w").write(t)
edit(P + "build.py", [
 # Q2 Q3
 ('Noise goes along with a third of the poor sleep, but it is spread less unequally than poor sleep itself.', 'Noise goes along with 30 per cent of the poor sleep, but it is spread less unequally than poor sleep itself.'),
 ('("Nothing, because it is spread evenly over the incomes", True,', '("Nothing", True,'), ('"Yes. Its own index is zero, and so is the product."', '"Yes. It is spread evenly over the incomes, so its own index is zero, and so is the product."'),
 ('Smoking is still an important cause of lung disease in this country. It only does not make the poor more ill than the rich.', 'Smoking goes along with much lung disease in this country. It is as frequent among poorer as among richer people, so it does not go along with the inequality.'),
 ('For the inequality, it also matters who smokes.', 'For the inequality, it also counts who smokes.'),
 # Q4
 ('("It has a negative percentage: without this characteristic, obesity would be even more concentrated among poorer people.", True, "Yes. More obesity where the richer people live works against the inequality."),', '("It has a negative percentage and works against the inequality.", True, "Yes. There is more obesity where the richer people live. Without this characteristic, obesity would be even more concentrated among poorer people."),'),
 # Q5
 ('loneliness raises depression everywhere by a similar amount and does not make it more unequal.', 'the 20 points stand beside every income alike and add nothing to the inequality.'),
 ('loneliness may still matter a lot.', 'loneliness can still count for a lot.'),
 ('Causes of cases and characteristics behind the inequality are two lists with a different order. A programme against loneliness could prevent much depression and leave the inequality as it is.', 'What goes along with many cases and what goes along with the inequality are two lists with a different order.'),
 # Q7
 ('("Neither: in B, the rest only has the new name \\"income\\".", True, "Yes. Whatever goes along with income and was not measured now stands in this row."),', '("Neither: in B, most of the rest is now called income.", True, "Yes. Whatever goes along with income and was not measured now stands in this row, together with a piece of the other characteristics."),'),
 ('It is best to report the result with and without income.', 'Some textbooks see a small rest as a sign of a good model, others call income in such a model misleading. This primer advises to show the result without income, or both versions.'),
 # Q10
 ('("If damp housing were spread evenly over the incomes, with the same number of damp flats, the index would be −0.10 in this model.", True, "Yes. This is the thought experiment behind a contribution."),', '("With an equal spread of the damp flats, the index would be −0.10.", True, "Yes. This is the thought experiment behind a contribution: the same number of damp flats, spread evenly over the incomes."),'),
 ('("If all damp flats were repaired, the index would be −0.10.", False,', '("If all damp flats in the country were repaired, the index would be −0.10.", False,'),
 # Q11
 ('The researchers in Lund found 28 per cent with the usual method, and close to nothing with a method that also lets the ranking change. Within pairs of twins, who share their childhood, neither method found a contribution. This is one study, and it shows how much can depend on the assumptions.', 'Heckley and colleagues found 28 per cent with the usual method, and no clear link with a method that also lets the ranking change. Within pairs of twins, who share their childhood, neither method found a clear contribution. This is one study, and it shows how much can depend on the assumptions.'),
 # Q12
 ('"Think of the rectangle: what gives its width, and what its height?"', '"One part is the share of the outcome that goes along with the characteristic. The other one is its unequal spread."'),
 ('("Its mean in the poorest and in the richest fifth", False,', '("Its mean in the poorest and in the richest fifth, and its p-value", False,') if False else ('("Its p-value and its own concentration index", False,', '("Its p-value, its mean and the number of people in the study", False,'),
 ('"Width: coefficient × mean ÷ mean of the outcome. Height: the concentration index of the characteristic, with the same ranking.', '"The share of the outcome is coefficient × mean ÷ mean of the outcome. The spread is the concentration index of the characteristic, with the same ranking.'),
 # Q14
 ('("It goes along with a large share of the outcome.", True, "Yes. A flat rectangle needs a large width for the same area."),', '("It goes along with much of the outcome.", True, "Yes. A small second factor needs a large first one for the same product."),'),
 ('("It has the opposite sign.", False,', '("Its own index has the opposite sign.", False,'),
 ('"Think of the two rectangles with the same area."', '"The contribution is a product of two numbers. One of them is small here."'),
 ('"Width times height is the same for both. If the height is small, the width has to be large: a characteristic that many people have, or one with a strong link with the outcome."', '"Share of the outcome times own index gives the same product for both. If the own index is small, the share has to be large: a characteristic that many people have, or one with a strong link with the outcome."'),
 # Q15
 ('("Much of the inequality does not go along with the characteristics that were measured.", True,', '("Much of the inequality is still without a name.", True,'),
 ('"Yes. It is an open question and no failure."', '"Yes. It does not go along with the characteristics in the model. This is an open question."'),
 ('("The calculation is wrong.", False,', '("The calculation is wrong, and parts are missing.", False,'),
 # Q16
 ('("In a model with education, age and illness, low education goes along with 39 per cent of the income-related inequality in inactivity.", True, "Yes. It names the model and claims no cause."),', '("Education goes along with 42 per cent of the inequality.", True, "Yes. It claims no cause. The report should also name the other characteristics of the model."),'),
 ('("Low education causes 39 per cent of the inequality in inactivity.", False,', '("Low education causes 42 per cent of the inequality in inactivity.", False,'),
 ('("39 per cent of inactive people have low education.", False,', '("42 per cent of the inactive people in Spain have a low education.", False,'),
 ('("Better schools would lower the inequality by 39 per cent.", False,', '("Better schools would lower the inequality in inactivity by 42 per cent.", False,'),
 ('"Which sentence tells the reader what the number depends on?"', '"Which sentence stays with a description?"'),
 ('"Which sentence may stand in a report on a decomposition?"', '"In a decomposition for Spain, education contributes 42 per cent to the income-related inequality in physical inactivity. Which sentence may stand in the report?"'),
 ('The first sentence says both. The others turn', 'The right sentence says so. The others turn'),
])
