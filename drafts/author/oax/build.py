import sys, json
sys.path.insert(0, "/home/claude/work")
import pack
pack.DAY = "2026-12-29"
D = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/work/v16/draft/oaxaca-blinder-decomposition"
p = pack.Pack(D); X = "Crossref"
p.source("S1", "methods", True, ["Jann B"], 2008, "The Blinder–Oaxaca Decomposition for Linear Regression Models", "The Stata Journal", 8, 4, "453-479", "10.1177/1536867X0800800401", "https://ageconsearch.umn.edu/record/122615/files/sjart_st0151.pdf", read="part", used_for="The main reference: both parts, the choice of the coefficients, contributions of single variables, zero points, categories and pooled regressions.", registry=X)
p.source("S2", "handbook", True, ["O'Donnell O", "van Doorslaer E", "Wagstaff A", "Lindelow M"], 2008, "Analyzing Health Equity Using Household Survey Data: A Guide to Techniques and Their Implementation", "World Bank", doi="10.1596/978-0-8213-6933-3", url="https://documents1.worldbank.org/curated/en/633931468139502235/pdf/424800ISBN978011OFFICIAL0USE0ONLY10.pdf", read="part", used_for="Chapter 12 on the decomposition for health, with the example of children in Vietnam.", registry=X)
p.source("S3", "teaching", False, ["Rahimi E", "Hashemi Nazari SS"], 2021, "A detailed explanation and graphical representation of the Blinder-Oaxaca decomposition method with its application in health inequalities", "Emerging Themes in Epidemiology", 18, 1, "12", "10.1186/s12982-021-00100-9", "https://doi.org/10.1186/s12982-021-00100-9", used_for="An introduction for epidemiology, with commands for several programs.", registry=X)
p.source("S4", "methods", True, ["Oaxaca RL", "Sierminska E"], 2025, "Oaxaca-Blinder meets Kitagawa: What is the link?", "PLOS ONE", 20, 5, "e0321874", "10.1371/journal.pone.0321874", "https://doi.org/10.1371/journal.pone.0321874", used_for="The relation to the Kitagawa decomposition.", registry=X)
p.source("S5", "application", True, ["Chyderiotis S", "Benmarhnia T", "Spilka S", "Beck F", "Andler R", "Legleye S", "Menvielle G"], 2020, "Why do apprentices smoke much more than high school students? Understanding educational disparities in smoking with a Oaxaca-blinder decomposition analysis", "BMC Public Health", 20, 1, "924", "10.1186/s12889-020-09050-4", "https://doi.org/10.1186/s12889-020-09050-4", used_for="The opening: smoking of apprentices and pupils in France.", registry=X)
p.source("S6", "methods", True, ["Jackson JW", "VanderWeele TJ"], 2018, "Decomposition Analysis to Identify Intervention Targets for Reducing Disparities", "Epidemiology", 29, 6, "825-835", "10.1097/EDE.0000000000000901", "https://doi.org/10.1097/EDE.0000000000000901", used_for="When a decomposition can be read as an effect, and when not.", registry=X)
p.source("S7", "application", True, ["Brydsten A", "Hammarström A", "San Sebastian M"], 2018, "Health inequalities between employed and unemployed in northern Sweden: a decomposition analysis of social determinants for mental health", "International Journal for Equity in Health", 17, 1, "59", "10.1186/s12939-018-0773-5", "https://doi.org/10.1186/s12939-018-0773-5", used_for="The real-world example with all numbers.", registry=X)
p.source("S8", "data", True, ["Instituto Nacional de Estadística", "Ministerio de Sanidad"], 2013, "Encuesta Nacional de Salud 2011-2012: Metodología", "Instituto Nacional de Estadística", url="https://ine.es/metodologia/t15/t153041912.pdf", read="part", used_for="Data of the practice: sample, fieldwork, interviews and weights.", registry="Publisher page")
p.source("S9", "software", True, ["Gonzalo Almorox E"], 2026, "enseResp: Information on the Spanish Health Survey", "GitHub", url="https://github.com/ropenspain/enseresp", read="part", used_for="R package with the public files of the survey and their code lists, from which the data file was made.", registry="Publisher page")
p.source("S10", "software", False, ["Hlavac M"], 2014, "oaxaca: Blinder-Oaxaca Decomposition", "CRAN", None, None, None, "10.32614/CRAN.package.oaxaca", "https://cran.r-project.org/package=oaxaca", read="not_read", used_for="A finished R package for the method, for readers who want one.", registry=X)

p.claim("C1", "number", "In 2017, 44.8 and 46.8 per cent of the French apprentices aged 17 smoked daily in two parts of the survey, against 22.1 and 21.9 per cent of the pupils at high schools. Apprentices received more money, more often had parents who smoke, and were more often boys.", [("S5", "Results, Descriptive statistics, and Table 1")])
p.claim("C2", "number", "Differences in the measured characteristics made up 28.6 to 51.2 per cent of the gap in daily smoking between apprentices and pupils in 2008 and 2017, depending on the sample and the model. The largest contributions were cannabis use in the past month (12.9 to 16.9 per cent), money received (8.7 to 12.8), alcohol use (4.3 to 8.0), and smoking of the mother (4.4 to 5.2) and the father (3.4 to 4.9). Without cannabis and alcohol, the characteristics made up 17.9 to 34.8 per cent.", [("S5", "Results, Oaxaca blinder decomposition analyses, and Tables 3 and 4")])
p.claim("C24", "number", "The contribution of the money received has wide intervals that contain 0: 8.7 per cent of the gap in 2008 (-1.1 to 14.8) and 12.8 per cent in 2017 (-7.7 to 20.0).", [("S5", "Table 3")])
p.claim("C3", "fact", "Alan Blinder and Ronald Oaxaca popularised the decomposition in 1973 in two separate articles. It is often used to study differences in wages between groups, by sex or race.", [("S1", "Abstract and Introduction, p. 453")])
p.claim("C4", "fact", "If the outcome is yes or no, all characteristics are groups, the regressions are linear and the averages of both groups are the weights, the Oaxaca-Blinder decomposition and the Kitagawa decomposition give the same result.", [("S4", "section Kitagawa vs OB: A comparison of the two methods")])
p.claim("C5", "definition", "The Oaxaca-Blinder decomposition splits a gap between two means into a part from different means of the characteristics, weighted with reference coefficients, and a part that remains. The coefficients can come from one of the groups, from their average or from a pooled regression.", [("S1", "section 2.1, p. 454-457"), ("S2", "chapter 12, p. 147-151")])
p.claim("C6", "fact", "The composition part is a sum over the variables, so the contribution of each variable to it is easy to identify.", [("S1", "section 2.4, p. 460")])
p.claim("C7", "fact", "In the remaining part, the rows of single variables depend on the zero point of each variable. Moving it shifts a piece of the gap between the row of the variable and the difference of the intercepts. According to Jann, these rows can only be interpreted for variables with a natural zero. The composition part does not change.", [("S1", "section 2.4, p. 461-462")])
p.claim("C8", "fact", "For a variable with categories, the choice of the omitted category changes the rows of single categories. Its contribution as a whole stays the same in the composition part and changes in the remaining part.", [("S1", "section 2.4, p. 461-462")])
p.claim("C9", "fact", "A pooled regression without a variable for the group can transfer some of the remaining part into the coefficients and so overstate the composition part. The author recommends always including the group.", [("S1", "section 2.1, p. 457-458")])
p.claim("C10", "number", "For the gap in height for age between poor and other children in Vietnam in 1998, the composition part made up 96.8 to 119.5 per cent of the gap, depending on the reference coefficients.", [("S2", "chapter 12, Table 12.2, p. 153")])
p.claim("C11", "interpretation", "The Oaxaca-Blinder decomposition does not deal with confounding by itself. Reading the composition part as the reduction of a gap after an intervention needs all confounders of the target variables. Without causal effects, the result is a statistical description.", [("S6", "Abstract and Discussion"), ("S2", "chapter 12, p. 147")])
p.claim("C12", "interpretation", "The remaining part is often used as a measure of discrimination. It also contains the effects of all differences in characteristics that were not observed.", [("S1", "section 2.1, p. 455"), ("S5", "Strength and limitations")])
p.claim("C13", "fact", "There are extensions of the decomposition for outcomes of yes or no that use logistic regression. The studies from France and Sweden used such a version.", [("S5", "Methods, Statistical analyses"), ("S7", "Methods, Analysis")])
p.claim("C14", "fact", "The national health survey of Spain 2011/12 has 21,007 interviews with adults, one in each household, from July 2011 to June 2012.", [("S8", "pp. 3 and 5"), ("S9", "data adults_12")])
p.claim("C15", "definition", "The GHQ-12 asks about twelve signs of mental distress during the last weeks. Counted as present or absent, they give an index from 0 to 12. Three or more are commonly used as a sign of distress.", [("S7", "Methods, Measurements")])
p.claim("C16", "definition", "In the survey of 2011/12, perceived social support is a score from 11 to 55 points, and a higher score means more support.", [("S9", "code list, variable APSOCIAL")])
p.claim("C17", "fact", "The Swedish study used the survey Health on Equal Terms from the four northern counties in 2014. Of 25,667 participants, 10,407 aged 16 to 65 who were employed or unemployed entered the analysis, 7.7 per cent of them unemployed.", [("S7", "Methods, Sample and procedure")])
p.claim("C18", "number", "Among women aged 40 to 65, 28.6 per cent of the unemployed and 14.2 per cent of the employed were in distress, a gap of 14.4 points.", [("S7", "Table 4, columns for women")])
p.claim("C19", "number", "Of the 14.4 points, 9.3 (65 per cent) were the composition part and 5.1 the remaining part. Education contributed -1.8, partner -0.7, occupational class -0.8, income 0.3, savings 1.5, financial strain 3.6, practical support 0.9, trust in others 2.8, social support 0.6, social activity 0.3, sports events 0.9 and trust in health care 1.7 points. At the 5 per cent level, the article marks education, financial strain, trust in others, sports events and trust in health care.", [("S7", "Table 4, columns for women")], "computed", "The sums of the four groups of characteristics were calculated from the rows of the table: -3.3, 5.4, 5.5 and 1.7.")
p.claim("C20", "number", "At the age of 26 to 39, the characteristics made up 92 per cent of the gap among men and 42 per cent among women.", [("S7", "Results, Decomposing the health gap, and Table 3")])
p.claim("C21", "fact", "About 50 per cent of the invited people answered. People with missing values were left out. The authors name the two possible directions between unemployment and health as a limitation of data from one point in time.", [("S7", "Methods, Sample and procedure, and Methodological considerations")])

p.claim("C22", "fact", "The authors calculated the decomposition with the logit and the pooled option of a program for Stata. They describe the pooled option as a pooled model \"as an additional variable\", whose coefficients serve as the reference.", [("S7", "Methods, Analysis, last paragraph")])
p.claim("C23", "number", "At the age of 40 to 65, the study contained 234 unemployed men, 57.6 per cent of the unemployed. So 172 were women. The table counts people before those with missing answers were left out of the decomposition.", [("S7", "Table 1")], "computed", "234 / 0.576 = 406 unemployed people, and 406 - 234 = 172.")

p.number("Q1", "core", "G1", "Shift workers have a systolic blood pressure of 134 mmHg on average, office workers of 126. Their mean BMI is 28 and 25. With one BMI point more, blood pressure is 1.2 mmHg higher among shift workers and 0.8 mmHg higher among office workers. How large is the composition part, shift minus office workers, with the average coefficient? Give mmHg.", 3, 0.05, 1,
  [(3.6, "This uses the coefficient of the shift workers. Take the average of both."),
   (2.4, "This uses the coefficient of the office workers. Take the average of both."),
   (8, "This is the whole gap."),
   (5, "This is the remaining part, 8 − 3.")],
  ["By how much do the means of the BMI differ?", "The average coefficient is (1.2 + 0.8) ÷ 2."],
  "The means differ by 3 BMI points, and the average coefficient is 1.0. So 3 × 1.0 = 3.0 mmHg go along with the higher BMI of the shift workers. The other 5.0 mmHg remain at the same BMI.",
  "explainer#steps", ["C5"], unit="mmHg")
p.number("Q2", "core", "G1", "In group A, the regression is y = 20 + 3x, and the mean of x is 5. In group B, it is y = 14 + 4x, and the mean of x is 3. How large is the remaining part of the gap A minus B, with the average coefficient?", 2, 0.05, 1,
  [(9, "This is the whole gap, 35 − 26. The composition part has to be taken off."),
   (7, "This is the composition part: 2 × 3.5. The remaining part is the rest of the gap."),
   (6, "This is the difference of the levels at x = 0. The slopes differ as well, so the lines have another distance at the average of x."),
   (3, "This uses the coefficient of A. Take the average of both."),
   (1, "This uses the coefficient of B. Take the average of both.")],
  ["Each regression passes through the means. What are the means of y?", "The gap is 35 − 26 = 9. Which part goes along with x?"],
  "The means of y are 20 + 3 × 5 = 35 and 14 + 4 × 3 = 26, so the gap is 9. Composition: (5 − 3) × 3.5 = 7. Remaining: 2. You can check it at the average of x, 4: the lines stand at 32 and 30.",
  "explainer#steps", ["C5"])
p.choice("Q3", "core", "G1", "Why is it possible to split a gap between two means with two regression lines?",
  [("Because each line runs through the means of its group", True, "Yes. So the gap is the distance between two points on the two lines, and there is a way from one to the other."),
   ("Because all people lie on the line of their group", False, "People scatter around the line. Only the point of the means is certain to lie on it."),
   ("Because both groups have the same slope", False, "The slopes can differ. Then the choice of the coefficients matters."),
   ("Because the outcome is normally distributed in both groups", False, "The split is arithmetic with means. It needs no normal distribution.")],
  ["Which point of the data does a regression line always contain?"],
  "A regression with an intercept passes through the point of both means. The two averages are therefore values of the two lines, and the gap can be written as a way along the lines and a step between them.",
  "explainer#idea", ["C5"])
p.choice("Q4", "core", "G2", "People in region A have a lung volume that is 200 ml smaller than in region B. A table lists the contributions to the composition part, A minus B: smoking −150, body height +60, age −40. What does the row of body height say?",
  [("With equal height, the gap would be about 60 ml larger.", True, "Yes. A contribution against the gap hides a piece of it."),
   ("People in A are smaller, which makes up 60 ml of the gap.", False, "Smaller people have smaller lungs, so this contribution would have a minus sign, like the gap."),
   ("Body height is unimportant, because its sign is wrong.", False, "A sign against the gap is no error. The characteristic works in the other direction."),
   ("Height makes up 30 per cent of the gap.", False, "The row points in the other direction, so it is no share of the gap.")],
  ["The gap is negative. In which direction does a positive row move A?"],
  "Taller people have larger lungs. If A has taller people, this alone would make its lungs larger. The gap of −200 ml exists in spite of it. With the same height in both regions, A would be about 260 ml behind.",
  "explainer#several", ["C6"])
p.text("Q5", "core", "G2", "Two colleagues analyse the same gap in sleep between parents and people without children, with the same data and the same variables. In the remaining part, the row of age is −12 minutes in one table and +25 minutes in the other. One of them counts age from 0, the other from 40. Who is right, and what should the report say?",
  [(2, "Says that both calculated correctly: the row of a single variable in the remaining part depends on the point from which the variable is counted."),
   (1, "Says where the difference goes: the row of the level (intercept) changes by the same amount in the other direction, so the total stays."),
   (2, "Advises to report the remaining part as a whole, and contributions of single variables only for the composition part.")],
  "Both are right, and neither row should be in the report. In the remaining part, the row of age is the difference of the slopes times the average age, and this average depends on where age begins. The row of the level takes up the difference, so the remaining part as a whole is the same in both tables. The report should give this total. Contributions of single variables belong to the composition part, where they do not depend on the zero.",
  ["What happens to the average age if you count from 40?", "Compare the sum of the column in both tables."],
  "This is a well-known trap, because software prints the rows without a warning. An interpretation such as \"age helps parents to sleep\" would depend on a choice that has nothing to do with the people.",
  "explainer#rows", ["C7"])
p.choice("Q6", "core", "G2", "With income as the only characteristic, 5 of 9 points go along with income. With income and education together, the contributions are 3 and 3 points. What is the best explanation?",
  [("In the first model, income also stood for some of the education.", True, "Yes. Both go along with each other. The contribution belongs to the model, and it changes when a related variable joins."),
   ("The first model was calculated wrongly, because the contribution of income must not change.", False, "Both can be correct. A coefficient in a regression always depends on the other variables."),
   ("Education lowers the income in this study.", False, "The numbers say that both go along with each other, and nothing about a direction."),
   ("The gap has become smaller, so all contributions are smaller.", False, "The gap is still 9 points. The composition part has grown from 5 to 6.")],
  ["What happens to the coefficient of income if the regression also contains education?"],
  "In a regression, the coefficient of income compares people with the same values of all other variables. Without education, it also carries differences in education. Therefore, a sentence on a contribution should name the other variables of the model.",
  "explainer#several", ["C6"])
p.choice("Q7", "core", "G3", "Tenants have worse health than owners. How much better would the health of the tenants be in the model, if they had the incomes of the owners and income went along with their health as it does now? Which coefficients do you need?",
  [("Those of the tenants", True, "Yes. The tenants move along their own line."),
   ("Those of the owners", False, "With them, you describe how much the owners would lose with the incomes of the tenants."),
   ("The average of both", False, "The average treats both groups alike. This question has a direction."),
   ("Those of a pooled regression without a variable for the group", False, "Without the group, the coefficient of income takes over a piece of the gap.")],
  ["Whose line stays, and who moves on it?"],
  "The question keeps the line of the tenants and changes their incomes. So the difference of the incomes is multiplied by the coefficient of the tenants. The answer is still a calculation in the model, and no promise that higher incomes would have this effect.",
  "explainer#coefficients", ["C5"])
p.number("Q8", "core", "G3", "Women report pain of 4.0 points on average, men of 3.0. Women sleep 6.5 hours, men 7.0. With one hour more sleep, pain is 0.8 points lower among women and 0.4 points lower among men. Which average pain would women have with the sleep of the men and their own coefficient?", 3.6, 0.04, 1,
  [(3.8, "This uses the coefficient of the men."),
   (4.4, "Mind the direction: more sleep goes along with less pain."),
   (3.7, "This uses the average coefficient. The question asks for their own one."),
   (3.2, "Women would sleep half an hour more, not a whole hour.")],
  ["How much more would the women sleep?", "4.0 minus a half hour times 0.8"],
  "Women would sleep 0.5 hours more. With their own coefficient, this is worth 0.5 × 0.8 = 0.4 points less pain, so 4.0 − 0.4 = 3.6. With this choice, the composition part is 0.4 and the remaining part 0.6 of the gap of 1.0 points.",
  "explainer#coefficients", ["C5"], unit="points")
p.text("Q9", "core", "G3", "A newspaper writes: \"Income explains 80 per cent of the health gap between the two districts.\" In the article, the authors used the coefficients of the district with the steeper line for income. With the other district, the share would be 35 per cent, with the average 58 per cent. The article mentions this only in an appendix. What do you write to the newspaper?",
  [(2, "Explains that the share depends on the coefficients, and that 35, 58 and 80 per cent are all results of the same data."),
   (1, "Says that the choice should follow from the question and be fixed before the results, or that a range should be given."),
   (2, "Corrects \"explains\": the part goes along with income, and the analysis shows no cause.")],
  "The 80 per cent depend on a choice. The authors asked what would change if the people of one district had the incomes of the other, and they took the line of the district in which health differs most by income. Seen from the other district, the share is 35 per cent, and with the average of both 58. A fair text would give this range, or say which question the 80 per cent answer. The word \"explains\" is also too strong. The share goes along with the different incomes, and other things that differ with income can stand behind it.",
  ["What would the headline be with the coefficients of the other district?", "Which word in the sentence claims too much?"],
  "The highest number makes the best headline. Therefore it matters whether a choice was made before or after the results were known. If the versions differ this much, the income gap has a different meaning in the two districts, and this is a finding of its own.",
  "explainer#coefficients", ["C5", "C10"])
p.text("Q10", "core", "G4", "In a company, women report back pain 8 points more often than men. A decomposition gives a composition part of 6 points that go along with the kind of job. The board concludes: \"If women had the jobs of the men, their back pain would fall by 6 points.\" Which assumptions does this sentence need? Name two, and suggest a better sentence.",
  [(2, "Names one assumption of a causal reading, for example that nothing else that differs between the jobs or the people in them (such as age, training, working hours) stands behind the difference."),
   (2, "Names a second one. Examples: back pain does not itself decide who has which job. Women in the new jobs would have the same pain as the women who do them today."),
   (1, "Words the result as a description, such as \"6 of the 8 points go along with the different jobs\".")],
  "The sentence is a forecast. It assumes that the job itself makes the difference, and that nothing else, such as age, training or working hours, stands behind it. It also assumes that pain has not decided who does which job: people with a bad back may have moved to certain jobs. And women who changed would have to fare like the women who already do these jobs. A better sentence is: \"6 of the 8 points go along with the different jobs of women and men. Whether other jobs would lower the pain is open.\"",
  ["Could people with back pain have changed their job because of it?", "What else differs between people in different jobs?"],
  "The method multiplies differences of means by coefficients. If the coefficients are no effects, the result is none either. The assumptions are the same as in every observational study, and the decomposition does not remove them.",
  "explainer#meaning", ["C11"])
p.choice("Q11", "core", "G4", "In a study, women earn 20 per cent less than men. After education, age and profession, 9 of these 20 points remain. Which statement do the numbers support?",
  [("Women and men who are alike in the three characteristics still differ.", True, "Yes. Discrimination and all characteristics that were not measured can stand in this part."),
   ("Discrimination of women makes up 9 of the 20 points.", False, "Other characteristics, such as working hours or years in the firm, can stand in this part."),
   ("The other 11 points are fair, because education, age and profession explain them.", False, "Unequal access to professions would stand in the composition part."),
   ("The model is wrong, because it should explain everything.", False, "A remaining part is normal. No model contains all characteristics.")],
  ["What else could differ between people with the same education, age and profession?"],
  "The remaining part is a rest. A longer list of characteristics changes it, in either direction. And the composition part can hide unfair ways to a profession. So neither part is a measure of fairness.",
  "explainer#meaning", ["C12"])
p.choice("Q12", "core", "G4", "A team wants to decompose the gap in depression between people with and without work. Which variable makes the composition part hardest to interpret?",
  [("Age", False, "Depression does not change anybody's age. The variable comes before the outcome."),
   ("Sex", False, "It comes before the outcome as well."),
   ("Visits to a psychiatrist", True, "Yes. The visits are a consequence of the depression, so they \"explain\" it without telling anything about work."),
   ("Country of birth of the mother", False, "It is settled long before the outcome.")],
  ["Which of the variables could be a result of the depression itself?"],
  "People with depression see a psychiatrist more often, whatever their work. If the variable is in the model, it takes over a large piece of the gap, and the composition part looks impressive. A characteristic belongs in the model only if it can come before the outcome.",
  "explainer#meaning", ["C11"])
p.number("Q13", "refresh", "G1", "In group A, 80 per cent of the people have a partner, in group B 50 per cent. Having a partner goes along with 10 points more well-being in A and 6 points more in B. How large is the contribution of this characteristic to the gap A minus B, with the average coefficient?", 2.4, 0.04, 1,
  [(3, "This uses the coefficient of A."),
   (1.8, "This uses the coefficient of B."),
   (240, "The shares count as 0.80 and 0.50, not as 80 and 50."),
   (8, "This is the average coefficient. Multiply it by the difference of the shares.")],
  ["A characteristic with yes and no has a mean between 0 and 1."],
  "0.80 − 0.50 = 0.30, and the average coefficient is 8. The contribution is 0.30 × 8 = 2.4 points.",
  "explainer#several", ["C5"], unit="points")
p.choice("Q14", "refresh", "G2", "Software prints four numbers for a decomposition. Which one can be read without knowing how the variables were coded?",
  [("The contribution of income to the composition part", True, "Yes. It stays the same wherever the counting of income begins."),
   ("The row of income in the remaining part", False, "It depends on the point from which income is counted."),
   ("The row of the intercept in the remaining part", False, "It is the distance of the lines at the point zero, wherever this lies."),
   ("The row of the category \"divorced\" in the composition part", False, "It depends on the category that was left out. The sum over all categories does not.")],
  ["Which number is a difference of means times a coefficient, for one variable without categories?"],
  "A difference of means does not change if all values are shifted, and neither does a slope. So their product stays. All other rows contain a level, or a comparison with a category that somebody has chosen.",
  "explainer#rows", ["C7", "C8"])
p.choice("Q15", "refresh", "G3", "Why does a pooled regression for the reference coefficients need a variable for the group?",
  [("Without it, the composition part comes out too large.", True, "Yes. The other coefficients take over a piece of the gap. A characteristic that is frequent in one group then also stands for the group itself."),
   ("Without it, the regression cannot be calculated.", False, "It can be calculated, and this makes the mistake easy to overlook."),
   ("With it, the remaining part of the gap becomes zero.", False, "The variable takes up the difference between the groups, so that the other coefficients do not have to."),
   ("Without it, the smaller group does not count in the regression.", False, "People of both groups count in the regression, with or without the variable.")],
  ["What happens to a coefficient if an important variable is missing that goes along with it?"],
  "If the groups differ in the outcome for reasons that are not in the model, and also in a characteristic, the characteristic stands in for the group. Its coefficient becomes too large in size. With the group in the regression, this does not happen.",
  "explainer#coefficients", ["C9"])
p.text("Q16", "refresh", "G4", "An article ends: \"70 per cent of the gap between migrants and other people remained unexplained. We conclude that migrants are treated worse in hospitals.\" The model contained age, sex and education. What is wrong with the conclusion?",
  [(2, "Says that the remaining part contains everything outside age, sex and education, and names an example (such as income, work, language, insurance, time since migration)."),
   (2, "Says that treatment in hospitals was not measured, so the study cannot show it, though it remains possible.")],
  "The 70 per cent are what remains at the same age, sex and education. Income, work, housing, language or insurance were not in the model, and all of them can stand in this part. Treatment in hospitals may be one of them, but the study has not measured it. The authors can say that most of the gap remains among people of the same age, sex and education, and that further data are needed.",
  ["Which characteristics are missing in the model?"],
  "A rest has no name. Each missing variable is a possible reason, and a conclusion on one of them needs data on it. A longer list of characteristics would also have changed the 70 per cent.",
  "explainer#meaning", ["C12"])

c = p.check
p.task("category", "Another category is left out", "G2",
  ["Which category stands first in levels, and which column holds the contributions?",
   "The first level is left out: high, then medium and low. Both sums use the column of the composition part.",
   "Write the three names in quotation marks, beginning with high. The two sums differ only in the table they come from."],
  [c("Education, low left out", "education_before", "a number `education_before` in points of the score", 0.03419377, 0.0005, [(-0.1995, "This is the sum of the remaining part. Take the column composition."), (0.00379, "This is one row only. Add both rows of education.")]),
   c("Education, high left out", "education_after", "a number `education_after` in points of the score", 0.03419377, 0.0005, [(0.2036, "This is the sum of the remaining part. Take the column composition.")])],
  "Both versions give 0.034 points for education in the composition part. The single rows differ, because each one is a comparison with the category that was left out. In the remaining part, even the sum of the rows changes: from −0.20 to +0.20, and the row of the level takes up the difference. So give the contribution of education as one number, and leave the rows of the remaining part alone.",
  ["C8"])
p.task("borrowed-means", "The means of the other group", "G3",
  ["Whose means do you need, and whose coefficients?",
   "The means of the employed stand in mean_2, the coefficients of the unemployed in coefficient_1. Multiply them row by row, and add up.",
   "The blank is a sum() over a product of two columns."],
  [c("Mean with borrowed means", "borrowed", "a number `borrowed`, the average score", 1.8233482, 0.005, [(1.320208, "These are the means of the unemployed with the coefficients of the employed."), (2.331893, "This is the real mean of the unemployed. Use the means of the employed."), (1.102494, "This is the real mean of the employed. Use the coefficients of the unemployed.")])],
  "With the characteristics of the employed and their own coefficients, the model gives the unemployed an average of 1.82 signs of distress in place of 2.33. The difference of 0.51 points is the composition part with the coefficients of the unemployed. The step from 1.82 to 1.10 is the remaining part of this version. One extra mean is all that the method needs.",
  ["C5"])
p.task("women", "Women and men", "G1",
  ["What changes compared with the guided part: the formula, the first group, the second group?",
   "Use split_gap() with a formula that also contains work, and with the rows of women and of men from the table distress. Then add up the columns composition and remaining.",
   "The first table holds the rows with sex equal to female, the second one those with male. limits_of() takes the same three inputs as split_gap(), and its row composition holds the two limits."],
  [c("Composition part, women minus men", "women_composition", "a number `women_composition` in points of the score", 0.1658980, 0.002, [(-0.1658980, "The sign is turned round: women minus men."), (0.1658984+0.1696042, "This is the whole gap.")]),
   c("Remaining part, women minus men", "women_remaining", "a number `women_remaining` in points of the score", 0.1696037, 0.002, [(-0.1696037, "The sign is turned round: women minus men."), (0.1696042+0.1658984, "This is the whole gap.")]),
   c("Lower limit of the composition part", "women_limits[[1]]", "two numbers in `women_limits`", 0.102, 0.02, [(0.01, "This is a limit of the remaining part or of income. Take the row composition.")]),
   c("Upper limit of the composition part", "women_limits[[2]]", "two numbers in `women_limits`", 0.236, 0.025, [(0.31, "This is a limit of the remaining part. Take the row composition.")])],
  "Women report 0.34 signs of distress more than men. Half of it, 0.17 points (0.10 to 0.24), goes along with the six characteristics. Almost all of this belongs to work: +0.15 for its two rows together. The single rows, +0.19 and −0.04, depend on the category that is left out, so nobody should read them. Of the women, 21 per cent have neither a job nor look for one, against 6 per cent of the men. The other half of the gap is less certain (about 0.00 to 0.30). A report could say: \"Of the gap of 0.34 points, 0.17 (95 per cent interval 0.10 to 0.24) go along with the measured characteristics, mainly with work.\" Whether work or illness came first stays open.",
  ["C11"])
for x in p.C:  # compared with their sources again on this day
    if x["id"] in {"C23", "C24"}: x["checked"] = "2026-12-30"
p.write(["data.table"])
def save(n, d): open(D + "/" + n, "w").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
save("practice/data.json", {"files": [{"file": "data/distress.csv", "title": "National health survey of Spain 2011/12, people aged 25 to 59", "source": "S8", "licence": "Reuse allowed if source and date are named and nothing is distorted (legal notice of the Ministry of Health, Spain). Source: INE, Ministerio de Sanidad, ENSE 2011-2012, from the R package enseResp (changed 3 June 2026), copied 29 December 2026, a selection. The ministry does not support this use.", "retrieved": "2026-12-29", "rows": 11331, "preparation": "Taken from the public files for adults and households (R package enseResp). Rows: people aged 25 to 59 who answered for themselves and gave valid answers to the GHQ-12, on social support, education and work. The GHQ-12 was counted with 0, 0, 1, 1 for its four answers. Work comes from the household file, where several answers were possible: people who gave both work and unemployment were left out. Income is the middle of the stated bracket of the monthly net income of the household. Two values are assumptions of the author: 450 euros for the lowest bracket (550 euros or less) and 4,200 for the highest (more than 3,450). Partner is taken from the type of household. Weights were rounded to one decimal.", "variables": [{"name": "work", "description": "employed, unemployed, or other (retired, in education, at home, unable to work)"}, {"name": "distress", "description": "GHQ-12, number of signs of mental distress, 0 to 12"}, {"name": "income", "description": "Monthly net income of the household in 1,000 euros, middle of the bracket. Empty if not stated"}, {"name": "support", "description": "Perceived social support, 11 to 55, higher is better"}, {"name": "partner", "description": "1 = lives with a partner in a household of a couple, 0 = does not"}, {"name": "education", "description": "low (up to lower secondary), medium (upper secondary, intermediate vocational), high (higher vocational, university)"}, {"name": "sex", "description": "female or male"}, {"name": "age", "description": "Age in years, 25 to 59"}, {"name": "weight", "description": "Weight of the person, sums to the population"}]}]})
save("package.json", {"format": "primer-package", "format_version": 5, "id": "oaxaca-blinder-decomposition", "version": "1.0.0", "title": "Oaxaca-Blinder decomposition", "subtitle": "How to split a gap between two means with regression, and which numbers of the result can be read", "field": "Social epidemiology", "language": "en-GB", "created": "2026-12-29",
"learner": {"note": "Knows the Kitagawa decomposition and linear regression with several variables. Wants to split gaps in outcomes on a scale and to read published decompositions."},
"minutes": {"explainer": 26, "toy": 18, "case": 12, "quiz": 28, "practice": 46},
"goals": [{"id": "G1", "text": "Split a gap between two means into a composition part and a remaining part, from two regressions by hand and in R."}, {"id": "G2", "text": "Read a table with contributions of single variables, and tell which rows can be interpreted."}, {"id": "G3", "text": "Choose the reference coefficients that fit a question, and show how much the choice matters."}, {"id": "G4", "text": "Judge what a published decomposition shows, and which statements on causes or discrimination it does not support."}],
"prerequisites": [{"term": "Linear regression with several variables", "explanation": "Describes the average of an outcome as a level plus a coefficient for each variable. A coefficient compares people who are alike in all other variables."}, {"term": "Intercept", "explanation": "The level of a regression: the average outcome that it gives if all variables are zero."}, {"term": "Composition part", "explanation": "The part of a gap that goes along with different kinds of people in two populations. It was the first part of the Kitagawa decomposition."}, {"term": "Category that is left out", "explanation": "A variable with three categories enters a regression as two columns of 0 and 1. Both compare their category with the third one, which is left out."}, {"term": "R with data.table (for the practice)", "explanation": "You can run a script and read table[rows, columns, by]. The practice explains the functions for regression in short."}],
"scope": {"includes": ["Two parts from two regressions", "The picture with quantities", "Contributions of single variables", "Zero points and omitted categories", "The choice of the coefficients", "Confounding and consequences", "Intervals from a bootstrap"], "excludes": [{"topic": "Details of versions for logistic regression", "reason": "The idea is the same, and the rules for the contributions of single variables would need a primer of their own."}, {"topic": "Gaps at other points than the mean", "reason": "Differences in the highest or lowest tenth need regressions for quantiles."}, {"topic": "Effects of an intervention", "reason": "This needs a causal question and its assumptions, which have primers of their own."}]},
"follow_ups": [{"title": "Decomposing the concentration index", "why": "Applies contributions of single variables to an inequality along the whole range of incomes.", "relation": "next_step"}, {"title": "Unequal exposure and unequal vulnerability", "why": "Asks the same question for a risk: different exposure, or different harm at the same exposure?", "relation": "next_step"}, {"title": "Causal questions in social epidemiology", "why": "Shows what is needed before a part of a gap may be called an effect.", "relation": "background"}],
"open_points": ["The article by Jann (2008) and chapter 12 of the handbook of the World Bank were read in excerpts. These cover both parts, the coefficients, the contributions of single variables and the interpretation.", "The Swedish article prints its results as log odds. Its numbers, such as 0.286 and 0.142, can only be shares of people. The primer reads them as percentages. The text of the article says that education increased the gap, although its contribution has a minus sign. The primer follows the table.", "The two articles of 1973 were not read. The history follows Jann (2008).", "The income of the practice is the middle of a bracket, and it is not adjusted for the size of the household. The values for the lowest and the highest bracket (450 and 4,200 euros) are assumptions. With 275 euros for the lowest one, the composition part would be 0.376 in place of 0.363. A quarter of the people did not state it and were left out.", "The intervals of the practice treat people as drawn one by one. The Spanish survey drew areas and households first, so the true intervals are somewhat wider.", "The minutes are estimated from the length of the texts and the number of questions and steps. Nobody has measured them."]})
# verification.json is written by records2.py
