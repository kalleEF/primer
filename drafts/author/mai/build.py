import sys, json
sys.path.insert(0, "/home/claude/work")
import pack
pack.DAY = "2026-12-30"
A = [a for a in sys.argv[1:] if not a.startswith("--")]; D = A[0] if A else "/home/claude/work/v16/draft/intersectional-multilevel-models"
p = pack.Pack(D); X = "Crossref"; PP = "Publisher page"
p.source("S1", "methods", True, ["Evans CR", "Leckie G", "Subramanian SV", "Bell A", "Merlo J"], 2024, "A tutorial for conducting intersectional multilevel analysis of individual heterogeneity and discriminatory accuracy (MAIHDA)", "SSM - Population Health", 26, None, "101664", "10.1016/j.ssmph.2024.101664", "https://doi.org/10.1016/j.ssmph.2024.101664", used_for="The main reference: strata, both models, VPC and PCV, shrinkage, and how to read additive results.", registry=X)
p.source("S2", "application", True, ["Färber F", "Alonso-Perez E", "Heidemann C", "Du Y", "Stadler G", "Gellert P", "O’Sullivan JL"], 2024, "Intersectional analysis of social disparities in type 2 diabetes risk among adults in Germany: results from a nationwide population-based survey", "BMC Public Health", 24, 1, "498", "10.1186/s12889-024-17903-5", "https://doi.org/10.1186/s12889-024-17903-5", used_for="The real-world example.", registry=X)
p.source("S3", "methods", True, ["Mahendran M", "Lizotte D", "Bauer GR"], 2022, "Describing Intersectional Health Outcomes", "Epidemiology", 33, 3, "395-405", "10.1097/EDE.0000000000001466", "https://pmc.ncbi.nlm.nih.gov/articles/PMC8983950/", used_for="A comparison of six methods with simulated data.", registry=X)
p.source("S4", "methods", True, ["Bauer GR", "Churchill SM", "Mahendran M", "Walwyn C", "Lizotte D", "Villa-Rueda AA"], 2021, "Intersectionality in quantitative research: A systematic review of its emergence and applications of theory and methods", "SSM - Population Health", 14, None, "100798", "10.1016/j.ssmph.2021.100798", "https://doi.org/10.1016/j.ssmph.2021.100798", used_for="What the theory asks of numbers, and why the scale counts.", registry=X)
p.source("S5", "methods", False, ["Merlo J", "Kaufman JS", "Leckie G"], 2026, "From Averages to Heterogeneity: A Plain-Language Guide to MAIHDA in Epidemiology", "International Journal of Social Determinants of Health and Health Services", 56, 3, "318-331", "10.1177/27551938261423042", "https://doi.org/10.1177/27551938261423042", used_for="An overview by the authors of the approach, with its critics and its limits.", registry=X)
p.source("S6", "application", True, ["Crenshaw K"], 1989, "Demarginalizing the Intersection of Race and Sex: A Black Feminist Critique of Antidiscrimination Doctrine, Feminist Theory and Antiracist Politics", "University of Chicago Legal Forum", 1989, None, "139-167", url="https://stonecenter.gc.cuny.edu/files/2022/09/Strolovitch-2.pdf", read="part", used_for="The case against General Motors, and the origin of the word intersectionality.", registry=PP)
p.source("S7", "textbook", False, ["Roback P", "Legler J"], 2021, "Beyond Multiple Linear Regression: Applied Generalized Linear Models and Multilevel Models in R", "Chapman and Hall/CRC", doi="10.1201/9780429066665", url="https://bookdown.org/roback/bookdown-BeyondMLR/ch-multilevelintro.html", read="part", used_for="Chapter 8 on multilevel models: intraclass correlation and shrinkage.", registry=X)
p.source("S8", "data", True, ["Instituto Nacional de Estadística", "Ministerio de Sanidad"], 2025, "Encuesta de Salud de España 2023 (ESdE 2023): Metodología", "Instituto Nacional de Estadística", url="https://ine.es/metodologia/t15/esde23_meto.pdf", read="part", used_for="Data of the practice: sample, fieldwork and interviews.", registry=PP)
p.source("S9", "software", False, ["Pinheiro J", "Bates D", "R Core Team"], 2023, "nlme: Linear and Nonlinear Mixed Effects Models. R package version 3.1-164", "CRAN", url="https://cran.r-project.org/package=nlme", read="part", used_for="The function lme() of the practice.", registry=PP)
p.source("S10", "software", False, ["Bulut H"], 2026, "MAIHDA: Multilevel Analysis of Individual Heterogeneity and Discriminatory Accuracy. R package version 0.3.1", "CRAN", url="https://github.com/hdbt/MAIHDA", read="part", used_for="A finished R package for the approach, also for yes/no outcomes.", registry=PP)
p.source("S11", "software", False, ["Gonzalo Almorox E"], 2026, "enseResp: Information on the Spanish Health Survey", "GitHub", url="https://github.com/ropenspain/enseresp", read="part", used_for="R package with the public files of the survey, from which the data file was made.", registry=PP)
p.source("S12", "methods", False, ["Lizotte DJ", "Mahendran M", "Churchill SM", "Bauer GR"], 2020, "Math versus meaning in MAIHDA: A commentary on multilevel statistical models for quantitative intersectionality", "Social Science & Medicine", 245, None, "112500", "10.1016/j.socscimed.2019.112500", "https://doi.org/10.1016/j.socscimed.2019.112500", open=False, read="not_read", used_for="Further reading: a critical commentary on what the coefficients of the second model mean.", registry=X)

p.claim("C1", "fact", "Five Black women sued General Motors. The company had hired no Black women before 1964, and all Black women hired after 1970 lost their jobs in a layoff by seniority. The court pointed out that the company had hired women, who were white, and saw no discrimination by sex. It suggested joining the race claim with another lawsuit, and did not accept a combined claim.", [("S6", "pp. 141-142")])
p.claim("C2", "position", "Evans and colleagues treat strata as contexts, or positions within crossing hierarchies, and not as properties of individuals that act on their own.", [("S1", "section 2.2, Constructing the strata ID")])
p.claim("C3", "fact", "The choice of the positions should rest on theory and earlier research, and on practical points: what was measured, how well, and how the sample is spread over the strata.", [("S1", "section 2.2, Constructing the strata ID")])
p.claim("C4", "interpretation", "Interactions on a multiplicative scale are less relevant for the impact on public health and for causation than those on an additive scale.", [("S4", "Introduction, paragraph on methods of analysis")])
p.claim("C5", "definition", "The variance partition coefficient is the share of the whole variance that lies between the strata. It is also the correlation between two people from the same stratum.", [("S1", "section 2.4, Between-stratum variance and the Variance Partition Coefficient"), ("S7", "section 8.6.2, under the name intraclass correlation")])
p.claim("C6", "definition", "The proportional change in variance is the fall of the variance between strata from the first to the second model, divided by the variance in the first model. The rest up to 100 per cent is the part that the additive effects do not explain.", [("S1", "section 2.4, The between-stratum variance attributable to interaction effects")])
p.claim("C7", "interpretation", "Shrinkage protects against false-positive results. It can also hide true interactions if strata are small.", [("S1", "section 4.2, What if inequities are mostly additive?"), ("S5", "Shrinkage and the Risk of Dilution")])
p.claim("C8", "interpretation", "VPC and PCV summarise all strata together. If all strata but one follow the additive effects, the exception is hidden in these measures and shows only when single strata are examined.", [("S1", "section 4.2, What if inequities are mostly additive?")])
p.claim("C9", "position", "Evans and colleagues write that an outcome without interactions does not disprove intersectionality, because the framework is about experiences within systems of oppression and not about interactions in one outcome.", [("S1", "sections 1 and 4.2")])
p.claim("C10", "number", "The same data can give another PCV on another scale. For daily smoking in the survey of the practice, it is 64 per cent on the scale of shares and 77 per cent on the scale of log odds.", [("S8", "public file of the survey of 2023")], "computed", "Linear models with lme() of the R package nlme, and logistic models with glmer() of the R package lme4, for the same 16,170 people and 48 strata. Variances between strata: 83.6 and 30.1 (linear), 0.343 and 0.079 (logistic).")
p.claim("C11", "position", "Evans and colleagues name as advantages over regression with products: every stratum gets a prediction of its interaction, the choice of the reference group matters less, and the number of coefficients grows slowly.", [("S1", "section 2.4, An improved way to quantify interactions")])
p.claim("C12", "position", "Mahendran and colleagues found that MAIHDA, random forests and conditional trees gave more accurate averages in small samples. In large samples, all methods but one performed similarly, a simple cross-classification included.", [("S3", "Abstract, and Discussion with Table 5")])
p.claim("C13", "fact", "The German survey was done by telephone from September to December 2017. The analysis holds 2,253 adults without known diabetes.", [("S2", "Methods, Study design and sample")])
p.claim("C14", "fact", "The German Diabetes Risk Score goes from 0 to 122 points and predicts the risk of type 2 diabetes within five years. Less than 46 points stand for a risk below 2 per cent, more than 63 points for one above 10 per cent. Its parts are age, waist, height, high blood pressure, smoking, physical activity, coffee, whole grain, meat and diabetes in the family.", [("S2", "Methods, Outcome")])
p.claim("C15", "number", "The twelve strata hold between 23 people (men with low education and a history of migration) and 494 people (women with middle education and no history of migration).", [("S2", "Table 2")])
p.claim("C16", "number", "The predicted scores of the first model range from 29.97 points for women with high education and a history of migration to 52.73 points for men with low education and no history of migration.", [("S2", "Table 2")])
p.claim("C17", "number", "The variance between strata is 43.79 in the first and 8.57 in the second model, the variance within strata 269.00 and 269.09. The article gives a VPC of 14.00 and 3.09 per cent for the two models, and a PCV of 77.95 per cent. From the published variances, the PCV is 80.4 per cent. The published number is the fall of the VPC in relation to the first VPC.", [("S2", "Table 3")], "computed", "VPC: 43.79 / (43.79 + 269.00) = 0.140. PCV: (43.79 - 8.57) / 43.79 = 0.804. Fall of the VPC: 8.57 / (8.57 + 269.09) = 0.030865 and 43.79 / (43.79 + 269.00) = 0.139998, so 1 - 0.030865 / 0.139998 = 0.7795, the published value.")
p.claim("C18", "number", "In the second model, men have 4.18 points more than women, people with low education 10.89 points more than those with high education, and people with a history of migration 5.83 points less than others. The intervals of all twelve distances from the sums contain zero.", [("S2", "Table 3, and Results, Fig. 2")])
p.claim("C19", "fact", "People with a history of migration are younger on average, in the sample and in Germany. When age was added to the models, the coefficient of a history of migration no longer differed from zero.", [("S2", "Results, sensitivity analysis, and Discussion")])
p.claim("C20", "number", "The 95 per cent interval of the variance between strata is 13.79 to 94.59 in the first and 0.25 to 28.60 in the second model. The authors say that the strata may have been too small to find interactions.", [("S2", "Table 3, and Discussion")])
p.claim("C21", "number", "The published intervals of the twelve averages reach between 12.5 and 13.8 points to each side, whether a stratum has 23 or 494 people.", [("S2", "Table 2")], "computed", "Half of the distance between the limits for each of the twelve rows. For comparison: 1.96 times the square root of 43.79 is 12.97, and 1.96 times the square root of 269 / 401 is 1.6.")
p.claim("C22", "fact", "The Spanish health survey of 2023 drew census sections, dwellings and one adult per household at random. Fieldwork went from September 2023 to August 2024.", [("S8", "pp. 8, 9 and 11")])
p.claim("C23", "interpretation", "Merlo and colleagues write that intersectional effects appear small in most MAIHDA studies if they are reduced to interactions.", [("S5", "Intersectionality Beyond Interaction")])
p.claim("C25", "number", "Most multilevel studies of people in neighbourhoods, schools or workplaces find a VPC below 5 per cent, and values above 10 per cent are rare.", [("S1", "section 3.1, Presenting and interpreting tables of results")])
p.claim("C26", "fact", "In Germany and worldwide, more men than women have diabetes, most of it type 2. Low socioeconomic status goes along with a higher risk of it.", [("S2", "Background")])
p.claim("C27", "number", "In the survey of 2023, 12,705 of the 33,782 households in dwellings that could be surveyed did not take part, or 37.6 per cent.", [("S8", "Evaluation of non-response, Table 2.2, https://ine.es/metodologia/t15/esde23_falta_res.pdf")])
p.claim("C24", "fact", "The authors of the German study describe a VPC of 14 per cent as rather high in comparison with other MAIHDA studies on health outcomes.", [("S2", "Discussion, second paragraph")])

p.choice("Q1", "core", "G1", "A study crosses sex (2), five age groups, three income groups and four regions. How many strata does it have, and what is the first thing to look at?",
  [("14 strata, and then the average of each stratum", False, "This adds the categories. Crossing multiplies them."),
   ("120 strata, and then the number of people in each", True, "Yes. 2 × 5 × 3 × 4 = 120, and many of them may be small or empty."),
   ("120 strata, and then the p value of each of them", False, "The number is right. A p value for each stratum is no first step."),
   ("60 strata, and then the difference between the sexes", False, "One position is missing in the product.")],
  ["Every category of one position meets every category of the others."],
  "The number of strata grows by multiplication, and the sample does not grow with it.",
  "explainer#strata", ["C3"])
p.number("Q2", "core", "G1", "The variance between the strata is 12 in the first model, the variance within strata 68. What is the VPC in per cent?", 15, 0.05, 0,
  [(18, "This divides by the variance within only. Divide by the sum of both."),
   (85, "This is the share within the strata."),
   (30, "This uses the square roots of both variances. The share is made of the variances themselves.")],
  ["Which part of the whole variance lies between the strata?"],
  "12 ÷ (12 + 68) = 0.15, or 15 per cent.",
  "explainer#models", ["C5"], unit="per cent")
p.number("Q3", "core", "G2", "Four groups are asked about bad sleep: men with high income 12 per cent, men with low income 21 per cent, women with high income 17 per cent, women with low income 24 per cent. How many points does the last group lie above (+) or below (−) the sum of its positions?", -2, 0.05, 0,
  [(2, "The size is right. The group has less than its sum, so the sign is minus."),
   (12, "This is the distance from men with high income. Compare with the sum."),
   (26, "This is the sum. Compare the observed share with it."),
   (-14, "You have added the two shares of 21 and 17. Start from 12 and add the two differences.")],
  ["What would women with low income have if both differences simply added up?", "Start at 12 and add 9 for low income and 5 for being a woman."],
  "Sum: 12 + 9 + 5 = 26 per cent. Observed: 24. The group lies 2 points below its sum. Even so, it has the worst sleep of all four.",
  "explainer#sum", ["C6"], unit="points")
p.choice("Q4", "core", "G2", "In a MAIHDA on asthma, the PCV is 92 per cent. Which sentence is right?",
  [("The positions add up to 92 per cent of all cases of asthma.", False, "The PCV refers to the variance between strata, and not to cases."),
   ("92 per cent of the whole variation in asthma lies between the strata.", False, "This would be the VPC."),
   ("The differences between strata mostly follow the sums.", True, "Yes. 8 per cent of the variance between strata is left in the second model."),
   ("There is hardly any social inequality in asthma in this country.", False, "Sums of several disadvantages can be large.")],
  ["What is compared: people, cases, or the variance between strata in two models?"],
  "The PCV compares the variance between strata before and after the positions enter the model.",
  "explainer#models", ["C6"])
p.text("Q5", "core", "G2", "A study finds a PCV of 97 per cent. A minister says: \"So there is no intersectional problem. We can cancel the programme for single mothers with low income.\" Answer in three or four sentences. What does the PCV say about the size of the gap, and what about this one group? What should decide about the programme?",
  [(2, "Says that a high PCV means that the differences follow the sums, and that the sum of several disadvantages can be large."),
   (1, "Says that a single stratum can be an exception although the PCV is high, or that small strata hide exceptions."),
   (1, "Says that need or the level of the outcome in the group decides about a programme, and not whether something is left beyond the sum.")],
  "A PCV of 97 per cent says that the differences between the groups follow the sums of their positions. It does not say that they are small. Single mothers with low income may carry the points of three disadvantages at once and have the worst outcome of all. The number also describes all groups together, so this group could even be an exception. Whether a programme is needed depends on how these women are doing, and not on whether their burden is more than a sum.",
  ["What does the PCV say about the size of the gap?"],
  "Additive disadvantages are disadvantages.",
  "explainer#reading", ["C8", "C9"])
p.number("Q6", "core", "G3", "In the second model, the variance between strata is 9 and the variance within strata 324. A stratum with 12 people has an average of 60 points. The sum of its positions is 40. Where does the model put the stratum?", 45, 0.05, 0,
  [(60, "This is the observed average. With 12 people, much of the distance is chance."),
   (41, "This uses the variance within as if there were one person. Divide it by 12 first."),
   (55, "This keeps the share of chance. The other share is kept."),
   (5, "This is the distance from the sum. Add it to the sum.")],
  ["How large is the variance of an average of 12 people?", "Chance: 324 ÷ 12 = 27. The weight is 9 ÷ (9 + 27)."],
  "Weight: 9 ÷ 36 = 0.25. Of the distance of 20 points, 5 are kept. Estimate: 40 + 5 = 45.",
  "explainer#small", ["C7"], unit="points")
p.choice("Q7", "core", "G3", "A stratum with 15 people has the worst average of all. In the first model, it is estimated at 58 points, in the second one at 47. Why do the two estimates differ?",
  [("The second model uses only the 15 people of the stratum, the first one uses everybody.", False, "Both models use all people. The second one uses even more of what they tell."),
   ("One pulls towards the average of all, the other towards the sum.", True, "Yes. The second model pulls towards the sum of the positions. The weights differ as well."),
   ("The first model leaves out small strata, and the second one keeps them.", False, "Both keep all strata."),
   ("The second model corrects a mistake in the answers of the 15 people.", False, "It leaves the answers as they are, and changes the guess for the stratum.")],
  ["What does each model know about the stratum besides its own 15 people?"],
  "The second model knows which positions meet in the stratum and what goes along with them elsewhere.",
  "explainer#small", ["C7"])
p.choice("Q8", "core", "G3", "For young women with low income (14 people), the distance from the sum is +6 points (−3 to +15). What should the report say?",
  [("In this stratum, the three positions simply add up, as the interval with zero shows.", False, "The interval also contains 15 points above the sum."),
   ("The three positions strengthen each other in this stratum.", False, "The interval contains zero and negative values."),
   ("The stratum should be left out, because it is too small.", False, "It can stay. Its interval says how little is known."),
   ("The data fit a pure sum, and also a large extra part.", True, "Yes. With 14 people, the question stays open.")],
  ["Which values does the interval contain?"],
  "A wide interval is a result, too: it names the group about which more should be asked.",
  "explainer#small", ["C7"])
p.text("Q9", "core", "G4", "A study crosses sex, education and migration, but not age. People with a history of migration turn out to have less heart disease than others. Name one explanation that has nothing to do with migration itself, and say what the authors could do.",
  [(2, "Says that people with a history of migration may be younger on average, and heart disease rises with age."),
   (1, "Suggests to add age as a further position, to compare people of the same age, or to standardise.")],
  "People with a history of migration may be younger than others in the country. Heart disease becomes much more frequent with age, so a younger group has less of it, whatever its living conditions are. The authors could cross age as a further position, or compare people of the same age in another way. If the difference disappears then, the first result described the age of the groups.",
  ["In what else could the groups differ that goes along with heart disease?"],
  "Strata differ in more than the positions that define them. Age is the first candidate for nearly every disease.",
  "explainer#strata", ["C19"])
p.choice("Q10", "core", "G4", "Two teams analyse the same survey. Team A finds a PCV of 70 per cent, team B one of 88 per cent. Both have calculated correctly. What is the most likely reason?",
  [("One of the teams has used a sample from another year.", False, "Both use the same survey."),
   ("The PCV changes at random each time a model is fitted.", False, "The same model on the same data gives the same number."),
   ("One team has treated more people as disadvantaged than the other.", False, "The model does not need to know who is disadvantaged."),
   ("They have crossed other positions or worked on another scale.", True, "Yes. The PCV belongs to the strata and to the scale of the outcome.")],
  ["Which choices are made before the model is fitted?"],
  "Both numbers can be right. A report has to name the positions, their categories and the scale.",
  "explainer#reading", ["C10"])
p.choice("Q11", "core", "G4", "A register holds 6 million people, and the smallest of 40 strata has 9,000 people. The question is only: how high is the average in each stratum? What do you suggest?",
  [("Only MAIHDA, because all other methods give wrong averages", False, "With so many people, nearly all methods agree."),
   ("Only a regression with all products and a reference group", False, "It gives the same averages in a less readable way."),
   ("A plain table of averages with their intervals", True, "Yes. Nothing has to be pulled if every stratum is large."),
   ("No analysis, because 40 strata are too many for a register", False, "Forty averages are easy to calculate and to show.")],
  ["What is the strength of shrinkage, and is it needed here?"],
  "The model shows its strength with many small strata. If the split into sum and rest is the question, it is useful in a register as well.",
  "explainer#alternatives", ["C12"])

p.number("Q12", "refresh", "G2", "The variance between strata is 50 in the first model and 4 in the second one. What is the PCV in per cent?", 92, 0.05, 0,
  [(8, "This is what is left. The PCV is the part that has disappeared."),
   (1150, "This divides by the variance of the second model. Divide by the first one.")],
  ["Which part of 50 has disappeared?"],
  "(50 − 4) ÷ 50 = 0.92.",
  "explainer#models", ["C6"], unit="per cent")
p.choice("Q13", "refresh", "G1", "What does a small VPC, for example 2 per cent, say about the strata?",
  [("The averages of all strata are nearly equal, so a table is not needed.", False, "Averages can differ clearly although the share is small."),
   ("The strata are too small to be analysed.", False, "The size of the strata is another matter."),
   ("The stratum of a person says little about this one person.", True, "Yes. Most of the variation lies among people of the same stratum."),
   ("The positions do not add up in this study.", False, "This is what the PCV is about.")],
  ["Is the share about groups or about guessing the value of one person?"],
  "A small share and clear differences between averages often occur together.",
  "explainer#models", ["C5"])
p.choice("Q14", "refresh", "G3", "In the second model of a MAIHDA, where is a stratum with very few people pulled to?",
  [("To the average of all people in the study", False, "This is the pull of the first model, apart from the weights."),
   ("To the average of the largest stratum", False, "No single stratum serves as the norm."),
   ("To zero, because it counts as missing", False, "It stays in the analysis."),
   ("To the sum of its own positions", True, "Yes. The model knows the positions from the other strata.")],
  ["What does the second model predict for a stratum that nobody belongs to?"],
  "The fewer people, the closer the estimate lies to the sum.",
  "explainer#small", ["C7"])
p.text("Q15", "refresh", "G4", "Name two things that a high PCV does not say.",
  [(1, "Names one point, for example that the inequality is small."),
   (1, "Names a second point, for example that no stratum is an exception, that intersectionality is refuted, or that the number would be the same with other positions or on another scale.")],
  "It does not say that the differences between the groups are small, because sums can be large. And it does not say that every group lies on its sum, because it is one number for all of them. It also says nothing against the idea of intersectionality, and it would change with other positions or another scale.",
  ["Think of the size of the gap, of single strata, of the theory and of the choices of the study."],
  "The PCV answers one narrow question: how much of the variance between these strata follows the sums on this scale.",
  "explainer#reading", ["C8", "C9"])
p.choice("Q16", "refresh", "G2", "Women in manual work have back pain 8 points more often than the sum of both positions predicts. What is this called?",
  [("An additive pattern on both scales", False, "Additive means that the group lies on its sum."),
   ("A share between strata", False, "This is a number about all strata."),
   ("An interaction, or an extra part", True, "Yes. Something belongs to the combination itself, here on the scale of differences."),
   ("A pull towards the average", False, "The pull is what the model does with small strata.")],
  ["Is the group on its sum or away from it?"],
  "On the scale of ratios, the extra part would have another size.",
  "explainer#sum", ["C4"])

c = p.check
p.task("exercise", "The same for exercise", "G1",
  ["What stands on the right side of a model that holds only an overall average, and what in the second model of the guided part?",
   "The first blank is sitting ~ 1. The second one has the four positions, joined with +. For the numbers, look at the two lines in which the guided part calculates vpc and pcv.",
   "VPC: b1 divided by the sum of b1 and sigma(first_e)^2. PCV: the fall from b1 to b2, divided by b1. Multiply both by 100."],
  [c("VPC in per cent", "vpc_e", "a number `vpc_e` in per cent", 6.6297947, 0.01, [(0.066298, "This is a share. Multiply it by 100."), (7.100546, "This divides by the variance within only. Divide by the sum of both."), (5.282, "This is smoking. Use sitting as the outcome.")]),
   c("PCV in per cent", "pcv_e", "a number `pcv_e` in per cent", 93.4747158, 0.02, [(0.934747, "This is a share. Multiply it by 100."), (6.525284, "This is what is left. The PCV is the part that has disappeared."), (64.0029, "This is smoking. Use sitting as the outcome.")])],
  "The strata differ in exercise about as much as in smoking (6.6 against 5.3 per cent of the variation). But here, 93 per cent of the differences follow the sums. So a sentence such as \"social positions add up in Spain\" would be too general: it holds for exercise, and much less for smoking. The answer belongs to the outcome.",
  ["C5", "C6"])
p.task("smallest", "The smallest stratum by hand", "G3",
  ["Where does each model pull the stratum to?",
   "Each weight is the variance between strata divided by itself plus the variance within divided by n, with the variances of the same model. The first estimate starts from average, the second from sum_s.",
   "Estimate: starting point plus weight times (observed minus starting point). The margin is 1.96 times the square root of between_2 times (1 minus the second weight)."],
  [c("Estimate of model 1", "by_1", "a number `by_1`", 21.6026028, 0.01, [(23.8095238, "This is the observed share."), (19.271170, "This uses the variance within as if there were one person. Divide it by n."), (20.438919, "This uses the variances of the second model.")]),
   c("Estimate of model 2", "by_2", "a number `by_2`", 14.3540642, 0.01, [(17.618575, "This uses the variances of the first model."), (3.986005, "This is the distance from the sum. Add the sum."), (10.632619, "This uses the variance within as if there were one person. Divide it by n."), (20.438919, "The second model pulls towards sum_s, and not towards the average.")]),
   c("Margin of the distance", "margin_s", "a number `margin_s`", 9.015891, 0.01, [(5.853882, "Use 1 minus the weight below the root."), (4.599944, "This is the standard deviation. Multiply it by 1.96."), (81.28629, "Take the square root of the product before you multiply by 1.96.")])],
  "The first model says 21.6 per cent, the second one 14.4. Observed were 23.8 per cent, or 5 of 21 men. The second estimate is lower because men over 64 and people born abroad smoke less in all other strata. It is the better guess if you want to know what to expect of further men of this stratum. The distance from the sum is 4.0 points with a margin of 9.0, so the interval goes from −5 to 13. An honest report shows the estimate together with this interval, and says that 21 people were asked.",
  ["C7"])
p.task("pair", "Age and education together", "G4",
  ["Which two columns of by_age does a gap between low and high education need?",
   "The blank in the model is the product with a colon that the text names. For the PCV, compare the variance between strata of model_pair with between_1. A gap is low - high in one row of by_age. The row that you need is the product of the oldest age group and low education.",
   "pcv_pair has the same form as in the guided part: 100 * (between_1 - getVarCov(model_pair)[1, 1]) / between_1. Copy the name of the row from the printed table, in quotation marks."],
  [c("PCV with the pair", "pcv_pair", "a number `pcv_pair` in per cent", 73.845069, 0.03, [(0.738451, "This is a share. Multiply it by 100."), (26.154931, "This is what is left. The PCV is the part that has disappeared."), (27.342, "This compares with the second model. Compare with the first one."), (64.0029, "This is the model without the pair.")]),
   c("Gap among the youngest", "gap_young", "a number `gap_young` in points", 21.265825, 0.01, [(-21.265825, "The gap is low minus high."), (10.802469, "This is low minus medium.")]),
   c("Gap among the oldest", "gap_old", "a number `gap_old` in points", -1.177986, 0.01, [(1.177986, "The gap is low minus high, so it is negative here."), (-3.758651, "This is low minus medium.")]),
   c("Upper limit of the change", "change[[\"upper\"]]", "a row `change` of intervals()", -9.007444, 0.02, [(-31.823842, "This is the lower limit."), (-1.498330, "This is the age group from 55 to 64."), (4.170813, "This is medium education.")])],
  "With the pair of age and education, the PCV rises from 64 to 74 per cent. Among people under 40, those with low education smoke 21 points more often than those with high education. Among the oldest, the gap has vanished (−1 point). In the model, the two gaps differ by 20 points, with an interval from 9 to 32, so chance alone is no good explanation. \"The gap by education\" in smoking does not exist in this country. It has another size in each age group. The MAIHDA had shown where to look. The other 26 per cent belong to further combinations.",
  ["C6", "C8"])
p.task("without-age", "A study without age", "G4",
  ["Which grouping variable belongs after the bar, and which position has to leave the second model?",
   "Fit two models as in the guided part, with stratum_3 after the bar. The second one holds sex, education and born. Then calculate both numbers from their variances.",
   "The variances come from getVarCov() and sigma() of the two new models. The formulas are the ones of the guided part."],
  [c("VPC without age", "vpc_3", "a number `vpc_3` in per cent", 2.3863754, 0.01, [(0.0238638, "This is a share. Multiply it by 100."), (5.282365, "This is the study with age.")]),
   c("PCV without age", "pcv_3", "a number `pcv_3` in per cent", 75.9706554, 0.03, [(0.759707, "This is a share. Multiply it by 100."), (24.029345, "This is what is left."), (64.0029, "This is the study with age.")])],
  "Without age, the VPC falls from 5.3 to 2.4 per cent, and the PCV rises from 64 to 76 per cent. A reader of this study would think that the strata differ little and that their positions mostly add up. The most important exception, the turn of the gap by education between generations, would be invisible, because young and old are mixed in each stratum. The choice of the positions comes before every number.",
  ["C3", "C10"])
for x in p.C: x["checked"] = "2027-01-02" if x["id"] in ("C10", "C17", "C25", "C26", "C27") else "2026-12-30"
p.write(["data.table", "nlme"])
def save(n, d): open(D + "/" + n, "w").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
save("practice/data.json", {"files": [
 {"file": "data/adults.csv", "title": "Spanish health survey 2023, adults aged 25 to 79 with sex, age group, education, place of birth, smoking and exercise", "source": "S8", "licence": "Reuse allowed if source and date are named and nothing is distorted (legal notice of the Ministry of Health, Spain). Source: INE, Ministerio de Sanidad, ESdE 2023, from the R package enseResp (changed 3 June 2026), copied 29 December 2026, a selection. The ministry does not support this use.", "retrieved": "2026-12-29", "rows": 16170,
  "preparation": "Taken from the public files of the ESdE 2023 in the R package enseResp. Rows: adults aged 25 to 79 (17,296) who answered for themselves (minus 270) and gave smoking (minus 84) and education (minus 772). age_group cuts the age in years. education: low = up to lower secondary, medium = upper secondary, high = higher vocational or university. smoker is 1 for people who smoke every day. inactive is 1 for the answer that leisure time holds no exercise. The rows are sorted, so their order says nothing.",
  "variables": [{"name": "sex", "description": "female or male"}, {"name": "age_group", "description": "25-39, 40-54, 55-64 or 65-79 years"}, {"name": "education", "description": "low, medium or high"}, {"name": "born", "description": "Spain or abroad"}, {"name": "smoker", "description": "1 if the person smokes every day, 0 if not"}, {"name": "inactive", "description": "1 if the person does no exercise in leisure time, 0 if not"}]}]})
save("package.json", {"format": "primer-package", "format_version": 5, "id": "intersectional-multilevel-models", "version": "1.0.0", "title": "Intersectional inequality (MAIHDA)", "subtitle": "How much groups differ that cross several social positions, whether the positions add up, and what is left beyond the sum", "field": "Social epidemiology", "language": "en-GB", "created": "2026-12-30",
"learner": {"note": "Knows the ideas of a multilevel model and has met the word intersectionality, and wants to read and run an analysis that crosses several social positions."},
"minutes": {"explainer": 30, "toy": 18, "case": 14, "quiz": 28, "practice": 55},
"goals": [{"id": "G1", "text": "Build strata from social positions, and read how much of the variation lies between them (VPC)."}, {"id": "G2", "text": "Split the differences between strata into the sum of the positions and the rest (PCV), and say what each part means."}, {"id": "G3", "text": "Calculate the estimate of a small stratum and its distance from the sum with an interval."}, {"id": "G4", "text": "Judge a study with crossed positions: choice of positions, small strata, scale, and what the numbers leave open."}],
"prerequisites": [{"term": "Multilevel model", "explanation": "A regression in which each group has a level of its own. The levels are seen as draws from a distribution, and their variance is estimated."}, {"term": "Shrinkage", "explanation": "The estimate for a group lies between its observed average and what the model expects. The fewer people a group has, the more it is pulled."}, {"term": "Percentage points", "explanation": "The unit for differences between shares. From 10 to 18 per cent is a rise of 8 points."}, {"term": "95 per cent interval", "explanation": "A range that shows how much an estimate from a sample can differ by chance."}],
"scope": {"includes": ["Strata from crossed social positions", "The empty model and the share between strata", "The model with positions, and the part that follows their sums", "Estimates and intervals for single strata", "What additive results do and do not say"], "excludes": [{"topic": "Logistic models step by step", "reason": "The two models are the same, on the scale of log odds. The R package MAIHDA does this for yes/no outcomes."}, {"topic": "Discriminatory accuracy with the area under the curve", "reason": "It answers how well strata sort single people. The primer on clinical prediction modelling explains this measure."}, {"topic": "The history of intersectionality as a theory", "reason": "The primer takes its question from there. The works of Crenshaw, Collins and others deserve to be read themselves."}, {"topic": "Causes of the differences", "reason": "Strata describe. Which conditions make groups ill is asked in the sections on unequal harm and on causes."}]},
"follow_ups": [{"title": "Unequal exposure and unequal vulnerability", "why": "Asks whether groups meet a risk more often, or are harmed more by the same risk.", "relation": "next_step"}, {"title": "The smoking epidemic and its gradient", "why": "Shows why the gap in smoking by education differs from generation to generation.", "relation": "next_step"}, {"title": "Migration background and what replaces it", "why": "Asks what the place of birth of a person or of the parents stands for.", "relation": "next_step"}, {"title": "Absolute and relative inequality", "why": "Shows on which scale a sum is a sum.", "relation": "background"}],
"open_points": ["The article of Crenshaw (1989) was read through a tool that returns paraphrases, from a scanned copy. The facts of the case were asked for with page numbers.", "The commentary by Lizotte and colleagues (2020) is not open and was not read. It is named as further reading and supports no statement.", "The published proportional change in variance of the German study (77.95) is the fall of the VPC. From the published variances and the formula of the article, it is 80.4. The authors were not asked.", "The reading of the odd intervals in the German study is a calculation by the author of the primer.", "The practice uses linear models for shares, so that sums are sums of percentage points. A few sums lie near or below zero."]})
open(D + "/sheet.md", "w").write('''## Question

How much does an outcome differ between groups that cross several social positions, and do the positions simply add up?

## You need

Rows of people with an outcome on the scale on which sums make sense, and two to five positions as categories. At least ten strata, better several dozen.

## You get

[The VPC]{C5}: share of the variation between strata. [The PCV]{C6}: part of the differences that follows the sums. For each stratum, its distance from the sum with an interval.

## Another method

A table of averages, if all strata are large. [Fixed products in a regression](primer:fixed-effects-regression), if one combination is the question. [Slope and relative index](primer:slope-and-relative-index-of-inequality), if the groups have one order.

## Formula

$$\\text{VPC} = \\frac{\\tau_1^2}{\\tau_1^2 + \\sigma^2} \\qquad \\text{PCV} = \\frac{\\tau_1^2 - \\tau_2^2}{\\tau_1^2} \\qquad \\hat u_j = w_j(\\bar y_j - s_j)$$

$\\tau_1^2$, $\\tau_2^2$ are the variances between strata in both models, $s_j$ is the sum of the positions, $w_j$ the weight of the observed average.

## In R

```r
# dt: rows of people with outcome, sex, education, age_group (categories)
library(data.table)
library(nlme)
positions <- c("sex", "education", "age_group")
stopifnot(!anyNA(dt[, c("outcome", positions), with = FALSE]))
dt[, stratum := .GRP, keyby = positions]
# Model 1: levels of the strata only. Model 2: with the positions
m1 <- lme(outcome ~ 1, random = ~1 | stratum, data = dt)
m2 <- lme(reformulate(positions, "outcome"), random = ~1 | stratum,
  data = dt)
b1 <- getVarCov(m1)[1, 1]
b2 <- getVarCov(m2)[1, 1]
vpc <- 100 * b1 / (b1 + sigma(m1)^2)
pcv <- 100 * (b1 - b2) / b1
# Each stratum: sum of its positions, distance from it, margin of interval
strata <- dt[, .(n = .N, observed = mean(outcome)),
  keyby = c("stratum", positions)]
strata[, sum := predict(m2, newdata = strata, level = 0)]
strata[, weight := b2 / (b2 + sigma(m2)^2 / n)]
strata[, distance := weight * (observed - sum)]
strata[, margin := 1.96 * sqrt(b2 * (1 - weight))]
strata[order(-distance)]
```

## Reading the result

"The [k] strata held [x] per cent of the variation. [y] per cent of the differences between them followed the sums of their positions. [Stratum] lay *d* points above its sum (interval)."

## Typical mistakes

- A high PCV is read as little inequality. Sums can be large.
- [A single exception hides behind a high PCV.]{C8} List the strata.
- [Small strata without a clear distance are reported as "no interaction".]{C7}
- Age is missing among the positions, although the groups differ in age.

## In a paper

We crossed [positions] into [k] strata ([n] to [N] people) and fitted two linear multilevel models (MAIHDA, R package nlme). The first had a random intercept for strata, the second also the positions as additive fixed effects. We report the variance partition coefficient, the proportional change in variance, and the distance of each stratum from the additive prediction with 95 per cent intervals.

## References

S1 S3 S4 S5
''')
open(D + "/tutor.md", "w").write('''## Misunderstandings

- **"Additive means harmless."** Ask for the sum of the points of the three positions in the toy example: 16 points without any extra part.
- **"A PCV of 90 per cent means that 90 per cent of the people ..."** It is about the variance between strata. Ask what the 40 and the 10 in the example stand for.
- **"No interaction, so intersectionality is wrong."** The theory is about conditions of life and power {C9}. A model tests one outcome on one scale. Ask which conditions two women of the same stratum might share that no survey has asked for.
- **"The model invents values for small groups."** It borrows from people with the same positions. Ask what the learner would guess for a stratum that nobody belongs to.
- **"The distance from the sum is the effect of being in the group."** It describes. Nothing was assigned, and strata differ in much more than their name. Ask in what else young men with low education differ from others.
- **"The coefficient of low education is the gap by education."** It is an average over the strata. In the practice, the gap is 21 points among the youngest and gone among the oldest. Ask for whom the 10 points of the second model are right.
- **"More positions are always better."** Each further one multiplies the strata and thins them out. Ask how many people a stratum holds if ten regions join the practice.

## Other explanations

- **Recipe and dish.** Knowing the taste of tomatoes and of basil, you can guess the taste of both together. Sometimes the dish is more than that. The sum is the guess, and the distance is the surprise.
- **Two maps on top of each other.** One shows where it rains, one where it is windy. Storm damage may follow both maps, or happen only where both meet.
- **Travel by train.** Two delays of ten minutes make twenty. If the first one lets you miss the last connection, they make a night at the station. This is more than the sum.

## Toy example

The state holds three values. `people` is the number of people asked in group X, `mean` their observed average, `spread` the typical distance of the groups from their sums. Fixed: start 20, points 3 (woman), 5 (low education), 8 (low income), standard deviation within groups 20, sum of X 36, average of all sums 28.

Experiments: 1. The smallest group: 200 to 10 people, the estimate of X falls from 50.2 to 40.6, the margin grows from 2.6 to 6.6. 2. One exception: `spread` from 4 to 2, the PCV rises from 60 to 86 per cent, X keeps 10.7 points above its sum. 3. Everything adds up: observed 36, `spread` from 4 to 0, PCV 100 per cent, the gap stays at 16 points.

Challenges, with a solution each: 5 people, average 54, `spread` 10 (distance 10.0, margin 13.1). `spread` 9 (PCV 23). 400 people, average 15, `spread` 8 (X at 15.3, below the 20 points of the group with none).

The bars show variances, so their unit is points squared. The bar of the second model shows what is left.

## Real-world example

Its three critical points come from the author of the primer. So does the reason for the PCV of 78 per cent: the article compares the shares of 14.00 and 3.09 per cent in place of the variances {C17}. The first one is also discussed in the article {C19}. The calculation of the odd intervals {C21} is worth doing step by step: half of the width, then 1.96 times the square root of 43.79, then the standard error with 401 people. If a learner says that the study is worthless, point to what it does well: a clear question, both variances published, small strata named as a limit.

The article speaks of sex/gender and of a history of migration. The primer uses its categories.

## Quiz

- **Q3:** the group with the worst sleep lies below its sum. Learners often expect the opposite.
- **Q5:** the point is that need decides about a programme. Any wording is fine.
- **Q6:** 40.5 means that the 12 people were forgotten.
- **Q8:** the most frequent wrong answer is "they simply add up". Ask for the upper end of the interval.
- **Q9:** it must be named that the groups differ in age and that the disease goes along with age.
- **Q11:** large strata need no pull. MAIHDA would not be wrong, only unnecessary for this question.

## R practice

- **Strata:** 48, from 21 to 1,322 people, median 211.
- **Model 1:** 83.6 between, 1,498 within, VPC 5.3 per cent (3.5 to 8.0). Highest 46.8 (young men, low education, Spain), lowest 4.7 (young women, high education, abroad).
- **Model 2:** men +6.1, low education +10.1, abroad −7.4, 30.1 between, PCV 64 per cent.
- **Distances:** +13.0 (margin 3.7) for young men with low education born in Spain. −8.2 and −7.6 for older men and women with low education born in Spain. Twelve intervals leave out zero.
- **exercise:** VPC 6.6, PCV 93.5.
- **smallest:** 21.6 in the first, 14.4 in the second model, margin 9.0. Sum 10.4, observed 23.8.
- **pair:** PCV 73.8, gaps 21.3 and −1.2 points, change in the model −20.4 (−31.8 to −9.0). Among older women, the gap has turned round (7.7 against 12.9 per cent).
- **without-age:** 12 strata, VPC 2.4, PCV 76.0.
- **Own data:** the script stops with fewer than ten strata, with a position of one category, or if the outcome is no number. It lists strata with fewer than ten people.

## Limits

The primer covers outcomes on a scale and shares in a linear model. Logistic models and the area under the curve are named only. It describes differences between groups and gives no causes. The numbers on back pain, strain, sleep and all other examples without a source are invented.
''')
if "--record" in sys.argv: exec(open("/home/claude/work/v16/p/mai/record.py").read())
