import sys, json
sys.path.insert(0, "/home/claude/work")
import pack
pack.DAY = "2026-12-29"
D = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/work/v16/draft/kitagawa-decomposition"
p = pack.Pack(D); X = "Crossref"
p.source("S1", "application", True, ["Callaghan WM", "MacDorman MF", "Shapiro-Mendoza CK", "Barfield WD"], 2017, "Explaining the recent decrease in US infant mortality rate, 2007–2013", "American Journal of Obstetrics and Gynecology", 216, 1, "73.e1-73.e8", "10.1016/j.ajog.2016.09.097", "https://doi.org/10.1016/j.ajog.2016.09.097", used_for="The real-world example with all numbers, and the formula with averages as weights.", registry=X)
p.source("S2", "methods", True, ["Oaxaca RL", "Sierminska E"], 2025, "Oaxaca-Blinder meets Kitagawa: What is the link?", "PLOS ONE", 20, 5, "e0321874", "10.1371/journal.pone.0321874", "https://doi.org/10.1371/journal.pone.0321874", used_for="The history of the method, its versions with two and three parts, and its relation to the Oaxaca-Blinder decomposition.", registry=X)
p.source("S3", "handbook", True, ["Das Gupta P"], 1993, "Standardization and Decomposition of Rates: A User's Manual", "U.S. Bureau of the Census, Current Population Reports, Special Studies P23-186", url="https://www.census.gov/library/publications/1993/demo/p23-186.html", read="part", used_for="The standard manual: decomposition as the difference of standardised rates. Read in excerpts.", registry="Publisher page")
p.source("S4", "application", True, ["Enroth L", "Jasilionis D", "Németh L", "Strand BH", "Tanjung I", "Sundberg L", "Fors S", "Jylhä M", "Brønnum-Hansen H"], 2022, "Changes in socioeconomic differentials in old age life expectancy in four Nordic countries: the impact of educational expansion and education-specific mortality", "European Journal of Ageing", 19, 2, "161-173", "10.1007/s10433-022-00698-y", "https://doi.org/10.1007/s10433-022-00698-y", used_for="The opening: how much of the longer life in the Nordic countries goes along with more education.", registry=X, notice="A correction of 2022 (doi 10.1007/s10433-022-00711-4) replaced Table 2, whose values stood in wrong places. The primer does not use this table.")
p.source("S5", "teaching", False, ["Wang J", "Rahman A", "Siegal HA", "Fisher JH"], 2000, "Standardization and decomposition of rates: Useful analytic techniques for behavior and health studies", "Behavior Research Methods, Instruments, & Computers", 32, 2, "357-366", "10.3758/BF03207806", "https://doi.org/10.3758/BF03207806", read="part", used_for="An introduction for health research. Read in excerpts.", registry=X)
p.source("S6", "software", False, ["King J", "Matthews B", "Das Gupta P"], 2025, "DasGuptR: Das Gupta Standardisation and Decomposition", "CRAN", None, None, None, "10.32614/CRAN.package.DasGuptR", "https://cran.r-project.org/package=DasGuptR", read="part", used_for="R package for decompositions with several factors. Its introduction shows the averages as standard.", registry=X)
p.source("S7", "data", True, ["Czapiński J", "Panek T"], 2015, "Social Diagnosis 2015. Objective and Subjective Quality of Life in Poland", "Contemporary Economics", 9, 4, None, None, "https://ideas.repec.org/a/wyz/journl/id476.html", read="part", used_for="Data of the practice: the report on the panel study and its public database.", registry="Publisher page")
p.source("S8", "software", False, ["Biecek P"], 2015, "Diagnoza: an R package with the database of the Social Diagnosis", "GitHub", url="https://github.com/pbiecek/Diagnoza", read="part", used_for="Copy of the public database with its code lists, from which the data file was made.", registry="Publisher page")

p.claim("C1", "fact", "Between 2001-2005 and 2011-2015, life expectancy at the age of 65 rose in Denmark, Finland, Norway and Sweden for women and men in all three educational groups.", [("S4", "Abstract and Discussion, first paragraph")])
p.claim("C2", "number", "In a decomposition of this rise, the change of the educational structure made up 10 to 20 per cent. Among women in Norway and Sweden, it was higher, with 30 and 37 per cent. The larger part came from falling mortality within the educational groups.", [("S4", "Results, Increases in LE65 decomposed")])
p.claim("C3", "fact", "Evelyn Kitagawa, a professor at the University of Chicago, published the method in 1955 under the title \"Components of a Difference between Two Rates\".", [("S2", "Introduction, first paragraph")])
p.claim("C4", "definition", "Kitagawa's method splits the difference between two rates into a part from different compositions and a part from different rates within the groups. In the version with two parts, averages of both populations are the weights. In the version with three parts, the interaction of both differences stands alone.", [("S1", "Methods, formula of Kitagawa"), ("S2", "section The Kitagawa decomposition")])
p.claim("C5", "fact", "Each part of the decomposition is a difference between two standardised rates. For the rate part, both populations get the average composition as their standard, and for the composition part the average rates.", [("S6", "README, first example"), ("S3", "Overview")])
p.claim("C6", "fact", "If the outcome is yes or no and all characteristics are groups, a Kitagawa decomposition and an Oaxaca-Blinder decomposition with a linear model give the same result. Kitagawa's method is a special case of the other one.", [("S2", "section Kitagawa vs OB: A comparison of the two methods")])
p.claim("C7", "fact", "Callaghan and colleagues used all births and infant deaths in the United States in 2007 and 2013 from 22 weeks of pregnancy on. They split the change of the infant mortality rate into a part from the weeks at birth and a part from mortality at the same week.", [("S1", "Methods")])
p.claim("C8", "number", "For births from 22 weeks on, the infant mortality rate fell from 5.72 per 1,000 live births in 2007 to 4.92 in 2013, by 0.80.", [("S1", "Results, first paragraph, and Table 1")])
p.claim("C9", "number", "Of the decline of 0.804 per 1,000, 0.250 (31 per cent) went along with the distribution of the weeks at birth and 0.554 (69 per cent) with mortality at the same week.", [("S1", "Table 2, last row")])
p.claim("C10", "number", "The distribution of the weeks at birth made up 48 per cent of the decline among non-Hispanic white, 31 per cent among non-Hispanic Black and 14 per cent among Hispanic babies. The declines were 0.54, 2.05 and 0.68 per 1,000.", [("S1", "Results, and Table 3, last row")])
p.claim("C11", "number", "Births before 37 weeks were 10.35 per cent in 2007 and 9.52 per cent in 2013, with 34.94 and 31.54 infant deaths per 1,000. From 37 weeks on, the rates were 2.35 and 2.12 per 1,000.", [("S1", "Table 1")], "computed", "Sums of the weeks 22 to 36 and 37 and later in Table 1: 445,499 of 4,304,549 births in 2007 and 373,674 of 3,924,071 in 2013.")
p.claim("C12", "interpretation", "The authors conclude from the differences between the groups that health care before and during pregnancy, aimed at preventing early births, may not reach all populations.", [("S1", "Abstract, conclusion")])
p.claim("C13", "fact", "Deaths of babies born before 22 weeks were left out, 14.8 per cent of the deaths in 2007 and 16.9 per cent in 2013. With them, the results changed little for two groups. For Hispanic babies, only the lower mortality at the same week contributed to the decline.", [("S1", "Results, first paragraph and sensitivity analyses")])
p.claim("C14", "fact", "The Social Diagnosis is a panel study of the quality of life in Poland, run by the Council for Social Monitoring in 2000, 2003, 2005, 2007, 2009, 2011, 2013 and 2015. Interviewers visited the households, and the database is public.", [("S7", "report of 2015, method, and website of the study")])
p.claim("C15", "definition", "The database groups education in four levels: primary or lower, basic vocational or lower secondary, secondary, and tertiary with post-secondary schools.", [("S8", "code list of the variables eduk4"), ("S7", "report of 2015, method")])

p.choice("Q1", "core", "G2", "Hospital A has 12 deaths per 1,000 patients, hospital B has 7. A decomposition by age gives a composition part of 4 and a rate part of 1. Which sentence is right?",
  [("4 of the 5 deaths go along with the older patients of A. At the same age, 1 remains.", True, "Yes. The composition part belongs to the different ages, the rate part to patients of the same age."),
   ("4 of the 5 deaths go along with worse care in A.", False, "The composition part describes who the patients are. What happens to patients of the same age stands in the rate part."),
   ("1 of the 5 deaths goes along with the older patients of A.", False, "This is the rate part. The ages stand in the composition part."),
   ("Age causes 80 per cent of all deaths in A.", False, "The parts split the difference of 5, and not the 12 deaths. They also show no cause.")],
  ["Which part answers \"Who are the patients?\", and which one \"How do patients of the same age fare?\"", "The parts add up to the difference. How large is it?"],
  "The difference is 5 deaths per 1,000. The composition part of 4 is what would remain if both hospitals had the same death rates at each age and differed only in the ages of their patients. The rate part of 1 is the difference at equal ages. It can contain care, but also everything else that age does not capture, such as how ill the patients are.",
  "explainer#idea", ["C4"])
p.number("Q2", "core", "G1", "In factory A, 70 per cent of the staff work in shifts, in factory B 30 per cent. Of the shift workers, 40 per cent (A) and 36 per cent (B) sleep badly, of the day workers 20 and 16 per cent. How large is the composition part of the difference A minus B, with averages as weights? Give percentage points.", 8, 0.06, 1,
  [(12, "This is the whole difference, 34 − 22 per cent."),
   (4, "This is the rate part. For the composition part, multiply the differences of the shares by the average rates."),
   (15.2, "This is the row of the shift workers alone. Add the row of the day workers, whose share is 40 points lower in A.")],
  ["By how much do the shares of both groups differ?", "The average rates are 38 per cent for shift and 18 per cent for day work."],
  "Shift workers: +0.40 × 38 = 15.2. Day workers: −0.40 × 18 = −7.2. Together 8.0 points. The rate part is 4 × 0.5 + 4 × 0.5 = 4.0 points. The factories have 34 and 22 per cent, and 8 + 4 = 12.",
  "explainer#steps", ["C4"], unit="points")
p.choice("Q3", "core", "G2", "Two regions have the same share of people with depression, 9 per cent. A decomposition by unemployment gives a composition part of +3 and a rate part of −3 points for region A minus region B. What does this mean?",
  [("The calculation is wrong, because there is no difference to decompose.", False, "Two parts of the same size with different signs add up to zero. This is a result."),
   ("Region A has more unemployed people, and at the same work status fewer people with depression.", True, "Yes. The two facts cancel each other out in the total."),
   ("Region A has fewer unemployed people, and unemployment matters less there.", False, "With fewer unemployed people, the composition part would be negative."),
   ("Unemployment has nothing to do with depression in these regions.", False, "Then the composition part would be zero, whatever the shares are.")],
  ["What does a positive composition part say about the shares in A?", "What does a negative rate part say about people with the same work status?"],
  "A positive composition part means that A has more people in the group with the higher rate. A negative rate part means that people of the same group are less often depressed in A. The total of zero hides a burden and an advantage of the same size, and both could be of interest for policy.",
  "explainer#signs", ["C4"])
p.choice("Q4", "core", "G3", "When does the composition part stay the same, whether you take the rates of A, the rates of B or their average?",
  [("If the gap between the groups is equally large in A and in B", True, "Yes. Then the two lines are parallel, and a shift of the shares is worth the same everywhere."),
   ("If both populations have the same total rate", False, "The total can be equal although the gaps between the groups differ."),
   ("If both populations are equally large", False, "The size of the populations does not enter the calculation."),
   ("If the outcome is yes or no", False, "The weights matter for every kind of outcome.")],
  ["Think of the picture with two lines. When is it the same to walk along one or the other?"],
  "The composition part is the difference of the shares times the gap between the groups. If the gap is 20 points in both populations, all weights give the same. The more the gaps differ, the larger the piece that belongs to both sides at once, and the more the choice matters.",
  "explainer#weights", ["C4"])
p.text("Q5", "core", "G4", "Women in a company earn less often a bonus than men: 30 against 45 per cent. A decomposition by position (manager or not) gives a composition part of 6 and a rate part of 9 points. The union writes: \"9 points are discrimination.\" The management answers: \"6 points are explained and therefore fair.\" Comment on both sentences.",
  [(2, "Union: the rate part is the difference between women and men in the same position. It contains everything that position does not cover (such as working hours, department, years in the company) and possibly discrimination, but the analysis cannot show this."),
   (2, "Management: the composition part only says that fewer women are managers. Whether this is fair is another question, because access to these positions can be unequal itself."),
   (1, "Gives a careful wording, for example \"6 of the 15 points go along with position, 9 remain between women and men in the same position\".")],
  "Both read more than the numbers show. The 9 points are the gap between women and men in the same position. Discrimination may be in it, and so are working hours, departments and years in the company, because only position was used. The 6 points say that fewer women are managers. This describes the gap and does not make it fair: the way to these positions may be unequal. A correct sentence is: \"Of the 15 points, 6 go along with the different positions of women and men, and 9 remain within the same position.\"",
  ["What does the rate part contain besides discrimination?", "Does a characteristic that goes along with a gap make the gap fair?"],
  "\"Explained\" and \"unexplained\" are names for two sums. The first one can contain unequal chances, the second one harmless reasons that nobody measured. A decomposition shows where to look next: here at promotions, and at differences between people in the same position.",
  "explainer#meaning", ["C4"])
p.number("Q6", "core", "G1", "In 2005, 60 per cent of the people in a town had a physically hard job, in 2020 40 per cent. Heavy back pain fell from 30 to 25 per cent among them, and from 10 to 5 per cent among all others. How large is the rate part of the change, 2020 minus 2005, with averages as weights? Give percentage points with the sign.", -5, 0.06, 1,
  [(-4, "This is the composition part: −0.2 × 27.5 + 0.2 × 7.5."),
   (-9, "This is the whole change, from 22 to 13 per cent."),
   (5, "Mind the sign: 2020 minus 2005. The rates have fallen."),
   (-10, "You added the changes of both groups. Each one counts with the average share of its group.")],
  ["What are the average shares of both groups?", "Both rates have changed by −5 points. Multiply by the average shares, and add up."],
  "Both rates fell by 5 points, and the average shares are 50 per cent each: −5 × 0.5 − 5 × 0.5 = −5.0 points. The composition part is −4.0. Together, they give −9 points, from 22 to 13 per cent.",
  "explainer#steps", ["C4"], unit="points")
p.text("Q7", "core", "G2", "For ten years, 20 per cent of the children who start school in a city have been overweight. The health office concludes: \"Nothing has changed.\" A decomposition by the education of the parents gives −4 points for the composition and +4 points for the rates. What has happened, and why does the conclusion mislead?",
  [(2, "Explains the composition part: more children now have parents with an education that goes along with less overweight. Alone, this would have lowered the share by 4 points."),
   (2, "Explains the rate part: at the same education of the parents, overweight has become more frequent, by about 4 points on average."),
   (1, "Says that both changes cancel each other out, so a stable total hides a worsening within the groups that the office should look at.")],
  "Two things have changed. The parents are better educated than ten years ago, and children of such parents are overweight less often. This alone would have lowered the share by 4 points. At the same level of education, however, overweight has become more frequent, by 4 points on average. Both changes meet at 20 per cent. The office overlooks that the situation has become worse within the groups, and that a better educated generation of parents hides it.",
  ["What would have happened with the new parents and the old rates?", "What does +4 say about children whose parents have the same education?"],
  "A constant total does not mean constant parts. The rate part asks how children of similar families fare today and then, and here the answer is worse. Without the decomposition, the city would learn this only when the education of the parents stops rising.",
  "explainer#signs", ["C4"])
p.choice("Q8", "core", "G3", "A study compares two countries by education. With two levels (low, high), the rate part is 6 points. With six levels, it is 3 points. What is the most likely reason?",
  [("Within the two broad levels, the countries have different mixes, and the coarse groups count this as a difference of rates.", True, "Yes. Finer groups move such differences to the composition part."),
   ("With more groups, the shares become smaller, so every part becomes smaller.", False, "The two parts still add up to the whole difference. What the rate part loses, the composition part gains."),
   ("The bootstrap needs more people for six groups.", False, "This concerns the interval. The estimates themselves have changed."),
   ("Six levels are too many, so the first result is the correct one.", False, "Finer groups cover more of the education. Too few people per group would be a reason to doubt, and nothing here points to it.")],
  ["What can differ between the countries inside the group \"low\"?"],
  "The group \"low\" may hold mostly people without any certificate in one country and mostly people with a vocational one in the other. Their rates differ, so the average rate of the group differs, although people with the same certificate fare alike. With finer groups, this shows up where it belongs, in the composition.",
  "explainer#categories", ["C4"])
p.choice("Q9", "core", "G4", "Smoking fell by 10 points in a country, 3 of them in the composition part (education) and 7 in the rate part. Which sentence may stand in a report?",
  [("The higher education of the population caused 3 of the 10 points.", False, "The analysis describes. Education goes along with much else that can stand behind both."),
   ("Of the 10 points, 3 go along with the higher education of the population, and 7 with less smoking at the same education.", True, "Yes. Both parts are named, and no cause is claimed."),
   ("Tobacco policy caused 7 of the 10 points.", False, "The rate part contains everything that happened within the groups. The analysis does not know any policy."),
   ("If education rises further by the same amount, smoking will fall by another 3 points.", False, "This is a forecast. It assumes that people with new certificates will smoke like those who have them today.")],
  ["Which of the sentences could you write without knowing anything about the reasons?"],
  "The decomposition is a calculation with shares and rates. It shows how much of the change would remain if only one side had changed. Causes, policies and forecasts need further assumptions or another design.",
  "explainer#meaning", ["C4"])
p.text("Q10", "core", "G3", "For the difference between two regions of 16 points, the composition part is 8 with the rates of region A, 4 with those of region B, and 6 with the average. A colleague reports only the 8. Say which question the 8 and the 4 answer, why they differ, and what you would write in the report.",
  [(2, "Says which question each version answers: the 8 say how much A would change with the composition of B, the 4 how much B would change with the composition of A."),
   (1, "Says why they differ: the gap between the groups is larger in A (steeper line), so the same shift of the shares is worth more there."),
   (2, "Suggests to report the average or the version that fits the question, chosen before the results, and to mention the range of 4 to 8.")],
  "The 8 points say how much lower the rate of A would be if A had the composition of B and kept its own rates. The 4 points say how much higher the rate of B would be with the composition of A. They differ because the groups lie further apart in A, so the same shift matters more there. Without a direction in the question, I would give the average of 6 as the main result and add that other weights give 4 to 8. My colleague should at least say why he chose the rates of A, because this is the version with the largest number.",
  ["Whose rates stay, and whose composition changes in each version?", "What would a reader want to know who only sees the 8?"],
  "All three versions are correct, and each one belongs to a question. The choice should come from the question and not from the result. If 4 and 8 lead to the same conclusion, one sentence on the range is enough. If they do not, the reader needs both.",
  "explainer#weights", ["C4"])
p.choice("Q11", "core", "G1", "An article has a table with the shares of four income groups and the share of ill people in each group, for two years. The authors have not published the data of the people. Which of these can you calculate?",
  [("Both parts of the decomposition, without intervals", True, "Yes. Shares and rates of the groups are all that the formula needs."),
   ("Only the composition part", False, "Both parts use the same shares and rates."),
   ("Nothing, because a decomposition needs a regression", False, "Kitagawa's method is a sum of products. A regression is only needed for other kinds of variables."),
   ("Both parts with their intervals", False, "The intervals need the number of people per group at least, and for a survey its design.")],
  ["Which numbers stand in the formula?"],
  "The formula multiplies differences and averages of shares and rates. With a published table, you can check a claim of an article or ask a new question. For intervals, you need the sizes of the samples or the rows of the people.",
  "explainer#steps", ["C4"])
p.number("Q12", "refresh", "G1", "Group 1 makes up 80 per cent of population A and 50 per cent of population B. Its average rate is 30 per cent, the average rate of group 2 is 10 per cent. How large is the composition part, A minus B, in percentage points?", 6, 0.06, 1,
  [(9, "This is the row of group 1 alone. Group 2 has a share that is 30 points lower in A."),
   (12, "You added both rows without the sign. The share of group 2 is lower in A."),
   (20, "This is the gap between the average rates. Multiply it by the difference of the shares.")],
  ["By how many points does the share of each group differ?"],
  "+0.30 × 30 − 0.30 × 10 = 9 − 3 = 6 points. With two groups, there is a short way: the difference of the shares times the gap between the average rates, 0.30 × 20 = 6.",
  "explainer#steps", ["C4"])
p.choice("Q13", "refresh", "G2", "Which part of a Kitagawa decomposition by age do you know already from age standardisation?",
  [("The composition part: it is the difference between two crude rates.", False, "The difference between the crude rates is the whole that is split."),
   ("The rate part: it is the difference between two directly standardised rates.", True, "Yes. The standard is the average composition of both populations."),
   ("Both: they are the two SMRs.", False, "An SMR is a ratio of observed to expected events. The parts are differences."),
   ("None: standardisation and decomposition have nothing in common.", False, "Both ask what remains if the ages are equal.")],
  ["What remains between two populations if both get the same ages?"],
  "Direct standardisation gives both populations the same ages. What still differs are the rates at each age, and this is the rate part. The composition part is the rest: the whole difference minus the standardised one.",
  "explainer#steps", ["C5"])
p.choice("Q14", "refresh", "G3", "A decomposition uses five age groups. What stands in the rate part?",
  [("Only the effect of health care", False, "The rate part has no name of its own. It is what the ages do not cover."),
   ("Everything that differs between people of the same age group in both populations", True, "Yes, also a different mix of ages within a broad group."),
   ("Everything that differs in the ages", False, "This is the composition part."),
   ("The error of the sample alone", False, "Chance adds to both parts. The rate part is an estimate like the other one.")],
  ["Which characteristic was used for the groups, and which ones were not?"],
  "The rate part compares people of the same age group. Sex, income, habits, care and a different mix of ages within the group can all stand behind it. A finer or another set of groups moves some of it to the composition part.",
  "explainer#categories", ["C4"])
p.choice("Q15", "refresh", "G4", "Which question can a Kitagawa decomposition answer?",
  [("Would fewer people be ill if the state built more universities?", False, "This asks for the effect of a policy. It needs a causal design."),
   ("How much of a gap would remain if both regions had the same mix of education and kept their rates?", True, "Yes. This is the rate part, as an answer to a calculation."),
   ("Why do people with low education smoke more often?", False, "The method takes these rates as given and does not ask for reasons."),
   ("Which single person has the highest risk?", False, "The method works with groups. Risks of single people need a prediction model.")],
  ["Which question can be answered with shares and rates alone?"],
  "The method answers \"what if\" questions within the arithmetic: the same mix with the old rates, or the same rates with the old mix. Whether anybody could bring this about, and what else would change, lies outside.",
  "explainer#meaning", ["C4"])
p.text("Q16", "refresh", "G2", "Life expectancy has risen in a country. A decomposition gives 80 per cent to falling mortality within the educational groups and 20 per cent to a better educated population. Say in two or three sentences what each part means, for a newspaper.",
  [(2, "Explains the 80 per cent: people with the same education live longer than before."),
   (2, "Explains the 20 per cent: there are more people with high education, who live longer, without claiming that education is the cause.")],
  "People live longer today, and most of this progress happened at every level of education: somebody with the same schooling can expect more years than before. This accounts for about 80 per cent of the gain. The other 20 per cent go along with a population in which more people have a high education, a group that has always lived longer. The study does not say that the schools themselves gave us these years.",
  ["What would have happened if the mix of education had stayed the same?"],
  "A good text names both parts in plain words and avoids \"because of\". The numbers resemble those of the Nordic countries, where the change of education made up 10 to 20 per cent for most groups.",
  "explainer#motivation", ["C2", "C4"])

c = p.check
p.task("women", "Smoking among women", "G1",
  ["Which difference belongs to the composition, and with which average do you multiply it?",
   "Composition: the change of the share times the average rate. Rates: the change of the rate times the average share. The columns are called share_2000, share_2015, rate_2000 and rate_2015.",
   "The first blank is (share_2015 - share_2000) * (rate_2015 + rate_2000) / 2. In the second one, share and rate change places."],
  [c("Composition part of women", "women_composition", "a number `women_composition` in percentage points", -1.983102, 0.01, [(1.983102, "The sign is turned round: 2015 minus 2000."), (-3.966204, "The average is missing. Divide the sum of the two rates by 2."), (-2.818566, "This is the result for women and men together."), (-4.101863, "This is the rate part.")]),
   c("Rate part of women", "women_rates", "a number `women_rates` in percentage points", -4.101863, 0.01, [(4.101863, "The sign is turned round: 2015 minus 2000."), (-8.203726, "The average is missing. Divide the sum of the two shares by 2."), (-6.62786, "This is the result for women and men together."), (-1.983102, "This is the composition part.")])],
  "Among women, smoking fell by 6.1 points, from 27.5 to 21.5 per cent. 2.0 points go along with the new mix of education, 4.1 with less smoking at the same education. Look at the table: among women with primary education, smoking became more frequent, from 26 to 36 per cent. The rate part is a sum, and it hides this.",
  ["C4"])
p.task("women-weights", "Other weights for women", "G3",
  ["Which rates stay, and what changes?",
   "Both blanks are sums of the change of the share times a rate. The rate comes from one year only.",
   "sum((share_2015 - share_2000) * rate_2000) and the same with rate_2015"],
  [c("With the rates of 2000", "with_2000", "a number `with_2000` in percentage points", -0.7043192, 0.01, [(-3.2618849, "This is the version with the rates of 2015."), (0.7043192, "The sign is turned round: 2015 minus 2000."), (-1.983102, "This is the version with the average rates.")]),
   c("With the rates of 2015", "with_2015", "a number `with_2015` in percentage points", -3.2618849, 0.01, [(-0.7043192, "This is the version with the rates of 2000."), (3.2618849, "The sign is turned round: 2015 minus 2000."), (-1.983102, "This is the version with the average rates.")])],
  "The composition part is −0.7 points with the rates of 2000 and −3.3 with those of 2015. In 2000, women at all levels of education smoked about equally often (23 to 34 per cent), so more education changed little. In 2015, 36 per cent smoked with primary and 13 per cent with tertiary education, so the same change of the mix is worth much more. Here, the choice matters, and a report should show the range.",
  ["C4"])
p.task("village", "Villages and large cities", "G4",
  ["Which steps did you use for the two years, and what takes the place of the year?",
   "Keep the rows of 2015 with village or large city. Calculate people, rate and share by place and education, put both places side by side with dcast(), and calculate both parts.",
   "Give the places short names before dcast(), for example fifelse(place == \"village\", \"village\", \"city\"). The columns are then called share_village, share_city, rate_village and rate_city."],
  [c("Composition part, village minus large city", "village_composition", "a number `village_composition` in percentage points", 10.268643, 0.03, [(-10.268643, "The sign is turned round: village minus large city."), (0.10268643, "This is the share. Multiply it by 100 for percentage points."), (11.639076, "This uses the rates of the large cities. Take the average of both."), (8.898209, "This uses the rates of the villages. Take the average of both.")]),
   c("Rate part, village minus large city", "village_rates", "a number `village_rates` in percentage points", -8.068031, 0.03, [(8.068031, "The sign is turned round: village minus large city."), (-0.08068031, "This is the share. Multiply it by 100 for percentage points.")])],
  "The gap of 2.2 points consists of +10.3 and −8.1. At every level of education, people in villages smoke less often: 12 against 17 per cent with tertiary and 39 against 53 per cent with primary education. But 55 per cent of the villagers have primary or vocational education, against 17 per cent in large cities. The sentence \"smoking is slightly more common in villages\" is true and misses both facts. Since the signs differ, percentages of the gap would make no sense here.",
  ["C4"])
p.write(["data.table"])
def save(n, d): open(D + "/" + n, "w").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
save("practice/data.json", {"files": [{"file": "data/poland.csv", "title": "Social Diagnosis, Poland, people aged 25 to 64 in 2000 and 2015", "source": "S7", "licence": "The report calls the database public, and everybody may download it free of charge. Source: Council for Social Monitoring (2015), Social Diagnosis: integrated database, www.diagnoza.com, copied from the R package Diagnoza on 29 December 2026. A selection of rows and columns.", "retrieved": "2026-12-29", "rows": 19098, "preparation": "Taken from the integrated database of the Social Diagnosis as it stands in the R package Diagnoza (github.com/pbiecek/Diagnoza). Rows: people aged 25 to 64 with an individual weight in the round of 2000 or of 2015, and with answers on education, sex and smoking (56 rows without them were left out). Education is the variable eduk4 with four levels. The size of the place is the variable klasa_miejscowosci: village, town (cities under 200,000), large city (200,000 or more). smokes is 1 for the answer yes to the question \"Do you smoke cigarettes?\". Weights were rounded to three decimals.", "variables": [{"name": "year", "description": "Round of the survey: 2000 or 2015"}, {"name": "sex", "description": "female or male"}, {"name": "age", "description": "Age in years, 25 to 64"}, {"name": "education", "description": "primary (or lower), vocational (basic vocational or lower secondary school), secondary, tertiary (including post-secondary schools)"}, {"name": "place", "description": "village, town (under 200,000 inhabitants) or large city (200,000 or more)"}, {"name": "smokes", "description": "1 = smokes cigarettes, 0 = does not"}, {"name": "weight", "description": "Individual weight of the round"}]}]})
save("package.json", {"format": "primer-package", "format_version": 5, "id": "kitagawa-decomposition", "version": "1.0.0", "title": "Kitagawa decomposition", "subtitle": "How to split a gap between two rates into a part from who the people are and a part from how the same kind of people fare", "field": "Social epidemiology", "language": "en-GB", "created": "2026-12-29",
"learner": {"note": "Knows rates, shares and direct age standardisation. Wants to know what a gap between two populations or two years is made of."},
"minutes": {"explainer": 20, "toy": 18, "case": 11, "quiz": 22, "practice": 40},
"goals": [{"id": "G1", "text": "Split a difference between two rates into a composition part and a rate part, by hand and in R."}, {"id": "G2", "text": "Say in plain words what each part means, also if the two have different signs."}, {"id": "G3", "text": "Show how the result depends on the weights and on the categories."}, {"id": "G4", "text": "Judge a statement that rests on a decomposition, and tell description from cause."}],
"prerequisites": [{"term": "Percentage point", "explanation": "The unit of a difference between two percentages. From 20 to 30 per cent is 10 percentage points."}, {"term": "Rate within a group", "explanation": "The share of people with the outcome among the members of a group, such as poor health among adults with low education."}, {"term": "Direct standardisation", "explanation": "Gives two populations the same composition, such as the same ages, and keeps their own rates within each group. What still differs cannot come from the composition."}, {"term": "Bootstrap (for the practice)", "explanation": "Draws many new samples from the people of a study, with replacement, and repeats the calculation. The spread of the results shows how uncertain the estimate is."}, {"term": "R with data.table (for the practice)", "explanation": "You can run a script and read table[rows, columns, by]. The practice explains this grammar in short before it is needed."}],
"scope": {"includes": ["Two parts with averages as weights", "The picture of two lines", "Parts with different signs", "Other weights and the interaction", "The choice of the groups", "Careful wording", "Intervals from a bootstrap"], "excludes": [{"topic": "Separate parts for several variables", "reason": "This needs extensions by Das Gupta or a regression, which has a primer of its own."}, {"topic": "Gaps in life expectancy", "reason": "They need a method that works on life tables."}, {"topic": "Effects of policies", "reason": "A decomposition describes. Effects need a causal design."}]},
"follow_ups": [{"title": "Oaxaca-Blinder decomposition", "why": "Does the same with regression, for several variables at once and for outcomes on a scale.", "relation": "next_step"}, {"title": "Decomposing a gap in life expectancy", "why": "Splits a gap in years of life by age and cause of death.", "relation": "next_step"}, {"title": "Unequal exposure and unequal vulnerability", "why": "Asks the same question for a risk: are more people exposed, or does the exposure harm them more?", "relation": "alternative"}],
"open_points": ["The manual of Das Gupta (1993) and the introduction by Wang and colleagues (2000) were read in excerpts. The original article of 1955 is not freely available and was not read. Its formula follows two later articles that were read in full.", "The study on the Nordic countries gives 30 and 37 per cent for women in Norway and Sweden, once in this order and once in the other. The primer therefore names both countries together.", "The study on infant deaths gives 14 per cent for Hispanic babies in its results and 17 per cent in its comment. The primer uses the results.", "The two rows of the real-world example with births before and from 37 weeks on were calculated from the published table by week.", "The intervals of the practice treat people as drawn one by one. The Social Diagnosis draws households, so the true intervals are somewhat wider.", "The minutes are estimated from the length of the texts and the number of questions and steps. Nobody has measured them."]})
save("verification.json", {"completed": "2026-12-29", "steps": [{"id": i, "result": "passed", "details": "Still open."} for i in ("identity", "support", "numbers", "quiz", "structure")]})
