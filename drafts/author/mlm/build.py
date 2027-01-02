import sys, json
sys.path.insert(0, "/home/claude/work")
import pack
pack.DAY = "2026-12-30"
A = [a for a in sys.argv[1:] if not a.startswith("--")]; D = A[0] if A else "/home/claude/work/v16/draft/multilevel-models"
p = pack.Pack(D); X = "Crossref"; PP = "Publisher page"
p.source("S1", "application", True, ["Greenberg JK", "Olsen MA", "Poe J", "Dibble CF", "Yamaguchi K", "Kelly MP", "Hall BL", "Ray WZ"], 2021, "Administrative Data Are Unreliable for Ranking Hospital Performance Based on Serious Complications After Spine Fusion", "Spine", 46, 17, "1181-1190", "10.1097/BRS.0000000000004017", "https://pmc.ncbi.nlm.nih.gov/articles/PMC8363514/", used_for="The opening example: how far a ranking of hospitals separates true differences from chance.", registry=X)
p.source("S2", "methods", True, ["Merlo J", "Wagner P", "Ghith N", "Leckie G"], 2016, "An Original Stepwise Multilevel Logistic Regression Analysis of Discriminatory Accuracy: The Case of Neighbourhoods and Health", "PLOS ONE", 11, 4, "e0153778", "10.1371/journal.pone.0153778", "https://doi.org/10.1371/journal.pone.0153778", used_for="Two outcomes with a very small and a very large share between neighbourhoods, shrinkage, and yes/no outcomes.", registry=X)
p.source("S3", "methods", True, ["Merlo J", "Wagner P", "Austin PC", "Subramanian SV", "Leckie G"], 2018, "General and specific contextual effects in multilevel regression analyses and their paradoxical relationship: A conceptual tutorial", "SSM - Population Health", 5, None, "33-37", "10.1016/j.ssmph.2018.05.006", "https://doi.org/10.1016/j.ssmph.2018.05.006", used_for="Intraclass correlation, design effect, and the paradox of small shares and narrow intervals.", registry=X)
p.source("S4", "application", True, ["Williams AJ", "Wyatt KM", "Williams CA", "Logan S", "Henley WE"], 2014, "A repeated cross-sectional study examining the school impact on child weight status", "Preventive Medicine", 64, None, "103-107", "10.1016/j.ypmed.2014.04.003", "https://doi.org/10.1016/j.ypmed.2014.04.003", used_for="The real-world example: rankings of primary schools by the weight of their pupils.", registry=X)
p.source("S5", "teaching", True, ["Centre for Multilevel Modelling, University of Bristol"], 2026, "What are multilevel models and why should I use them?", "University of Bristol", url="https://www.bristol.ac.uk/cmm/learning/multilevel-models/what-why.html", used_for="Why groups need a level of their own, and what models with dummy variables for the groups cannot do.", registry=PP)
p.source("S6", "teaching", True, ["Centre for Multilevel Modelling, University of Bristol"], 2026, "A brush-up on residuals (teaching slides without a date, seen in 2026)", "University of Bristol", url="https://www.bristol.ac.uk/media-library/sites/cmm/migrated/documents/residuals.pdf", used_for="The shrinkage factor, when it is strong or weak, and the example with girls' schools.", registry=PP)
p.source("S7", "data", True, ["Instituto Nacional de Estadística", "Ministerio de Sanidad"], 2018, "Encuesta Nacional de Salud 2017: Metodología", "Instituto Nacional de Estadística", url="https://ine.es/metodologia/t15/t153041917.pdf", read="part", used_for="Data of the practice: sample, fieldwork, interviews and questionnaire.", registry=PP)
p.source("S8", "software", False, ["Gonzalo Almorox E"], 2026, "enseResp: Information on the Spanish Health Survey", "GitHub", url="https://github.com/ropenspain/enseresp", read="part", used_for="R package with the public files of the survey and their code lists, from which the data file was made.", registry=PP)
p.source("S9", "software", True, ["Pinheiro J", "Bates D", "R Core Team"], 2023, "nlme: Linear and Nonlinear Mixed Effects Models. R package version 3.1-164", "CRAN", url="https://cran.r-project.org/package=nlme", read="part", used_for="The function lme() of the practice and its documentation.", registry=PP)
p.source("S10", "software", False, ["Bates D", "Mächler M", "Bolker B", "Walker S"], 2015, "Fitting Linear Mixed-Effects Models Using lme4", "Journal of Statistical Software", 67, 1, None, "10.18637/jss.v067.i01", "https://doi.org/10.18637/jss.v067.i01", read="not_read", used_for="Further reading: the other common R package for these models.", registry=X)
p.source("S11", "methods", False, ["Merlo J", "Chaix B", "Yang M", "Lynch J", "Råstam L"], 2005, "A brief conceptual tutorial of multilevel analysis in social epidemiology: linking the statistical concept of clustering to the idea of contextual phenomenon", "Journal of Epidemiology and Community Health", 59, 6, "443-449", "10.1136/jech.2004.023473", "https://doi.org/10.1136/jech.2004.023473", read="abstract", used_for="Further reading: the first of a series of tutorials with blood pressure as its example.", registry=X)
p.source("S12", "textbook", True, ["Roback P", "Legler J"], 2021, "Beyond Multiple Linear Regression: Applied Generalized Linear Models and Multilevel Models in R", "Chapman and Hall/CRC", doi="10.1201/9780429066665", url="https://bookdown.org/roback/bookdown-BeyondMLR/ch-multilevelintro.html", read="part", used_for="Chapter 8 with an introduction to multilevel models: random intercepts, both meanings of the intraclass correlation, shrinkage.", registry=X)

p.claim("C1", "number", "For fusion operations on the neck, the reliability of a hospital's rate of serious complications was between 0.04 and 0.28 in the years 2010 to 2017. 0 means that all differences between hospitals are due to chance, 1 that all are true. The authors conclude that such rates should not be used for public reporting or payment by performance.", [("S1", "Abstract, Methods, and Discussion, last paragraph")])
p.claim("C2", "definition", "The intraclass correlation is the variance between groups divided by the sum of the variances between and within groups. It is also the average correlation between two outcomes from the same group.", [("S12", "section 8.6.2"), ("S3", "Introduction, and section 2.1, example with twins"), ("S6", "slides on the variance partitioning coefficient")])
p.claim("C3", "number", "A study in Malmö looked at 43,291 people in 218 neighbourhoods. With age, sex and income in the models, the intraclass correlation was 1.1 per cent for the use of psychotropic drugs and close to 60 per cent for the choice of a private general practitioner.", [("S2", "Abstract, and Results, General Contextual Effects, both outcomes")])
p.claim("C4", "definition", "The shrinkage factor is the variance between groups, divided by the sum of this variance and the variance within groups divided by the size of the group. Shrinkage is strong if a group has few members, the variance within is large and the variance between is small.", [("S6", "slides on the shrinkage factor"), ("S2", "Methods, Step 2")])
p.claim("C5", "definition", "The design effect is 1 plus the size of the cluster minus 1, times the intraclass correlation. The number of people divided by the design effect is the effective sample size. For 50 pairs of twins with a correlation of 0.9, the 100 people count like 53 unrelated ones.", [("S3", "section 2.1, On the design effect and the effective sample size")])
p.claim("C6", "number", "In a teaching example with pupils in schools, girls' schools lie 0.244 above mixed schools in the model with one level (standard error 0.034). In the multilevel model, it is 0.258 (0.117).", [("S6", "slide with the comparison of both models")])
p.claim("C7", "interpretation", "A paradox: if places say little about the outcome of a person, small associations with one of their characteristics become statistically significant more easily.", [("S3", "Abstract, and Discussion and conclusions")])
p.claim("C8", "fact", "A multilevel model can hold the levels of groups and characteristics of groups together. With dummy variables for the groups, both cannot be separated.", [("S5", "reasons for multilevel models, third reason")])
p.claim("C9", "definition", "For yes/no outcomes, the intraclass correlation is mostly calculated on the scale of an underlying continuous response. The median odds ratio translates the variance between neighbourhoods into an odds ratio.", [("S2", "Methods, Step 2")])
p.claim("C10", "fact", "The study used five years of the National Child Measurement Programme (2006/07 to 2010/11) with 57,976 children aged 4 to 5 and 10 to 11 years from 300 primary schools across Devon.", [("S4", "Abstract, Method")])
p.claim("C11", "number", "The intraclass correlation of the schools was 0.019, 0.016, 0.017, 0.021 and 0.005 in the five years. The number of pupils was between 10,376 and 12,233 a year, the number of schools between 290 and 303.", [("S4", "Table 1")])
p.claim("C12", "number", "The agreement between two years, measured with Lin's concordance correlation, was between 0.10 and 0.23 for the observed ranking and between −0.06 and 0.10 for value added.", [("S4", "Table 4")])
p.claim("C13", "number", "The kappa values for the fifths of the ranking across the five years were 0.06, 0.06 and 0.05 for the observed, the expected and the value-added ranking.", [("S4", "Results, second paragraph, and Discussion, first paragraph")])
p.claim("C14", "number", "At best, 16 to 47 per cent of the differences between the observed averages of the schools in one year were true differences.", [("S4", "Table 1")], "computed", "Weight = ICC / (ICC + (1 − ICC) / pupils per school) for each of the five years, with the average number of pupils per school (35.8, 39.4, 39.9, 40.5 and 38.0): 0.41, 0.39, 0.41, 0.47 and 0.16.")
p.claim("C15", "interpretation", "The authors conclude that the impact of individual schools on the weight status of pupils was small and changed over the years. Rankings with value-added methods are no reliable way to find schools that need resources. Prevention has to extend beyond the school gates.", [("S4", "Discussion, last paragraph")])
p.claim("C16", "fact", "The Spanish health survey of 2017 drew about 2,500 census sections, 15 dwellings in each of them, and one adult per household, all at random. It interviewed people in person from October 2016 to October 2017.", [("S7", "pp. 7, 10-12 and 17")])
p.claim("C17", "fact", "The General Health Questionnaire with 12 items asks adults about the last weeks and serves to find a risk of poor mental health.", [("S7", "pp. 35-36")])
p.claim("C18", "fact", "The function lme() of the R package nlme fits a linear mixed-effects model. The formula after random names the random effects and, after the bar, the groups.", [("S9", "help page of lme")])
p.claim("C19", "interpretation", "Shrunken values protect against reading too much into the extreme values of very small neighbourhoods. Rankings of neighbourhoods are unreliable, so they need intervals.", [("S2", "Methods, Step 2")])

p.claim("C20", "number", "The Spanish health survey of 2017 found 33,046 households in the dwellings that it had drawn. Of these, 27.8 per cent did not take part. It interviewed 23,090 adults.", [("S7", "pp. 25-26 of the English edition")])
p.claim("C21", "fact", "On average over all places, the shrunken average lies closer to the true level of a place than its observed average, if levels and answers vary as the model assumes.", [("S6", "slides on the shrinkage factor")], "computed", "Expected squared error of the guess: (1 − w)² times the variance between places plus w² times the variance within divided by the number of people. It is smallest at the weight of C4. The observed average has w = 1.")

p.choice("Q1", "core", "G1", "In a study of 60 clinics, the intraclass correlation of blood sugar is 0.25. Which sentence is right?",
  [("A quarter of the patients have a value that depends on the clinic.", False, "The share refers to the variation, not to people."),
   ("Two patients of the same clinic have values that correlate with 0.25.", True, "Yes. The share between groups is also the expected correlation of two members."),
   ("The best clinic has values that are 25 per cent better than the worst one.", False, "The number says nothing about the distance between two clinics."),
   ("A quarter of the clinics differ from the average of all clinics.", False, "Nearly every clinic differs a little. The number compares two variances.")],
  ["Which two people does the second meaning of the share compare?"],
  "The variance between clinics is a quarter of the whole variance. This is also the correlation of two patients from one clinic.",
  "explainer#variation", ["C2"])
p.number("Q2", "core", "G1", "The averages of the schools in a city vary with a standard deviation of 3 points around their overall mean, apart from chance. Within the schools, the pupils vary with a standard deviation of 9 points. What is the intraclass correlation in per cent?", 10, 0.05, 0,
  [(25, "These are standard deviations. Square them first, because only variances add up."),
   (33, "This divides one standard deviation by the other. Square both, and divide by the sum."),
   (11, "This is the variance between divided by the variance within. Divide by the sum of both."),
   (90, "This is the share within schools.")],
  ["The share is made of variances.", "The two variances are 9 and 81."],
  "3² = 9 and 9² = 81. 9 ÷ (9 + 81) = 0.10, or 10 per cent.",
  "explainer#variation", ["C2"], unit="per cent")
p.number("Q3", "core", "G2", "In a region, the average waiting time is 40 days. The variance between hospitals is 25, the variance within hospitals 225. A hospital with 6 patients in the sample has an average of 60 days. Where does the multilevel model put this hospital?", 48, 0.05, 0,
  [(42, "This uses the intraclass correlation as the weight, as if there were only one patient. Divide the variance within by 6 first."),
   (60, "This is the observed average. Part of the distance is chance."),
   (52, "This keeps the share of chance. The other share is kept."),
   (8, "This is the distance that is kept. Add it to the average of the region.")],
  ["How large is the variance of an average of 6 patients?", "Chance: 225 ÷ 6 = 37.5. The weight is 25 ÷ (25 + 37.5)."],
  "Weight: 25 ÷ (25 + 37.5) = 0.40. The distance is 20 days, and 0.40 × 20 = 8 days are kept. So the estimate is 48 days.",
  "explainer#shrinkage", ["C4"], unit="days")
p.choice("Q4", "core", "G2", "A ministry ranks 300 villages by the share of children with asthma. The ten highest and the ten lowest are all tiny. What is the best first explanation?",
  [("Tiny villages have both the worst and the best air in the country.", False, "This would need a cause that works in two directions at once."),
   ("Doctors in tiny villages are worse at recognising asthma in children.", False, "This could explain one end of the ranking, and not both."),
   ("In tiny villages, chance moves the share further, in both directions.", True, "Yes. With few children, one case more or less changes the share a lot."),
   ("Families with ill children move into tiny villages, and healthy ones leave.", False, "This could explain high shares only.")],
  ["What do both ends of the ranking have in common?"],
  "The spread of an average grows as the number of people falls. A model would pull these villages towards the middle.",
  "explainer#shrinkage", ["C4", "C19"])
p.text("Q5", "core", "G2", "The mayor of a small town complains: \"Our 12 patients had the longest waiting time of all. Your model hides our problem in the middle.\" Write three or four sentences. Why does the model do this, what does it learn from the other towns, and what does the estimate say about this one?",
  [(2, "Explains that the average of few people contains much chance, so an extreme value is partly luck, and the model keeps only a part of the distance."),
   (1, "Says that the model learns from the other towns how much towns differ."),
   (2, "Says that the estimate is no proof that all is well: with 12 patients, nobody can tell yet, and more data would help.")],
  "The average of only 12 patients wavers a lot, so the longest waiting time of all is partly bad luck. The model looks at all towns to learn how much they really differ. It then keeps only the part of the distance that chance cannot explain. This makes the estimates better on average over all towns. For this town, it does not mean that there is no problem. It means that 12 patients are too few to tell, and the next step is to look at more patients.",
  ["Say first what chance does to an average of 12, and then what the estimate does not say."],
  "Shrinkage is a statement about what we know. It gives small places a careful estimate and no certificate of good health.",
  "explainer#shrinkage", ["C4", "C19"])
p.number("Q6", "core", "G3", "A trial tests a new menu in canteens. It includes 30 canteens with 41 guests each, and the intraclass correlation of the outcome is 0.05. How many independent people are the 1,230 guests worth for the comparison of the canteens?", 410, 0.5, 0,
  [(1230, "This would be right if guests of one canteen had nothing in common."),
   (30, "This would be right if all guests of a canteen gave the same answer."),
   (403.279, "The design effect uses the number of guests minus 1."),
   (3, "This is the design effect. Divide the number of guests by it."),
   (1168.5, "This takes 5 per cent away. The loss grows with the number of guests per canteen.")],
  ["How much does each further guest of the same canteen add to the design effect?", "Design effect: 1 + 40 × 0.05."],
  "The design effect is 1 + 40 × 0.05 = 3. So 1,230 ÷ 3 = 410 independent people. An intraclass correlation of 5 per cent costs two thirds of the sample here.",
  "explainer#intervals", ["C5"])
p.choice("Q7", "core", "G3", "A survey asks 50 people in each of 60 towns. An ordinary regression and a multilevel model contain the income of the person and the unemployment rate of the town. Rich and poor people live in every town. Which standard error changes most between the two models?",
  [("The one of the unemployment rate, which becomes larger", True, "Yes. For this rate, there are only 60 different values, and people of one town are partly copies of each other."),
   ("The one of the income of the person, which becomes larger", False, "People with different incomes are compared within the same towns, so the standard error hardly changes."),
   ("Both by the same factor, because the sample is the same", False, "What counts is whether a characteristic differs within towns or only between them."),
   ("Neither of them, because both models have the same coefficients", False, "Similar coefficients can have very different standard errors.")],
  ["For which of the two characteristics do all people of a town have the same value?"],
  "Characteristics of a place are compared between places. There, the number of places counts more than the number of people.",
  "explainer#intervals", ["C5", "C6"])
p.choice("Q8", "core", "G3", "\"We found a clear link between the number of parks and depression (p < 0.001). So the neighbourhood is important for depression.\" The intraclass correlation of the neighbourhoods is 0.4 per cent. What is wrong with the second sentence?",
  [("Nothing, because the p value is far below the usual limit.", False, "A p value says how well a link can be told from none, and nothing about its size."),
   ("The p value must be wrong, because it does not go together with 0.4 per cent.", False, "Both fit well together: a small share makes intervals narrow."),
   ("Parks are a characteristic of places, and these need no p value in a model.", False, "They can be tested like any other characteristic, in a model with places."),
   ("Knowing the neighbourhood says next to nothing about who is depressed.", True, "Yes. 99.6 per cent of the variation lies among people of the same neighbourhood.")],
  ["What does the share say that the p value does not?"],
  "The less places differ, the easier a small link with one of their characteristics becomes significant. Report both numbers.",
  "explainer#intervals", ["C7"])
p.text("Q9", "core", "G4", "Two studies ask whether people in regions with more doctors are healthier. Study A gives each region a random level. Study B gives each region a fixed level of its own. Each region has one number of doctors. Say which study can answer the question, why the other one cannot, and name one weakness of the first.",
  [(2, "Says that study A can answer it, because random levels leave room for a characteristic of the region."),
   (2, "Explains that in study B the fixed levels already contain everything that is the same for all people of a region, so the number of doctors cannot be separated from them."),
   (1, "Names the weakness: unmeasured differences between regions that go along with the number of doctors, such as wealth, can distort the result.")],
  "Study A can answer it. The random levels describe how much regions differ, and the number of doctors can stand beside them as a characteristic of the region. In study B, each region has a level of its own. This level already contains everything that all people of the region share, also the number of doctors. The two cannot be told apart. Study A has a price: it treats the levels as unrelated to the number of doctors. If rich regions have more doctors and healthier people for other reasons, the result mixes both.",
  ["Does the number of doctors differ among people of the same region?"],
  "The question decides about the kind of levels. For characteristics of places, random levels are needed, and unmeasured differences between places stay a worry.",
  "explainer#choose", ["C8"])
p.choice("Q10", "core", "G4", "You add the age of the people to a model for the use of hospitals in 80 districts. The variance between districts falls from 12 to 7, the variance within districts hardly changes. What does this say?",
  [("Age plays a role only for whole districts, and not for the single people who live in them.", False, "Age can also go along with the use of hospitals within districts. This would show in its coefficient."),
   ("A large part of the differences between districts goes along with their age structure.", True, "Yes. Districts with many older people use hospitals more."),
   ("The districts have become more alike since the first model was fitted.", False, "The data are the same. Only the model has changed."),
   ("The model with age is wrong, because a variance cannot become smaller.", False, "It describes what is left, and this can become smaller.")],
  ["What do the variances describe once a characteristic is in the model?"],
  "With characteristics in the model, the variance between places is what they leave open. Here, 5 of 12 go along with age.",
  "explainer#model", ["C2"])
p.choice("Q11", "core", "G4", "A team has data on 8,000 people in four countries and wants to compare blood pressure between education groups. What do you suggest for the countries?",
  [("Leave them out, because four groups cannot bias anything", False, "Four countries can differ a lot. If education differs between them as well, this distorts the comparison."),
   ("A random level, because the people are grouped in countries here", False, "From four levels, nobody can estimate how much countries differ in general."),
   ("A separate study for each country, with no common result", False, "This is possible, and it gives away the common comparison."),
   ("A fixed level for each country, because there are only four", True, "Yes. Education varies within each country, so the fixed levels do no harm to the question.")],
  ["Would you estimate a standard deviation from four numbers?"],
  "Random levels need enough groups. With few of them, and a characteristic that varies within groups, fixed levels are the simple choice.",
  "explainer#choose", ["C8"])

p.number("Q12", "refresh", "G1", "The variance of cholesterol between families is 0.3, the variance within families 0.9. What is the intraclass correlation in per cent?", 25, 0.05, 0,
  [(33, "This divides by the variance within. Divide by the sum."),
   (75, "This is the share within families.")],
  ["What is the whole variance?"],
  "0.3 ÷ (0.3 + 0.9) = 0.25.",
  "explainer#variation", ["C2"], unit="per cent")
p.choice("Q13", "refresh", "G2", "Two clinics have the same observed average, far above the overall one. Clinic A has 5 patients, clinic B 200. Where does the model put them?",
  [("Both at the same place, because the averages are equal", False, "The number of patients decides how much an average counts."),
   ("A closer to the overall average than B", True, "Yes. The average of 5 patients contains more chance."),
   ("B closer to the overall average than A", False, "It is the other way round. Many patients protect against the pull."),
   ("Both at the overall average, because models remove outliers", False, "The model keeps a part of every distance. For B it is nearly all.")],
  ["Which average contains more chance?"],
  "The fewer people stand behind an average, the stronger the pull.",
  "explainer#shrinkage", ["C4"])
p.choice("Q14", "refresh", "G3", "You can ask 1,000 people in a study that compares villages. Which plan tells you most about a characteristic of the villages?",
  [("10 villages with 100 people each", False, "Few villages with many people hold the least information about villages."),
   ("20 villages with 50 people each", False, "Better than ten, but there is a plan with more villages."),
   ("100 villages with 10 people each", True, "Yes. The more villages, the fewer people are partly copies of each other."),
   ("All plans are equal, because 1,000 people are asked", False, "This would only be true if people of one village had nothing in common.")],
  ["What does the design effect do if the number of people per village grows?"],
  "For a characteristic of places, more places help more than more people per place.",
  "explainer#intervals", ["C5"])
p.text("Q15", "refresh", "G4", "Say in two sentences what a random intercept is, and what is random about it.",
  [(2, "Says that each group has a level of its own, above or below what the characteristics in the model predict."),
   (1, "Says that these levels are seen as draws from a distribution whose variance the model estimates.")],
  "Each group has a level of its own, which lies above or below what the characteristics in the model predict. The model sees these levels as draws from a normal distribution around zero and estimates how much they vary.",
  ["What does the part u in the formula stand for?"],
  "One variance describes all levels together. This is what links the groups with each other and leads to shrinkage.",
  "explainer#model", ["C8"])
p.choice("Q16", "refresh", "G1", "An institute ranks the regions of a country by health. Which finding speaks most for trusting the ranking?",
  [("The regions differ by up to 30 per cent in one year.", False, "Large observed differences can come from chance, above all with few people."),
   ("The ranking looks nearly the same in the next year.", True, "Yes. Chance does not repeat itself."),
   ("Every region has at least one very healthy district.", False, "This says nothing about the differences between regions."),
   ("The regions at the top are the ones that were expected.", False, "Expectations are no test. They may come from last year's ranking.")],
  ["Which finding could chance not produce easily?"],
  "A second year is the simplest test of a ranking.",
  "case#lessons", ["C12"])

c = p.check
p.task("exercise", "Exercise between neighbourhoods", "G1",
  ["Which formula gives a model that holds nothing but an overall average?",
   "Write the outcome on the left of ~ and 1 on the right. variances_i then holds two numbers with the names between and within.",
   "The first result is one of the two numbers, chosen by its name in double square brackets. The second one divides it by sum() of both, times 100."],
  [c("Variance between places", "between_i", "a number `between_i`", 0.0227262, 0.0001, [(0.1507521, "This is a standard deviation. The variance is its square."), (0.2122924, "This is the variance within places."), (0.5296983, "This is mental distress. Change the outcome to inactive.")]),
   c("Intraclass correlation in per cent", "icc_i", "a number `icc_i` in per cent", 9.6699552, 0.02, [(0.0966996, "This is a share. Multiply it by 100."), (10.7051371, "This divides by the variance within. Divide by the sum of both."), (7.4225, "This is mental distress. Change the outcome to inactive."), (90.3300448, "This is the share within places.")])],
  "About 10 per cent of the variation in exercise lies between neighbourhoods, a little more than for distress. Neighbours resemble each other in whether they exercise. The number does not say why. Neighbourhoods can differ in parks and paths, in the age and jobs of their residents, or in their region. A share of 90 per cent within neighbourhoods also means that a programme for a few inactive neighbourhoods would miss most inactive people.",
  ["C2"])
p.task("second-survey", "A second survey in the same places", "G2",
  ["What does the model do with the distance between first and overall_1?",
   "Calculate the weight as in the guided part, with the variances in v and the column people. The guess is the overall average plus the weight times the distance. The blank in halves[____, ...] is a condition on first.",
   "Compare first with 5 for the condition. In the formula of the guess, v[[\"between\"]] stands above and below the line, and v[[\"within\"]] is divided by people."],
  [c("First survey", "top$first", "a table `top` with a column `first`", 6.2236111, 0.002, [(6.5115196, "These are only places above 5 points. The task says 5 or more."), (2.1085317, "This is the second survey.")]),
   c("Guess of the model", "top$guess", "a table `top` with a column `guess`", 2.5974992, 0.004, [(1.814651, "The weight uses the variance within as if there were one person per place. Divide it by people."), (1.193673, "This is the part of the distance that is kept. Add the overall average."), (1.550496, "The weight belongs to the distance from the overall average, and not to the average itself."), (2.471892, "These are the variances and the average of all people. The model should know only the first survey.")]),
   c("Second survey", "top$second", "a table `top` with a column `second`", 2.1085317, 0.002, [(6.2236111, "This is the first survey.")])],
  "In the first survey, these 84 neighbourhoods had 6.2 points on average. In the second one, they have 2.1. A newspaper might write: \"Distress in the worst neighbourhoods falls by two thirds.\" But nothing has changed, because both surveys took place at the same time. The first averages were high partly by chance, and chance does not repeat itself. The model had guessed 2.6 and came much closer. The guess is still a little too high, because the model expects the same spread of answers in every place. Where the first average is high, the answers lie much further apart, so chance is larger there. The last table takes in all neighbourhoods: the squared error of the model is 2.06, against 3.57 for the raw averages. Even the overall average, given to everybody, does better than the raw averages (2.17).",
  ["C4", "C19"])
p.task("worth", "What the sample is worth", "G3",
  ["The design effect needs the number of people per place and the intraclass correlation of inactive.",
   "effect is 1 + (n - 1) times the intraclass correlation as a share. effective divides the number of people by it. For the ratio, fit lm() and lme() with village, sex and age, as in the guided part, and divide the two standard errors of village.",
   "The standard errors are in the square roots of diag(vcov(model)), with the name village. Divide the one of lme() by the one of lm()."],
  [c("Design effect", "effect", "a number `effect`", 1.7028435, 0.003, [(1.799543, "Subtract 1 from the number of people per place."), (71.281788, "Use the intraclass correlation as a share, not in per cent."), (1.539488, "This is the design effect for distress. Use inactive.")]),
   c("Independent people", "effective", "a number `effective`", 12124.4262, 25, [(35156.915, "You have multiplied by the design effect. Divide by it."), (1466.3709, "You have divided the number of places. Divide the number of people.")]),
   c("Ratio of the standard errors", "ratio", "a number `ratio`", 1.3298776, 0.004, [(1.7685745, "This is the ratio of the variances. Take the square root."), (0.7519489, "This is the ordinary model divided by the multilevel one. Turn it round."), (1.2626415, "This is the ratio for distress. Use inactive.")])],
  "For a comparison of places, the 20,646 people are worth about 12,100. The standard error of village is 1.33 times as large in the multilevel model, close to the square root of the design effect (1.30). The small rest comes from the places, which do not all have the same number of people. With only 8 people per place, the design is efficient. With 100 people in each of 206 places, the design effect would be 1 + 99 × 0.097 = 10.6, and fewer than 2,000 would be left.",
  ["C5"])
p.task("regions", "Fixed levels for regions", "G4",
  ["Which part of the formula of the model multilevel has to grow?",
   "The new model is the old one with + factor(region) in the first formula. The fall is 100 times (1 minus after divided by before). The last line is the same as in the guided part, with the new model.",
   "lme() needs the same random part and the same data as before. For the interval, take the row \"village\" of the fixed effects from intervals()."],
  [c("Fall of the variance in per cent", "fall", "a number `fall` in per cent", 40.5998740, 0.1, [(0.4059987, "This is a share. Multiply it by 100."), (59.4001260, "This is what is left. The fall is the rest up to 100."), (68.3498113, "This divides by the variance afterwards. Divide by the one before."), (22.9285228, "This compares standard deviations. Use the variances.")]),
   c("Coefficient of village", "village_r[[\"est.\"]]", "a row `village_r` of intervals()", -0.0112782, 0.0005, [(-0.1800029, "This is the model without regions.")]),
   c("Upper limit", "village_r[[\"upper\"]]", "a row `village_r` of intervals()", 0.0930670, 0.001, [(-0.0717744, "This is the model without regions."), (-0.1156233, "This is the lower limit.")])],
  "About 41 per cent of the variance between neighbourhoods lies between the regions. And something else happens: the link with villages disappears. It was −0.18 points and is now −0.01, with an interval from −0.12 to 0.09. The table of the regions shows why. In Extremadura, more than half of the people live in villages, and people report the least distress of all. In Murcia, hardly anybody does, and people report the most. Within a region, people in villages report about as much as others. The random levels alone had not warned us, because they treat the differences between places as unrelated to village. Fixed levels for the regions take out everything that is the same within a region, measured or not.",
  ["C8"])
for x in p.C: x["checked"] = "2027-01-02" if x["id"] in ("C7", "C20", "C21") else "2026-12-30"
p.write(["data.table", "nlme"])
def save(n, d): open(D + "/" + n, "w").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
save("practice/data.json", {"files": [
 {"file": "data/adults.csv", "title": "Spanish health survey 2017, adults aged 25 or older with their neighbourhood, mental distress and exercise", "source": "S7", "licence": "Reuse allowed if source and date are named and nothing is distorted (legal notice of the Ministry of Health, Spain). Source: INE, Ministerio de Sanidad, ENSE 2017, from the R package enseResp (changed 3 June 2026), copied 29 December 2026, a selection. The ministry does not support this use.", "retrieved": "2026-12-29", "rows": 20646,
  "preparation": "Taken from the public files of the ENSE 2017 in the R package enseResp. Rows: adults aged 25 or older who answered for themselves (21,444 minus 662 with a proxy) and gave all twelve answers of the GHQ-12 (minus 136). Ages above 90 are written as 90. place numbers the census sections from 1 to 2,497 (first five digits of the household number). village is 1 for class 6 of the size of the municipality. distress counts the two unfavourable answers of each of the twelve questions. education: low = up to lower secondary, medium = upper secondary, high = higher vocational or university. inactive is 1 for the answer that leisure time holds no exercise. half splits the people of each neighbourhood at random into two halves of the same size, or with one person of difference.",
  "variables": [{"name": "region", "description": "Autonomous community or city, 19 in all"}, {"name": "place", "description": "Number of the neighbourhood (census section)"}, {"name": "village", "description": "1 if the municipality has less than 10,000 inhabitants, 0 if not"}, {"name": "sex", "description": "female or male"}, {"name": "age", "description": "Age in years, 90 for everybody older than that"}, {"name": "education", "description": "low, medium or high"}, {"name": "distress", "description": "Complaints in the General Health Questionnaire with 12 questions, 0 to 12"}, {"name": "inactive", "description": "1 if the person does no exercise in leisure time, 0 if not"}, {"name": "half", "description": "Random half of the neighbourhood, 1 or 2"}]}]})
save("package.json", {"format": "primer-package", "format_version": 5, "id": "multilevel-models", "version": "1.0.0", "title": "Multilevel models", "subtitle": "How much places differ, why small ones should not be trusted in a ranking, and what neighbours do to an interval", "field": "Statistics", "language": "en-GB", "created": "2026-12-30",
"learner": {"note": "Knows ordinary regression and has read results of multilevel models, and wants to understand variances, shrunken averages and the choice between random and fixed levels."},
"minutes": {"explainer": 28, "toy": 16, "case": 12, "quiz": 26, "practice": 55},
"goals": [{"id": "G1", "text": "Split the variation of an outcome into a part between and a part within groups, and read the intraclass correlation."}, {"id": "G2", "text": "Calculate a shrunken average and explain why it is the better guess for a small group."}, {"id": "G3", "text": "Say how much information grouped data hold for a comparison of groups, and which intervals become too narrow without the groups."}, {"id": "G4", "text": "Fit and read a model with a random intercept and characteristics of people and groups, and say when fixed levels are the better choice."}],
"prerequisites": [{"term": "Variance and standard deviation", "explanation": "The standard deviation is the typical distance of values from their mean. The variance is its square. Variances of independent parts add up, standard deviations do not."}, {"term": "Regression coefficient", "explanation": "How much the outcome changes on average if a variable is one unit higher and the other variables in the model stay the same."}, {"term": "Standard error", "explanation": "How far an estimate typically lies from the true value because only a sample was asked. An average of n independent people has the standard error: standard deviation divided by the square root of n."}, {"term": "95 per cent interval", "explanation": "A range that shows how much an estimate from a sample can differ by chance. For large samples, it reaches about two standard errors to each side."}],
"scope": {"includes": ["Variation between and within groups, and the intraclass correlation", "Shrunken averages and rankings", "Design effect and standard errors", "The random intercept with characteristics of both levels, and the choice between random and fixed levels"], "excludes": [{"topic": "Random slopes in practice", "reason": "They let a coefficient differ between groups. The text names them. Fitting and checking them needs a primer of its own."}, {"topic": "Logistic multilevel models in detail", "reason": "The ideas are the same, and the scale of the variance is another one. The last section says what changes."}, {"topic": "Weights of surveys in multilevel models", "reason": "Each level needs weights of its own. This is a special topic of survey statistics."}, {"topic": "What a place does to health", "reason": "A share of variation is no effect. The section on place and health asks this question."}]},
"follow_ups": [{"title": "Intersectional inequality (MAIHDA)", "why": "Uses the same model with combinations of social groups in the place of neighbourhoods.", "relation": "next_step"}, {"title": "Context or composition?", "why": "Asks what differences between places can say about the places themselves.", "relation": "next_step"}, {"title": "Fixed effects regression", "why": "Gives each group a level of its own and removes all stable differences between groups.", "relation": "alternative"}, {"title": "Hierarchical related regression", "why": "Joins data on people with data on areas in one multilevel model.", "relation": "next_step"}],
"open_points": ["The two teaching sources of the University of Bristol and the open textbook were read through a tool that returns paraphrases. The formula and the numbers of the example were asked for one by one. The Bristol pages name neither authors nor a date.", "The survey counts people of a census section as neighbours. Part of their similarity may come from interviewers, which the public files do not name.", "The practice uses linear models for a skewed score and for a yes/no outcome. Variances and coefficients are easy to read this way. Statements on single neighbourhoods would need a model that fits the outcome better.", "The article on schools translates a kappa of 0.06 into a share of 5 per cent of schools. The primer explains why this is no share. The authors were not asked."]})
open(D + "/sheet.md", "w").write('''## Question

How much does an outcome differ between groups, such as neighbourhoods, schools or clinics, and which characteristics go along with it?

## You need

Rows of people with an outcome, the group of each person and characteristics of people and groups. At least about ten groups, better thirty or more, with more than one person in most of them.

## You get

[The intraclass correlation]{C2}, shrunken averages of the groups, and coefficients with intervals that respect the groups.

## Another method

[Fixed effects regression](primer:fixed-effects-regression), if unmeasured differences between groups could distort the result, or if there are only a few groups.

## Formula

$$y_{ij} = \\beta_0 + \\beta_1 x_{ij} + u_j + e_{ij} \\qquad \\text{ICC} = \\frac{\\tau^2}{\\tau^2 + \\sigma^2} \\qquad w_j = \\frac{\\tau^2}{\\tau^2 + \\sigma^2/n_j}$$

$\\tau^2$ is the variance between groups, $\\sigma^2$ the variance within, $w_j$ the weight of an observed average of $n_j$ people.

## In R

```r
# dt: rows of people with outcome, place, age, sex, and deprivation of the place
library(data.table)
library(nlme)
stopifnot(!anyNA(dt[, .(outcome, place, deprivation, age, sex)]))
# 1. Empty model: variances between and within places, share with interval
empty <- lme(outcome ~ 1, random = ~1 | place, data = dt)
between <- getVarCov(empty)[1, 1]
within <- sigma(empty)^2
icc <- between / (between + within)
limits <- intervals(empty, which = "var-cov")$reStruct$place^2
icc_limits <- limits / (limits + within)
# 2. Observed and shrunken averages
overall <- fixef(empty)[[1]]
places <- dt[, .(n = .N, observed = mean(outcome)), keyby = place]
places[, weight := between / (between + within / n)]
places[, estimate := overall + weight * (observed - overall)]
# 3. Design effect for a comparison of places
effect <- 1 + (nrow(dt) / nrow(places) - 1) * icc
# 4. Characteristics of people and places, with intervals
model <- lme(outcome ~ deprivation + age + sex, random = ~1 | place,
  data = dt)
intervals(model, which = "fixed")
```

## Reading the result

"[x] per cent (interval) of the variation in [outcome] lay between [places]. One unit more deprivation went along with *b* points more (interval), among people of the same age and sex."

## Typical mistakes

- [A ranking shows raw averages, so small places stand at both ends.]{C4}
- [A characteristic of places is significant, and the tiny intraclass correlation goes unmentioned.]{C7}
- A small share between places is read as "places have no influence".
- Random levels are taken as protection against unmeasured differences between places. They are none.

## In a paper

We fitted a linear multilevel model with [n] people (level 1) in [k] neighbourhoods (level 2; [smallest] to [largest] people each) and a random intercept (REML, R package nlme). The intraclass correlation was [x] per cent (95 per cent interval) in the empty model and [y] per cent with age, sex and deprivation. Averages of neighbourhoods are shrunken estimates.

## References

S12 S3 S2 S9
''')
open(D + "/tutor.md", "w").write('''## Misunderstandings

- **"An intraclass correlation of 2 per cent means that schools do not matter."** It says that schools hardly differ. What all schools do alike does not show up in it. Ask what a trial would have to look like.
- **"Shrinkage is cheating with the data."** Let the learner guess the average of a second sample of four people from the same place. Nearly everybody pulls it towards the middle.
- **"The model says that our small place is fine."** It says that few people are too few to tell. Low information and good health look alike in a single number. Ask what the estimate would be with no patients at all.
- **"With a multilevel model, all standard errors become larger."** Those of characteristics of places do. Those of characteristics that vary within places hardly change and may become smaller. Ask with whom a woman is compared in the model: with men of her own town, or of other towns?
- **"Random effects control for the place."** They let the levels vary, and treat them as unrelated to the exposure. The task `regions` shows what this can miss. Ask what the coefficient of smoking would pick up if poorer towns had more smokers.
- **"The intraclass correlation is an effect of the place."** It also contains who lives there, and in surveys perhaps the interviewer. Ask what would happen to the number if the residents of two streets changed places.
- **"More people solve everything."** For a characteristic of places, more people per place soon add little. The number of places counts. Ask how much 1,000 further pupils of one school tell about the effect of its canteen.

## Other explanations

- **A choir and soloists.** Ten singers of one choir sing nearly the same tune. To know how people sing in general, ten soloists from ten towns tell more than one choir with ten voices.
- **A new restaurant with one review.** Five stars from one guest are worth less than 4.6 stars from 800. Most people shrink such averages without knowing the word.
- **The rookie of the season.** A player who scores in the first three games will hardly score in every game. A good guess lies between the start and the average of all players. How close it lies to the start depends on how much players differ.

## Toy example

The state holds three values. `people` is the number of people asked in town A, `mean` their observed average, `between` the standard deviation of the true levels of the towns. Fixed: overall average 50, standard deviation within towns 20, town B with 150 people and an average of 62.

Experiments: 1. Ask more people: 8 to 32 people, the estimate of A goes from 63.5 to 70.1 and the weight from 56 to 84 per cent. 2. Towns that are more alike: `between` from 8 to 4, A falls from 63.5 to 55.8, B from 61.5 to 60.3, so B stands first. 3. A small number: `between` from 0 to 4, the intraclass correlation goes from 0 to 3.8 per cent, and 1,000 people are worth 520.

Challenges, with a solution each: average 74, `between` 1 (A at 50.5). 400 people, average 61, `between` 2 (A 58.8, B 57.2). `between` 17 (1,000 people are worth 90).

The third experiment compares towns, so the rings and dots play no role in it. If a learner looks there for the answer, point to the last row of the table.

## Real-world example

The strength of the study is the repeated ranking. A learner may ask why the observed agreement is lower than the weight of about 0.4. Go through the reasons: true differences may have changed, the children are others each year, and the calculation uses the average number of pupils per school.

The sentence on "5 per cent of the schools" is a good exercise in reading. Kappa compares the agreement with the one expected from chance. With five equal groups, chance alone keeps a school in the same fifth in one of five cases from one year to the next.

The calculation of 16 to 47 per cent is by the author of the primer {C14}.

## Quiz

- **Q2:** the most common slip is to divide standard deviations. Let the learner check whether 3 and 9 add up to the whole.
- **Q3:** three steps: chance, weight, distance. 42 means that the 6 patients were forgotten.
- **Q5:** the full answer needs both halves: why the pull is right on average, and why it is no all-clear for this town.
- **Q6:** 403 means 41 in place of 40. The point is the size of the loss, two thirds with a correlation of 0.05.
- **Q8:** both numbers of the study are right. The conclusion mixes up "can be told from zero" and "matters for people".
- **Q9:** ask whether the number of doctors differs among two people of the same region.

## R practice

- **By hand:** variance within 6.62, of the observed averages 1.36, chance 0.89, between 0.47, share 6.6 per cent.
- **Model:** between 0.530, within 6.607, intraclass correlation 7.4 per cent (6.5 to 8.4).
- **Shrink:** place 1699 with 6 people from 7.7 to 3.4. Place 2163 with 10 people from the sixth to the second position. 312 places without complaints go to 0.7 to 1.3.
- **Village:** −0.19 (standard error 0.044) in the ordinary model, −0.18 (0.055) in the multilevel one.
- **exercise:** 0.0227 between, 9.7 per cent.
- **second-survey:** 84 places, 6.2 in the first survey, guess 2.6, second survey 2.1. The guess is still too high, because the model takes the variance within places as 6.6 everywhere. Among the places at the top of the first survey, it is about 29. Choosing the highest averages is no reason: in data made from the model itself, guess and second survey agree. Squared errors over all places: 3.57 raw, 2.06 model, 2.17 overall average.
- **worth:** design effect 1.70, 12,124 people, ratio 1.33.
- **regions:** the variance falls by 41 per cent, village −0.01 (−0.12 to 0.09). Extremadura: 55 per cent in villages, 0.6 points. Murcia: 4 per cent, 2.5 points.
- **Own data:** the script stops with fewer than ten groups, if every group has one row, if a characteristic has one value only, or if one in `my_places` differs within a group. It prints how many rows have all answers, and an interval for the intraclass correlation.

## Limits

The primer covers a random intercept for outcomes on a scale. Random slopes, logistic models and weights are only named. It does not say what a place does to health: a share of variation is no effect. The cities, clinics and towns in the text, the toy example and the quiz are invented.
''')
if "--record" in sys.argv: exec(open("/home/claude/work/v16/p/mlm/record.py").read())
