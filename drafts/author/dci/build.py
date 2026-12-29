import sys, json
sys.path.insert(0, "/home/claude/work")
import pack
pack.DAY = "2026-12-29"
D = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/work/v16/draft/decomposing-the-concentration-index"
p = pack.Pack(D); X = "Crossref"
p.source("S1", "handbook", True, ["O'Donnell O", "van Doorslaer E", "Wagstaff A", "Lindelow M"], 2008, "Analyzing Health Equity Using Household Survey Data: A Guide to Techniques and Their Implementation", "World Bank", doi="10.1596/978-0-8213-6933-3", url="https://documents1.worldbank.org/curated/en/633931468139502235/pdf/424800ISBN978011OFFICIAL0USE0ONLY10.pdf", read="part", used_for="Chapter 13: the formula, the share of the outcome, the rest and the example of children in Vietnam.", registry=X)
p.source("S2", "methods", True, ["Kessels R", "Erreygers G"], 2016, "Structural equation modeling for decomposing rank-dependent indicators of socioeconomic inequality of health: an empirical study", "Health Economics Review", 6, 1, "56", "10.1186/s13561-016-0134-2", "https://doi.org/10.1186/s13561-016-0134-2", used_for="Why income as a characteristic makes the rest disappear, and why the usual method looks at health only.", registry=X)
p.source("S3", "methods", True, ["Heckley GA", "Gerdtham UG", "Kjellsson G"], 2014, "A New Approach to Decomposition of a Bivariate Rank Dependent Index Using Recentered Influence Function Regression", "Working Papers 2014:36, Department of Economics, Lund University", url="https://lup.lub.lu.se/search/files/195210729/WP14_36.pdf", read="part", used_for="The conditions of the usual method, an alternative, and the comparison of both with Swedish twins. The article appeared in 2016 in the Journal of Health Economics (doi 10.1016/j.jhealeco.2016.03.006).", registry="Publisher page")
p.source("S4", "application", True, ["Vaezghasemi M", "Mosquera PA", "Gustafsson PE", "Nilsson K", "Strandh M"], 2020, "Decomposition of income-related inequality in upper secondary school completion in Sweden by mental health, family conditions and contextual characteristics", "SSM - Population Health", 11, None, "100566", "10.1016/j.ssmph.2020.100566", "https://doi.org/10.1016/j.ssmph.2020.100566", used_for="The real-world example with all numbers.", registry=X)
p.source("S5", "application", True, ["Amroussia N", "Gustafsson PE", "Mosquera PA"], 2017, "Explaining mental health inequalities in Northern Sweden: a decomposition analysis", "Global Health Action", 10, 1, "1305814", "10.1080/16549716.2017.1305814", "https://doi.org/10.1080/16549716.2017.1305814", used_for="The example of the rows of age that cancel each other out.", registry=X)
p.source("S6", "methods", False, ["Yiengprugsawan V", "Lim LLY", "Carmichael GA", "Dear KBG", "Sleigh AC"], 2010, "Decomposing socioeconomic inequality for binary health outcomes: an improved estimation that does not vary by choice of reference group", "BMC Research Notes", 3, 1, "57", "10.1186/1756-0500-3-57", "https://doi.org/10.1186/1756-0500-3-57", used_for="Outcomes of yes or no, and the category that is left out.", registry=X)
p.source("S7", "teaching", True, ["World Health Organization"], 2024, "Health inequality monitoring: harnessing data to advance health equity. Chapter 25: Further quantitative inequality analysis approaches and measures", "World Health Organization", url="https://whoequity.github.io/book_2024/4_analysis-reporting/Chapter25.html", read="part", used_for="The current WHO handbook on decompositions, with the result for 34 European countries.", registry="Publisher page")
p.source("S8", "software", False, ["Devleesschauwer B", "Willimès S", "Van Malderen C", "Konings P", "Speybroeck N", "Meili K"], 2023, "rineq: Concentration Index and Decomposition for Health Inequalities", "CRAN", None, None, None, "10.32614/CRAN.package.rineq", "https://cran.r-project.org/package=rineq", read="part", used_for="A finished R package for the method, for readers who want one.", registry=X)
p.source("S9", "data", True, ["Instituto Nacional de Estadística", "Ministerio de Sanidad"], 2025, "Encuesta de Salud de España 2023 (ESdE 2023): Metodología", "Instituto Nacional de Estadística", url="https://ine.es/metodologia/t15/esde23_meto.pdf", read="part", used_for="Data of the practice: sample, fieldwork, interviews and weights.", registry="Publisher page")
p.source("S10", "software", False, ["Gonzalo Almorox E"], 2026, "enseResp: Information on the Spanish Health Survey", "GitHub", url="https://github.com/ropenspain/enseresp", read="part", used_for="R package with the public files of the survey and their code lists, from which the data file was made.", registry="Publisher page")

p.claim("C1", "number", "For 34 European countries and the years 2003 to 2016, income-related inequality in self-reported poor or fair health was split among five conditions: income security and social protection 35 per cent, living conditions 29, social and human capital 19, health services 10, employment and working conditions 7 per cent.", [("S7", "Box 25.2, European health equity status report")])
p.claim("C2", "fact", "Wagstaff, van Doorslaer and Watanabe introduced the decomposition of the concentration index in 2003 with the height for age of children in Vietnam in 1993 and 1998.", [("S2", "section The health-oriented decomposition"), ("S1", "chapter 13, p. 159-161")])
p.claim("C3", "definition", "With a linear regression, the concentration index of health is the sum of the concentration indices of the characteristics, each multiplied by the elasticity of health with respect to it (coefficient times mean over the mean of health), plus a rest from the residuals. The rest is the inequality that the characteristics do not account for.", [("S1", "chapter 13, equations 13.1 and 13.2, p. 160"), ("S2", "section The health-oriented decomposition, equation 7")])
p.claim("C4", "number", "In a decomposition of income-related inequality in mental distress in northern Sweden, the ages 45 to 64 had a contribution of 13.9 per cent and the ages 65 to 84 of -15.6 per cent. The text names age with 11.3 per cent among the largest contributors, from adjusted percentages that leave out negative contributions.", [("S5", "Table 2, and Results, Income-related inequality in mental health")])
p.claim("C5", "fact", "For outcomes of yes or no, contributions from a probit model depend on the choice of the reference groups. Models with a linear link between characteristics and outcome do not have this problem.", [("S6", "Abstract, and Discussion and conclusion")])
p.claim("C6", "fact", "If the fractional rank is a characteristic in the linear regression, the rest is zero. With a variable that is closely related to it, such as income, it is close to zero. Kessels and Erreygers call this an artefact, with which nothing has been explained.", [("S2", "section The health-oriented decomposition, last paragraph but one")])
p.claim("C7", "interpretation", "Without exogenous characteristics, the usual decomposition is a simple descriptive accounting exercise, and its contributions cannot be read as causal.", [("S3", "Introduction, p. 4-5"), ("S2", "Discussion")])
p.claim("C8", "fact", "The usual decomposition explains health with a regression and holds the ranking by income fixed. It assumes that the characteristics that go along with health do not affect the rank. The index itself is a covariance of health and rank.", [("S3", "p. 4-6 and 12-13"), ("S2", "Background")])
p.claim("C9", "number", "With data on Swedish twins, years of schooling contributed 28 per cent to the income-related inequality in health in the usual decomposition. The regression with the recentred influence function gave a coefficient of 0.001 that was not significant. Within pairs of twins, neither method found a contribution of education.", [("S3", "Tables II and III, p. 27-33")])
p.claim("C10", "fact", "The study used Swedish registers on all 116,812 children born in Sweden in 1991. The outcome was not having completed upper secondary education in 2010, at the age of 19. Families were ranked by the mean income of the parents over ten years.", [("S4", "Methods, Study sample, Outcome variable and Statistics")])
p.claim("C11", "definition", "Poor mental health of the child was defined by a prescription of drugs of the groups N05 or N06 in 2005 to 2009. Children without a prescription were counted as healthy.", [("S4", "Methods, Children's health")])
p.claim("C12", "number", "The concentration index of not completing upper secondary school was -0.224 (standard error 0.004).", [("S4", "Results, Income-related inequality in school completion")])
p.claim("C13", "number", "Poor mental health of the child had a coefficient of 0.326, an elasticity of 0.137 and a concentration index of -0.096, and contributed 5.87 per cent. Having no Swedish parent had a coefficient of -0.002, an elasticity of -0.001 and an index of -0.546, and contributed -0.24 per cent.", [("S4", "Table 2, columns for all")])
p.claim("C14", "number", "Contributions to the index of -0.224, with the rows of each variable added up: income of the parents 38.9 per cent, education of the parents 18.4, brothers and sisters 7.8, mental health of the child 5.9, not living with both parents 3.2, mental health of the parents 2.7, all others 2.1, rest 21.1 per cent.", [("S4", "Table 2, columns for all")], "computed", "Sums of the rows of Table 2: income -3.42 + 0.59 + 10.98 + 30.79, education -0.64 + 1.52 + 10.11 + 7.38, siblings 0.96 - 0.37 + 7.19, parents' mental health 0.84 + 0.29 + 1.54.")
p.claim("C15", "fact", "The authors write that the social determinants in the model jointly explained a considerable part of the inequality, 78.87 per cent for all children.", [("S4", "Results, Overall assessment of the model")])
p.claim("C16", "fact", "The authors state that they did not investigate the causal link between mental health and school completion.", [("S4", "Discussion, Methodological considerations")])
p.claim("C17", "fact", "The health survey of Spain 2023 selected one adult in each sampled dwelling. People answered on the internet first, and then with interviewers, from September 2023 to August 2024.", [("S9", "pp. 8-11 and 19")])

p.number("Q1", "core", "G1", "In a country, 20 per cent of the adults have high blood pressure. Obesity goes along with 25 percentage points more high blood pressure, 16 per cent of the adults are obese, and the concentration index of obesity is −0.15. How large is the contribution of obesity to the concentration index of high blood pressure? Give three decimals.", -0.03, 0.0012, 3,
  [(-0.0375, "You multiplied the coefficient by the index. The first ingredient is the share of the outcome: coefficient times mean of the characteristic, over the mean of the outcome."),
   (-0.006, "The division by the mean of the outcome, 0.20, is missing."),
   (0.2, "This is the share of the outcome that goes along with obesity. Multiply it by the index of obesity."),
   (0.03, "Mind the sign: obesity is concentrated among poorer people."),
   (-0.15, "This is the index of obesity itself.")],
  ["Which share of all high blood pressure goes along with obesity?", "0.25 × 0.16 ÷ 0.20 = 0.20"],
  "Share of the outcome: 0.25 × 0.16 ÷ 0.20 = 0.20. Contribution: 0.20 × −0.15 = −0.03.",
  "explainer#steps", ["C3"])
p.number("Q2", "core", "G1", "The concentration index of poor sleep is −0.10. Noise at night goes along with 30 per cent of all poor sleep, and its own concentration index is −0.08. How many per cent of the inequality go along with noise?", 24, 0.5, 0,
  [(80, "This compares the two indices. The share of the outcome is missing."),
   (30, "This is the share of poor sleep. The question asks for the share of the inequality."),
   (2.4, "The contribution is −0.024. Compare it with the index of −0.10."),
   (-24, "Both indices have the same sign, so the contribution points in the direction of the inequality.")],
  ["First the contribution in units of the index, then its share of −0.10."],
  "Contribution: 0.30 × −0.08 = −0.024. This is 24 per cent of −0.10. Noise goes along with a third of the poor sleep, but it is spread less unequally than poor sleep itself.",
  "explainer#steps", ["C3"], unit="%")
p.choice("Q3", "core", "G2", "In a country, 40 per cent of all lung disease goes along with smoking. Smoking is equally frequent at all incomes. What does it contribute to the concentration index of lung disease?",
  [("Nothing, because it is spread evenly over the incomes", True, "Yes. Its own index is zero, and so is the product."),
   ("40 per cent of the index", False, "This is the share of the disease. The second ingredient, the unequal spread, is missing."),
   ("More than any other characteristic", False, "Its link with the disease is strong. For the inequality, it also matters who smokes."),
   ("It depends on how many people have lung disease", False, "The second ingredient is zero, whatever the first one is.")],
  ["What is the concentration index of a characteristic that is equally frequent everywhere?"],
  "A contribution is the share of the outcome times the own index of the characteristic, 0.40 × 0 = 0. Smoking is still an important cause of lung disease in this country. It only does not make the poor more ill than the rich.",
  "explainer#idea", ["C3"])
p.choice("Q4", "core", "G2", "Obesity is concentrated among poorer people in a country. Living in the countryside goes along with more obesity, and people there have higher incomes than in the cities. What does the row of this characteristic look like in the decomposition?",
  [("It has a negative percentage: without this characteristic, obesity would be even more concentrated among poorer people.", True, "Yes. More obesity where the richer people live works against the inequality."),
   ("It has a positive percentage, because it goes along with more obesity.", False, "The sign of the coefficient is only one half. Who has the characteristic is the other one."),
   ("It is zero, because the countryside is no cause.", False, "The calculation does not ask for causes. Both ingredients differ from zero."),
   ("It has a positive percentage, because rural people are poorer.", False, "In this country, they have higher incomes.")],
  ["Which sign has the own index of the characteristic, and which one the index of obesity?"],
  "The link with obesity is positive, and the own index is positive as well, because the characteristic is concentrated among richer people. The product is positive. The index of obesity is negative, so in per cent of it, the contribution is negative.",
  "explainer#rows", ["C3"])
p.text("Q5", "core", "G2", "An officer reads that loneliness goes along with more depression than any other characteristic in a study: 20 percentage points. She concludes: \"Loneliness must be the main reason why depression is concentrated among poorer people.\" In the table, it contributes 3 per cent. Explain to her how both can be true.",
  [(2, "Says that a contribution needs two ingredients: the link with depression (with the frequency of loneliness) and the unequal spread of loneliness over the incomes."),
   (2, "Concludes that loneliness must be about equally frequent at all incomes, or rare, so that the product is small."),
   (1, "Adds that loneliness can still be important for preventing depression as a whole.")],
  "Both are true, because they answer different questions. The 20 points say how much more often lonely people are depressed. For the inequality, it also matters who is lonely. If rich and poor people are lonely about equally often, loneliness raises depression everywhere by a similar amount and does not make it more unequal. It could also be rare. The table says that this product is small. For the number of depressed people in the country, loneliness may still matter a lot.",
  ["What would the contribution be if loneliness were equally frequent at all incomes?"],
  "Causes of cases and characteristics behind the inequality are two lists with a different order. A programme against loneliness could prevent much depression and leave the inequality as it is.",
  "explainer#idea", ["C3"])
p.choice("Q6", "core", "G2", "A table lists these contributions for marital status: divorced +9 per cent, widowed −7 per cent, single +1 per cent. Married people are left out. What should the text say?",
  [("Marital status as a whole goes along with about 3 per cent of the inequality.", True, "Yes. The rows are parts of one variable, so they are added up."),
   ("Divorce is the most important characteristic with 9 per cent.", False, "One row compares divorced with married people only. The other rows of the same variable work against it."),
   ("Marital status goes along with 10 per cent, because negative rows do not count.", False, "A negative row belongs to the sum like every other one. Leaving it out makes the variable look too important."),
   ("Nothing, because the rows have different signs.", False, "Different signs are normal. The sum has a meaning.")],
  ["What do the three rows have in common?"],
  "The three rows describe one variable, each in comparison with married people. Their sum is 9 − 7 + 1 = 3 per cent. In the study from northern Sweden, only the positive row of age was counted, and age looked important although its rows cancelled each other out.",
  "explainer#rows", ["C4"])
p.choice("Q7", "core", "G3", "Two studies decompose the same index with the same data. Study A leaves a rest of 45 per cent, study B of 3 per cent. The only difference: B has income among the characteristics. The people are ranked by income. Which study tells you more about the inequality?",
  [("Neither: in B, the rest only has the new name \"income\".", True, "Yes. Whatever goes along with income and was not measured now stands in this row."),
   ("Study B, because it leaves almost nothing open.", False, "The small rest follows from the method. Income ranks the people in the index."),
   ("Study A, because a large rest is more honest.", False, "A large rest is no quality of its own. Both studies measured the same things."),
   ("Study B, because income is the true cause.", False, "The calculation cannot show this. Income stands for everything that changes along the ranking.")],
  ["What does the concentration index measure, and which variable makes the ranking?"],
  "The index describes how health changes along the ranking by income. A regression with income can describe this change almost completely, so almost nothing is left. The team of B has not learned more about the reasons. It is best to report the result with and without income.",
  "explainer#rest", ["C6"])
p.text("Q8", "core", "G3", "A report on children's teeth says: \"Our model is excellent. It explains 96 per cent of the income-related inequality. Household income alone explains 58 per cent.\" Write a short comment for the authors. What is wrong, and what should they show?",
  [(2, "Explains that income makes the ranking of the index, so that a model with income leaves almost no rest whatever the reasons are."),
   (1, "Says that the 96 per cent are therefore no sign of a good model, and that 38 per cent go along with the other characteristics."),
   (2, "Suggests to show the decomposition without income (or both versions), and to avoid the word explain.")],
  "The 96 per cent do not show that the model is good. The index asks how tooth decay changes along the incomes, and income is one of your characteristics. Such a model leaves almost no rest, whatever stands behind the inequality. The informative part are the other characteristics with 38 per cent. Please show the decomposition without income as well, with its larger rest, and write \"goes along with\" in place of \"explains\". Then readers can see what you have found out and what is still open.",
  ["What would the rest be if income were the only characteristic?"],
  "With the rank as the only characteristic, the model would account for 100 per cent of the inequality, and everybody would see that nothing has been learned. With several characteristics, the same effect hides in the table.",
  "explainer#rest", ["C6"])
p.number("Q9", "core", "G3", "A concentration index is −0.25. Three characteristics contribute −0.10, −0.04 and +0.02. How many per cent of the index are the rest?", 52, 0.5, 0,
  [(48, "This is the part that goes along with the three characteristics."),
   (36, "You counted +0.02 as if it had a minus sign. It works against the others."),
   (13, "This is the rest in units of the index, 0.13. Divide it by 0.25."),
   (44, "You left out the positive contribution. All three belong to the sum.")],
  ["Add up the three contributions with their signs."],
  "The sum is −0.10 − 0.04 + 0.02 = −0.12. The rest is −0.25 + 0.12 = −0.13, and this is 52 per cent of −0.25.",
  "explainer#steps", ["C3"], unit="%")
p.choice("Q10", "core", "G4", "The index of asthma is −0.15. Damp housing contributes −0.05. What does this number say?",
  [("If damp housing were spread evenly over the incomes, with the same number of damp flats, the index would be −0.10 in this model.", True, "Yes. This is the thought experiment behind a contribution."),
   ("If all damp flats were repaired, the index would be −0.10.", False, "Then the mean of asthma would fall as well, and the index is measured in relation to it."),
   ("A third of all asthma is caused by damp housing.", False, "The number is a part of the inequality and not of the cases, and it shows no cause."),
   ("Damp housing is three times as unequal as asthma.", False, "The own index of damp housing does not follow from the contribution alone.")],
  ["What stays the same in the thought experiment, and what changes?"],
  "A contribution compares the real index with the one that would appear if the characteristic had no gradient and everything else stayed: its total, its link with asthma and the ranking. Repairs would change the total.",
  "explainer#meaning", ["C3"])
p.text("Q11", "core", "G4", "In a study, education contributes 28 per cent to the income-related inequality in health. A politician wants to lower the inequality by 28 per cent with more education for all. Give two reasons why the number does not promise this.",
  [(2, "Names one reason, for example that the coefficient is an association: people with more education also differ in childhood, health or family."),
   (2, "Names a second one, for example that education also changes incomes and so the ranking, which the method keeps fixed, or that the number describes an equal spread and not a rise for everybody."),
   (1, "Keeps the answer free of the claim that education has no effect.")],
  "First, the 28 per cent rest on a comparison of people with different education, and these people also differ in other ways, such as their childhood or their health at school. Part of the difference would stay with more education. Second, education changes who earns how much. The method treats the ranking by income as given and ignores that people would move in it. Besides, the number describes what would happen if education were spread evenly, and more education for all is something else. So education may well lower the inequality, but the study does not say by how much.",
  ["What else differs between people with more and with less education?", "What happens to the income ranking if education changes?"],
  "The researchers in Lund found 28 per cent with the usual method, and close to nothing with a method that also lets the ranking change. Within pairs of twins, who share their childhood, neither method found a contribution. This is one study, and it shows how much can depend on the assumptions.",
  "explainer#meaning", ["C7", "C8", "C9"])
p.choice("Q12", "core", "G1", "Which numbers do you need for the contribution of a characteristic, besides the mean of the outcome?",
  [("Its coefficient, its mean and its own concentration index", True, "Yes. The first two give the share of the outcome, the third one the spread."),
   ("Its coefficient and the concentration index of the outcome", False, "The index of the outcome is what you split. The spread of the characteristic itself is missing."),
   ("Its mean in the poorest and in the richest fifth", False, "This describes the spread roughly. The link with the outcome is missing."),
   ("Its p-value and its own concentration index", False, "A p-value says nothing about the size of the link.")],
  ["Think of the rectangle: what gives its width, and what its height?"],
  "Width: coefficient × mean ÷ mean of the outcome. Height: the concentration index of the characteristic, with the same ranking. A published table with these columns can be checked with a pocket calculator.",
  "explainer#steps", ["C3"])
p.number("Q13", "refresh", "G1", "Half of all headaches go along with stress at work. The own concentration index of stress at work is +0.06. How large is its contribution to the concentration index of headaches? Give two decimals.", 0.03, 0.002, 2,
  [(0.06, "This is the own index. Multiply it by the share of the headaches."),
   (0.12, "You divided. The contribution is a product."),
   (-0.03, "The own index is positive here: stress at work is more frequent among richer people.")],
  ["Share of the outcome times own index"],
  "0.50 × 0.06 = +0.03. Stress at work is somewhat more frequent among richer people, so this characteristic moves headaches towards them.",
  "explainer#steps", ["C3"])
p.choice("Q14", "refresh", "G2", "Two characteristics have the same contribution. One is rare and very unequal. What must the other one be, if it is only slightly unequal?",
  [("It goes along with a large share of the outcome.", True, "Yes. A flat rectangle needs a large width for the same area."),
   ("It is rare as well.", False, "Rare and only slightly unequal would give a much smaller contribution, unless its link with the outcome were enormous."),
   ("It has the opposite sign.", False, "Then the contributions would not be the same."),
   ("It has no link with the outcome.", False, "Then its contribution would be zero.")],
  ["Think of the two rectangles with the same area."],
  "Width times height is the same for both. If the height is small, the width has to be large: a characteristic that many people have, or one with a strong link with the outcome.",
  "explainer#idea", ["C3"])
p.choice("Q15", "refresh", "G3", "What does a large rest in a decomposition without income tell you?",
  [("Much of the inequality does not go along with the characteristics that were measured.", True, "Yes. It is an open question and no failure."),
   ("The calculation is wrong.", False, "The parts and the rest always add up to the index. A large rest is a result."),
   ("Income causes the rest.", False, "The rest goes along with income in some way, because this is what the index measures. The reasons are unknown."),
   ("The rest is caused by chance.", False, "Chance makes all numbers uncertain. A large rest usually stands for things that nobody measured.")],
  ["What is missing in the list of characteristics?"],
  "The rest is the inequality that remains among people who are alike in the measured characteristics. It can hold working conditions, housing, childhood and much else. A report should name it and give its size.",
  "explainer#rest", ["C3", "C6"])
p.choice("Q16", "refresh", "G4", "Which sentence may stand in a report on a decomposition?",
  [("In a model with education, age and illness, low education goes along with 39 per cent of the income-related inequality in inactivity.", True, "Yes. It names the model and claims no cause."),
   ("Low education causes 39 per cent of the inequality in inactivity.", False, "The coefficients are associations, so the parts are descriptions."),
   ("39 per cent of inactive people have low education.", False, "This would be a share of people. The number is a share of the inequality."),
   ("Better schools would lower the inequality by 39 per cent.", False, "This is a forecast. It needs an effect of schools and says nothing about how the ranking would change.")],
  ["Which sentence tells the reader what the number depends on?"],
  "A contribution belongs to a model and describes a pattern. The first sentence says both. The others turn a part of an index into a cause, a share of people or a promise.",
  "explainer#meaning", ["C7"])

c = p.check
p.task("whole-variable", "Education as a whole, and the rest", "G1",
  ["Which column of parts holds the per cent of the index? And what is left if you take all contributions off the index?",
   "Add up the column per_cent for the rows of education. For the rest, subtract the sum of the column contribution from the index, and divide by the index.",
   "sum(per_cent), and 100 * (index - parts[, sum(contribution)]) / index"],
  [c("Education, per cent of the index", "education_per_cent", "a number `education_per_cent`", 42.19661, 0.2, [(38.868, "This is the row of low education only. Add the one of medium education."), (-0.0757685, "This is the contribution in units of the index. Take the column per_cent."), (0.4219661, "This is a share. Give per cent.")]),
   c("Rest, per cent of the index", "rest_per_cent", "a number `rest_per_cent`", 47.89398, 0.2, [(52.106, "This is the part that goes along with the characteristics."), (-0.0859988, "This is the rest in units of the index. Divide it by the index, and multiply by 100."), (57.80339, "This leaves out only education. Take all characteristics off.")])],
  "Education goes along with 42 per cent of the inequality in inactivity, most of it with low education. 48 per cent belong to none of the characteristics. A report should give both numbers. The rest can hold long working hours, the price and the distance of sports facilities, health in earlier years and much else that the survey did not ask.",
  ["C3"])
p.task("even-spread", "Education spread evenly", "G4",
  ["The variable even has the same mean as inactive. How did you calculate the concentration index of inactive?",
   "Use the function absolute_index() with the new column, and divide by the weighted mean of the new column.",
   "absolute_index(people[, even]) / people[, weighted.mean(even, weight)]"],
  [c("Index with education spread evenly", "even_index", "a number `even_index`", -0.1037947, 0.0005, [(-0.0293, "The division by the mean is missing."), (-0.1795626, "This is the index of inactivity itself. Use the column even."), (-0.0757679, "This is the difference, the contribution of education. The question asks for the new index.")])],
  "With education spread evenly, the index would be −0.104 in place of −0.180. The difference, −0.076, is exactly the contribution of education. This is what the number says, and nothing more: the total stays, the ranking stays, and all other characteristics stay. In reality, people with more education would also earn more and move in the line.",
  ["C3", "C8"])
p.task("smoking", "The same for smoking", "G2",
  ["What changes in the steps above if the outcome is smokes?",
   "Calculate the mean and the index of smokes. Fit the same model with smokes as the outcome. Each contribution is coefficient times absolute index of the column, divided by the mean of smokes.",
   "coef(lm(smokes ~ education + abroad + ill + alone + sex + age, people, weights = weight))[-1] * apply(columns, 2, absolute_index) / people[, weighted.mean(smokes, weight)]"],
  [c("Concentration index of smoking", "smoking_index", "a number `smoking_index`", -0.08460, 0.0005, [(-0.0179, "The division by the mean of smoking is missing."), (-0.17956, "This is the index of inactivity.")]),
   c("Contribution of education to smoking", "smoking_education", "a number `smoking_education` in units of the index", -0.06350, 0.0005, [(-0.05715, "This is low education only. Add the row of medium education."), (75.049, "This is per cent of the index. Give units of the index.")]),
   c("Contribution of being born abroad to smoking", "smoking_abroad", "a number `smoking_abroad` in units of the index", 0.02874, 0.0005, [(-0.02874, "Mind the sign: a negative coefficient times a negative index."), (-33.944, "This is per cent of the index. Give units of the index.")])],
  "Daily smoking is concentrated among poorer people as well, with an index of −0.085. Education goes along with 75 per cent of it. Being born abroad contributes +0.029, or −34 per cent: people born abroad smoke less at the same education and have lower incomes. Without them, smoking would be more concentrated among poorer people. The same characteristic adds to the inequality in inactivity and works against the one in smoking.",
  ["C3"])
p.write(["data.table"])
def save(n, d): open(D + "/" + n, "w").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
save("practice/data.json", {"files": [{"file": "data/inactivity.csv", "title": "Health survey of Spain 2023 (ESdE), people aged 25 to 64", "source": "S9", "licence": "Reuse allowed with the source: Ministerio de Sanidad and Instituto Nacional de Estadística, Encuesta de Salud de España 2023. Public file as in the R package enseResp, copied on 29 December 2026. A selection of rows and columns. The ministry takes no part in this use and does not support it.", "retrieved": "2026-12-29", "rows": 11301, "preparation": "Taken from the public files for adults and households (R package enseResp). Rows: people aged 25 to 64 who answered for themselves and gave valid answers on income, education, exercise, long-term illness and smoking (11,301 of 12,444). Income: the middle of the bracket in the public file (800, 1,375, 1,975, 3,050 and 5,000 euros a month for the household), divided by the square root of the household's size. Weights were rounded to whole numbers.", "variables": [{"name": "income", "description": "Monthly net income in euros, middle of the bracket, adjusted for the size of the household"}, {"name": "education", "description": "low (up to lower secondary), medium (upper secondary, intermediate vocational), high (higher vocational, university)"}, {"name": "abroad", "description": "1 = born outside Spain, 0 = born in Spain"}, {"name": "ill", "description": "1 = has a long-term illness or health problem, 0 = has none"}, {"name": "alone", "description": "1 = lives alone, 0 = does not"}, {"name": "sex", "description": "female or male"}, {"name": "age", "description": "Age in years, 25 to 64"}, {"name": "inactive", "description": "1 = no exercise in the free time, which is spent almost completely sitting, 0 = some exercise"}, {"name": "smokes", "description": "1 = smokes daily, 0 = does not"}, {"name": "weight", "description": "Weight of the person, sums to the population"}]}]})
save("package.json", {"format": "primer-package", "format_version": 5, "id": "decomposing-the-concentration-index", "version": "1.0.0", "title": "Decomposing the concentration index", "subtitle": "How much of an income-related inequality goes along with each characteristic, and why this is no share of a cause", "field": "Social epidemiology", "language": "en-GB", "created": "2026-12-29",
"learner": {"note": "Can calculate and read a concentration index and knows linear regression. Wants to understand published decompositions and to make one."},
"minutes": {"explainer": 20, "toy": 18, "case": 12, "quiz": 24, "practice": 35},
"goals": [{"id": "G1", "text": "Calculate the contribution of a characteristic from its coefficient, its mean and its own index, by hand and in R."}, {"id": "G2", "text": "Explain why a characteristic contributes much, nothing, or against the inequality."}, {"id": "G3", "text": "Judge the rest of a decomposition, also if income is one of the characteristics."}, {"id": "G4", "text": "Say which question a contribution answers, and argue why it is no share of a cause."}],
"prerequisites": [{"term": "Concentration index", "explanation": "One number for how unequally an outcome is spread over the ranking from poor to rich. Below zero, it is concentrated among poorer people."}, {"term": "Rank by income", "explanation": "The place of a person in the line from the poorest (0) to the richest (1)."}, {"term": "Linear regression with several variables", "explanation": "Describes the average of an outcome as a level plus a coefficient for each characteristic. For an outcome of yes or no, a coefficient of 0.10 means 10 percentage points."}, {"term": "Mean of a characteristic with yes and no", "explanation": "Yes counts as 1 and no as 0. The mean is then the share of people with a yes."}, {"term": "R with data.table (for the practice)", "explanation": "You can run a script and read table[rows, columns, by]. The practice explains the other functions in short."}],
"scope": {"includes": ["Two ingredients of a contribution", "The calculation by hand", "Contributions against the inequality", "Rows of one variable", "The rest, and income as a characteristic", "The thought experiment behind a contribution", "Associations, and the fixed ranking"], "excludes": [{"topic": "Decomposing a change over time", "reason": "It joins this method with the Oaxaca-Blinder decomposition and needs more steps."}, {"topic": "Regression with the recentred influence function", "reason": "The primer explains why it exists. Its derivation would need a primer of its own."}, {"topic": "Versions of the index for yes/no outcomes", "reason": "The primer on the concentration index covers them. Contributions in per cent are the same for most versions."}]},
"follow_ups": [{"title": "Oaxaca-Blinder decomposition", "why": "Does the same for a gap between two groups and shows more about the choice of the coefficients.", "relation": "alternative"}, {"title": "Inequality aversion and the extended concentration index", "why": "Asks how much weight the poorest people should get in the index itself.", "relation": "next_step"}, {"title": "Causal questions in social epidemiology", "why": "Shows what is needed before a contribution may be called an effect.", "relation": "background"}],
"open_points": ["Chapter 13 of the handbook of the World Bank and the working paper from Lund were read in excerpts. The original article of 2003 by Wagstaff, van Doorslaer and Watanabe was not read.", "The article of Heckley, Gerdtham and Kjellsson in the Journal of Health Economics (2016) is not freely available. The numbers on the Swedish twins come from their working paper, revised in April 2015, and can differ slightly from the article.", "The rows of the real-world example were added up from the published table, so rounding can move them by a tenth of a per cent.", "Income in the practice rests on five brackets. The rank within a bracket only differs by the size of the household.", "The intervals of the practice treat people as drawn one by one. The Spanish survey drew areas and households first, so the true intervals are somewhat wider.", "The minutes are estimated from the length of the texts and the number of questions and steps. Nobody has measured them."]})
save("verification.json", {"completed": "2026-12-29", "steps": [{"id": i, "result": "passed", "details": "Still open."} for i in ("identity", "support", "numbers", "quiz", "structure")]})
