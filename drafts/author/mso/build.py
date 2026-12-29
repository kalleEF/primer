import sys, json
sys.path.insert(0, "/home/claude/work")
import pack
pack.DAY = "2026-12-29"
D = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/work/v16/draft/measures-of-social-position"
p = pack.Pack(D); X = "Crossref"
p.source("S1", "handbook", True, ["Conway DI", "McMahon AD", "Brown D", "Leyland AH"], 2019, "Measuring socioeconomic status and inequalities", "Reducing social inequalities in cancer: evidence and priorities for research. IARC Scientific Publication No. 168. International Agency for Research on Cancer", pages="29-40", url="https://publications.iarc.who.int/_publications/media/download/5317/8301d5d6df552c8172158edba49bb24de652eb9d.pdf", read="part", used_for="The table of measures: what each captures, whom it leaves out, reverse causation, and the size of the groups.", registry="Publisher page")
p.source("S2", "methods", True, ["Howe LD", "Galobardes B", "Matijasevich A", "Gordon D", "Johnston D", "Onwujekwe O", "Patel R", "Webb EA", "Lawlor DA", "Hargreaves JR"], 2012, "Measuring socio-economic position for epidemiological studies in low- and middle-income countries: a methods of measurement in epidemiology paper", "International Journal of Epidemiology", 41, 3, "871-886", "10.1093/ije/dys037", "https://doi.org/10.1093/ije/dys037", used_for="The definition of social position, the choice of a measure, and several measures as control for confounding.", registry=X)
p.source("S3", "methods", True, ["d'Errico A", "Ricceri F", "Stringhini S", "Carmeli C", "Kivimaki M", "Bartley M", "McCrory C", "Bochud M", "Vollenweider P", "Tumino R", "Goldberg M", "Zins M", "Barros H", "Giles G", "Severi G", "Costa G", "Vineis P", "LIFEPATH Consortium"], 2017, "Socioeconomic indicators in epidemiologic research: A practical example from the LIFEPATH study", "PLOS ONE", 12, 5, "e0178071", "10.1371/journal.pone.0178071", "https://doi.org/10.1371/journal.pone.0178071", used_for="Mortality by education, class and class of the father in eleven cohorts, and the position of women.", registry=X)
p.source("S4", "application", True, ["Safieddine B", "Sperlich S", "Beller J", "Lange K", "Epping J", "Tetzlaff J", "Tetzlaff F", "Geyer S"], 2020, "Socioeconomic inequalities in type 2 diabetes in employed individuals, nonworking spouses and pensioners", "SSM - Population Health", 11, None, "100596", "10.1016/j.ssmph.2020.100596", "https://doi.org/10.1016/j.ssmph.2020.100596", used_for="The real-world example with all numbers.", registry=X)
p.source("S5", "application", True, ["Darin-Mattsson A", "Fors S", "Kåreholt I"], 2017, "Different indicators of socioeconomic status and their relative importance as determinants of health in old age", "International Journal for Equity in Health", 16, 1, "173", "10.1186/s12939-017-0670-3", "https://doi.org/10.1186/s12939-017-0670-3", used_for="How closely the measures go together, and what they share in one model.", registry=X)
p.source("S6", "teaching", False, ["World Health Organization"], 2024, "Health inequality monitoring: harnessing data to advance health equity. Chapter 3: Health indicators and dimensions of inequality", "World Health Organization", url="https://whoequity.github.io/book_2024/1_primer/Chapter3.html", read="part", used_for="Advice on measures for comparisons between countries.", registry="Publisher page")
p.source("S7", "methods", False, ["Lampert T", "Hoebel J", "Kuntz B", "Müters S", "Kroll LE"], 2018, "Socioeconomic status and subjective social status measurement in KiGGS Wave 2", "Journal of Health Monitoring", 3, 1, "108-125", "10.17886/RKI-GBE-2018-033", "https://pmc.ncbi.nlm.nih.gov/articles/PMC8848843/", used_for="The index of the Robert Koch Institute.", registry="PubMed")
p.source("S8", "data", True, ["Czapiński J", "Panek T"], 2015, "Social Diagnosis 2015. Objective and Subjective Quality of Life in Poland", "Contemporary Economics", 9, 4, None, None, "https://ideas.repec.org/a/wyz/journl/id476.html", read="part", used_for="Data of the practice: the report on the panel study and its public database.", registry="Publisher page")
p.source("S9", "software", False, ["Biecek P"], 2015, "Diagnoza: an R package with the database of the Social Diagnosis", "GitHub", url="https://github.com/pbiecek/Diagnoza", read="part", used_for="Copy of the public database with its code lists, from which the data file was made.", registry="Publisher page")
p.source("S10", "software", False, ["International Labour Organization"], 2026, "International Standard Classification of Occupations (ISCO)", "ILOSTAT", url="https://ilostat.ilo.org/methods/concepts-and-definitions/classification-occupation/", read="part", used_for="The groups of occupations and their skill levels in the practice.", registry="Publisher page")

p.claim("C1", "number", "Meta-analysis of the adult cohorts of the LIFEPATH project (518,061 participants): relative risks of death among men and women. Primary or lower secondary against tertiary education 1.36 (95% CI 1.17 to 1.55) and 1.15 (1.05 to 1.25). Lowest against highest class of the current or last job 1.81 (1.61 to 2.01) and 1.16 (0.95 to 1.37). Class of the father 1.03 and 1.04.", [("S3", "Table 6, and Methods, Cohorts")])
p.claim("C2", "position", "Measures of social position capture aspects that differ and overlap. No single measure is ideal for all studies and settings, because strengths and limits depend on the research question.", [("S2", "Introduction"), ("S4", "Introduction and Discussion")])
p.claim("C3", "definition", "Social (or socioeconomic) position is a broad term for the social and economic factors that affect which positions individuals or groups hold in a society.", [("S2", "Introduction"), ("S1", "p. 72 of the PDF")])
p.claim("C4", "fact", "Measures from the occupation exclude some groups, such as retired people, students and people who work at home without pay. In data of a health insurance, education, occupation and income from work are unknown for people without a job.", [("S1", "Table 4.1, Occupation"), ("S4", "Methods, SES indicators")])
p.claim("C5", "fact", "Income and health influence each other in both directions: health also affects the level of income.", [("S1", "Table 4.1, Income"), ("S2", "Income, Interpretation")])
p.claim("C6", "fact", "Where data on persons are missing, measures of an area are often used in their place. It is an ecological fallacy to assume that each resident is like the area.", [("S1", "pp. 74-75 of the PDF")])
p.claim("C7", "fact", "Composite measures cover several dimensions, but they may hide specific relationships that single measures show.", [("S1", "Table 4.1, Composite measures, and p. 76 of the PDF")])
p.claim("C8", "fact", "The health surveys of the Robert Koch Institute use an index of socioeconomic status, the sum of points for education, occupational status and income.", [("S7", "sections 2.2 and 2.3")])
p.claim("C9", "fact", "Most people reach their highest certificate as young adults, and it changes little during adult life.", [("S5", "Background, Education, social class, occupational complexity, income"), ("S3", "Introduction")])
p.claim("C10", "fact", "Poor health in childhood can limit how long children go to school and what they achieve there.", [("S1", "Table 4.1, Education"), ("S2", "Education, Interpretation")])
p.claim("C11", "fact", "The WHO handbook advises to use the same dimensions of inequality where possible, so that results can be compared.", [("S6", "Dimensions of inequality")])
p.claim("C12", "position", "Several measures of social position can have independent links with health, and using them together improves the control of confounding by social position.", [("S2", "Discussion"), ("S1", "p. 85 of the PDF")])
p.claim("C30", "position", "For limits of mobility and other health problems in old age, income alone did not perform much worse than an index of four measures. The authors conclude that income may be preferable if the aim is to adjust for socioeconomic differences, and that theory should guide the choice if the inequalities themselves are studied.", [("S5", "Abstract, Conclusions")])
p.claim("C13", "fact", "Education, occupation and income are often used as if they were interchangeable when social inequalities in health are studied, although each measures a different aspect.", [("S4", "Introduction")])
p.claim("C14", "number", "In a Swedish study, the Spearman correlations were 0.51 between education and social class, 0.38 between education and income, and 0.39 between class and income.", [("S5", "Methods, Statistical methods")])
p.claim("C15", "interpretation", "Among women, mortality was only moderately higher in the lowest categories of education and class. The authors see a possible reason in a classification by their own occupation alone, without the position of the partner or the household.", [("S3", "Discussion, conclusion")])
p.claim("C16", "fact", "The size and the number of the social groups affect the inequality that is observed. Comparisons need methods that take the size of the groups into account.", [("S1", "p. 78 of the PDF")])
p.claim("C17", "fact", "The study used claims data of the statutory health insurance AOK Niedersachsen on 2,300,217 insured people in 2013 to 2017. Compared with the population of Germany, people in lower positions are overrepresented among its members.", [("S4", "Methods, Data, and Results")])
p.claim("C18", "fact", "Employers report education, occupation and income of their employees to the insurance every year. Spouses without a job were given the values of their employed partner. For pensioners, only the income was available.", [("S4", "Methods, SES indicators")])
p.claim("C19", "definition", "Education was low with up to nine years of school or no certificate and high with 12 or 13 years. Occupation had four groups from unskilled manual to highly qualified. Income was low below 40 per cent of the average income in Germany and high from 80 per cent on.", [("S4", "Methods, SES indicators")])
p.claim("C20", "number", "Odds ratios of type 2 diabetes for the highest against the lowest group, with all three measures in one model. Employed men: 0.72 (95% CI 0.67 to 0.76) by education, 0.93 (0.88 to 0.99) by occupation, 0.82 (0.76 to 0.88) by income. Employed women: 0.65, 0.78 and 0.90.", [("S4", "Table 2")])
p.claim("C21", "number", "Odds ratios for the highest against the lowest group: wives without a job 0.77 by education, 0.61 by occupation and 0.99 by income of the partner; pensioners by income 0.88 (men) and 0.82 (women).", [("S4", "Table 2")])
p.claim("C22", "interpretation", "The authors conclude that school education has the largest explanatory power of the three measures among employed men and women, and discuss that health literacy and health behaviour may play a role.", [("S4", "Abstract, and Results, Explanatory power of SES indicators")])
p.claim("C23", "number", "Education was missing for 33.5 per cent of the employed men, 28.4 per cent of the employed women and 49.6 per cent of the wives without a job. The model for employed men included 448,061 of 790,996 people.", [("S4", "Tables 1 and 2")])
p.claim("C24", "number", "The correlations between the measures were 0.01 for education and income, 0.14 for income and occupation, and 0.37 for education and occupation.", [("S4", "Methods, Statistical analysis")])
p.claim("C25", "number", "Of the employed men with a known education, 43 per cent had a low, 41 per cent a middle and 16 per cent a high one. Of those with a known income, 10 per cent had a low, 28 per cent a middle and 62 per cent a high one.", [("S4", "Table 1")], "computed", "Education: 228,253, 213,699 and 84,053 of 526,005 men. Income: 62,068, 169,668 and 382,362 of 614,098 men.")
p.claim("C26", "fact", "The Social Diagnosis is a panel study of the quality of life in Poland, run by the Council for Social Monitoring from 2000 to 2015. Interviewers visited the households, and the database is public.", [("S8", "report of 2015, method, and website of the study")])
p.claim("C27", "fact", "In ISCO-08, elementary occupations have skill level 1, the major groups 4 to 8 level 2, technicians level 3, professionals level 4, and managers levels 3 and 4.", [("S10", "table of major groups and skill levels")])
p.claim("C28", "number", "Each measure alone improved the fit of a model for limits of mobility in old age: education and class by 12 per cent, complexity of the occupation by 9 and income by 13, or 46 in total. Together, they improved it by 29 per cent. The authors take the difference as a sign of overlap.", [("S5", "Results, SES-index")])
p.claim("C29", "fact", "In many cases, the level of education is a determinant of the occupation, which in turn determines the income.", [("S4", "Discussion"), ("S5", "Background")])

p.choice("Q1", "core", "G1", "Mrs Berger had a stroke at 52, gave up her job as a manager and now works part-time in an archive. Which measure still tells where she stood before the stroke?",
  [("Her education", True, "Yes. Her certificates date from her twenties, and illness later in life cannot change them."),
   ("Her current occupational class", False, "It describes the job in the archive. The stroke has changed it."),
   ("Her income", False, "She earns less since she works part-time. The stroke has changed it."),
   ("Her own place on a ladder", False, "How she sees herself today will also depend on the years since the stroke.")],
  ["Which of the four was settled long before the age of 52?"],
  "Illness in adult life can lower job, income and the view of oneself. For a study of the consequences of social position, this turns the direction round. Education is safe from it, except for illness in childhood and youth.",
  "explainer#life", ["C9", "C5"])
p.number("Q2", "core", "G4", "In a country, education itself goes along with 4 percentage points of asthma between the lowest and the highest fifth, and income itself with 10. The correlation of both is 0.3. How many points does a study find that knows the education of the people and nothing else?", 7, 0.05, 1,
  [(14, "You added both numbers. Education carries only the part of income that goes along with it."),
   (11.2, "This is the gap by income alone: 10 + 0.3 × 4."),
   (4, "This is the gap by education at the same income. The study does not know the income."),
   (3, "This is the part that education carries for income. Its own 4 points come on top.")],
  ["Which part of the 10 points does education carry with a correlation of 0.3?"],
  "4 + 0.3 × 10 = 7. The study compares people with much and little education, and these differ in income as well. With income in the model, the number would fall to 4.",
  "explainer#together", ["C28"])
p.choice("Q3", "core", "G2", "In a country, patients pay 10 euros for each prescription. A team wants to know whether this keeps people from getting their medicines. Which measure comes first?",
  [("The income of the household", True, "Yes. The reason lies in money, and a household pays from its common purse."),
   ("Education", False, "It would fit a question on understanding the leaflet. Here, the barrier is a fee."),
   ("Occupational class", False, "It describes relations at work. They have little to do with a fee at the pharmacy."),
   ("The deprivation of the district", False, "It would fit a question on the distance to the next pharmacy.")],
  ["Begin with the reason: why should people in lower positions get fewer medicines here?"],
  "The measure should lie close to the reason. If the fee is the barrier, the income of the household is the closest. Education can be shown as a second measure. If the gap appeared by education and not by income, the fee would be an unlikely reason.",
  "explainer#choice", ["C2"])
p.number("Q4", "core", "G3", "Poor sleep falls evenly from 40 per cent at the very bottom of the ranking to 20 per cent at the very top. A study compares the lowest quarter of the people with the highest quarter. How many percentage points does it find?", 15, 0.2, 0,
  [(20, "This is the whole way from the bottom to the top. Each quarter stands for its middle."),
   (10, "You took the inner edges of both quarters, 25 and 75 per cent. Take their middles."),
   (5, "This is the fall over one quarter of the ranking.")],
  ["Where in the ranking lies the middle of the lowest quarter, and where the middle of the highest?"],
  "The middles lie at 12.5 and 87.5 per cent of the ranking, 75 per cent of the way apart. 0.75 × 20 = 15 points: from 37.5 to 22.5 per cent.",
  "explainer#compare", ["C16"])
p.text("Q5", "core", "G2", "Check-ups for children are free in your country, but some parents do not come. The ministry wants to know which families it misses. Which measure of social position do you propose first, and which second? Give a reason for each, and say one thing that you would fix before the analysis.",
  [(2, "Proposes a measure of the parents (not of the child) with a reason that fits the outcome, for example education: knowledge of the offer and practice with letters from offices."),
   (2, "Adds a second measure with another reason, for example occupational class: shift work and no time off on weekdays, or area: distance to the next doctor."),
   (1, "Says that the choice of the measures, their categories or the handling of missing values is fixed before the results are seen.")],
  "First, I propose the education of the parents. Whoever reads letters from offices with ease learns about the check-ups and trusts them. Education is also known for nearly all parents, with or without a job. Second, I propose the occupational class of the parents, because a visit on a weekday is hard for people in shift work. Money is an unlikely reason, since the check-ups are free. I would fix the choice of both measures and their categories in a plan before I see any results.",
  ["Whose position counts for a small child?", "Money is no barrier here. Which other reasons could there be?"],
  "Other answers are fine if the reason fits. The deprivation of the district can stand first if the ministry thinks of missing practices. The measure follows from the reason, and the reason should stand in the report.",
  "explainer#choice", ["C2", "C13"])
p.choice("Q6", "core", "G3", "In 1990, 18 per cent of the adults in a country had no school certificate, in 2020 only 4 per cent. The gap in smoking between people without a certificate and people with a degree has grown. What should be checked first?",
  [("Whether the slope from bottom to top has grown as well", True, "Yes. The lowest group has become small and stands further out, so its gap would grow even if nothing else had changed."),
   ("Whether smoking has become more frequent among all adults", False, "The level of smoking is another question. The gap can grow in both cases."),
   ("Whether the gap by income has grown in the same way", False, "This helps later. It does not show whether the sizes of the groups are behind the change."),
   ("Nothing, because the categories still have the same names", False, "The names are the same. The groups behind them are not.")],
  ["What does it mean for a group if it shrinks from 18 to 4 per cent?"],
  "People without a certificate stood at 0 to 18 per cent of the ranking in 1990 and at 0 to 4 per cent in 2020. The second group is more extreme. The slope index of inequality compares the bottom with the top in both years and does not depend on the size of the groups.",
  "explainer#compare", ["C16"])
p.choice("Q7", "core", "G1", "Which pair fits together?",
  [("Occupational class: who decides at work", True, "Yes. Class describes the relations between people at work, such as who gives orders and who has a secure contract."),
   ("Prestige: what a household can afford to buy", False, "This is what income captures. Prestige is the respect that a job enjoys."),
   ("Subjective status: the certificates of a person", False, "Certificates belong to education. Subjective status is the place that people give themselves."),
   ("Education: the present standard of living", False, "Education is settled early. The standard of living depends on present income and wealth.")],
  ["Go through the four measures and say what each one asks."],
  "Education stands for knowledge and certificates from the start of adult life, class for the relations at work, and prestige for the respect of a job. Income shows what people can afford, and subjective status is their own judgement.",
  "explainer#families", ["C2", "C3"])
p.choice("Q8", "core", "G4", "A model of back pain contains education, class and income. Education shows no gap, class shows a large one. The authors write: \"Education does not matter for back pain.\" Which comment hits the point?",
  [("Education may lead to other jobs, and the model holds the job constant.", True, "Yes. This way is left out. The model answers what education adds among people in the same class with the same income."),
   ("The model must be wrong, because education goes along with every illness.", False, "The number can be right. It answers another question than the authors think."),
   ("Class should never stand in a model with education, because it comes later.", False, "That depends on the question. For the role of the job, the model needs both."),
   ("The authors are right, because the model contains all three measures at once.", False, "Putting everything into one model holds the later steps constant. It does not show the whole role of the first one.")],
  ["What comes first in life, education or the job?"],
  "Education comes first and helps to decide who carries heavy loads later. Among people with the same job, little of its role is left. The whole gap by education needs a model without class and income.",
  "explainer#together", ["C29"])
p.text("Q9", "core", "G4", "A table shows for poor health: \"Education alone: 10 points between bottom and top. Education, adjusted for occupation and income: 3 points.\" A colleague asks which number belongs in a report on the size of health inequalities by education. Explain both numbers to her and give your advice.",
  [(1, "Explains 10 points as the whole gap between people with little and much education, with everything that goes along with it."),
   (2, "Explains 3 points as the gap among people with the same occupation and income, and says that job and income come after education in life."),
   (2, "Advises the 10 points for the size of the inequality, and sees the 3 points as an answer to another question.")],
  "The 10 points compare people at the bottom and at the top of education as they are, with their jobs and incomes. The 3 points compare people who have different education but the same kind of job and the same income. Job and income come after education and depend on it, so the 3 points leave out a large part of what education stands for. For the size of the inequality, I would report the 10 points. The 3 points can stand beside them for the question what education goes along with beyond job and income.",
  ["Which of the measures is settled first in life?", "Who is compared with whom in each of the two numbers?"],
  "A report on size needs the whole gap. Adjusted numbers belong to a question about ways, and such a question needs a picture of what comes first. The primer on causal diagrams shows how to draw one.",
  "explainer#together", ["C28", "C29"])
p.choice("Q10", "core", "G2", "A study in several cities asks 18- to 22-year-olds about their health. Which measure describes their social position best?",
  [("The education of their parents", True, "Yes, or the job of their parents. Their own education, job and income are not settled yet."),
   ("Their own income", False, "A student with 900 euros and a trained nurse with 2,300 euros say little about where both will stand later."),
   ("Their own occupational class", False, "Many still study or are in training, and they have no class yet."),
   ("Their own highest certificate so far", False, "At 18 to 22, many have only finished school. Later degrees are still missing.")],
  ["Which measures are settled at this age?"],
  "Young adults are between two positions. The position of the parents describes where they come from, and it is known for students and people in training alike. Their own education should be asked as well, as a plan or as the kind of school.",
  "explainer#life", ["C9", "C4"])
p.text("Q11", "core", "G3", "A newspaper writes: \"Income is a stronger dividing line than education. Between the poorest and the richest tenth, obesity differs by 20 points. Between people without a degree and people with one, it differs by 12 points.\" In this country, 70 per cent have no degree. Give two reasons why the comparison is not fair or needs a check, and say how to compare better.",
  [(2, "Names the size of the groups: two outer tenths against two large groups whose middles lie closer together."),
   (1, "Names a second reason, such as age, errors in one of the measures, or people without a value."),
   (2, "Proposes the same footing: ranks or the slope index of inequality, or groups of the same size, in the same people.")],
  "First, the groups have different sizes. The middles of the outer tenths lie at 5 and 95 per cent of the ranking. The middles of the two education groups lie at 35 and 85 per cent. So the income gap covers 90 per cent of the way and the education gap 50 per cent. Second, age can play a role, because older people more often have no degree and more often have obesity. A fair comparison ranks the same people by each measure and compares the whole way from the bottom to the top, at the same age.",
  ["Where do the middles of the four groups lie in the ranking?"],
  "With an even fall, 20 points over 90 per cent of the way make 22 points from bottom to top, and 12 points over 50 per cent make 24. On the same footing, the order could turn round.",
  "explainer#compare", ["C16"])
p.choice("Q12", "core", "G4", "In a survey, people give their education in nine levels and tick one of three broad brackets for their income. In one model, education shows a large gap in health and income hardly any. What is a possible reason, besides a stronger role of education?",
  [("Income was measured more roughly than education.", True, "Yes. Within a bracket, people with more education have higher incomes, and the model credits this to education."),
   ("Nine levels always give larger gaps than three brackets, whatever is measured.", False, "The number of groups changes the gap between the ends. In one model on ranks, the roughness of a measure is the point."),
   ("Income and education are not correlated.", False, "Then errors in income could not move anything to education."),
   ("People with low income did not take part.", False, "This could distort both gaps. It would not explain why education takes over.")],
  ["Think of two people in the same income bracket. Who of them earns more on average?"],
  "The model compares measurements. A bracket hides differences in income, and education can tell something about them. So the points of a badly measured variable partly appear in the row of a well measured one that goes along with it.",
  "explainer#together", ["C28"])
p.choice("Q13", "refresh", "G1", "In which order are the measures usually settled in life?",
  [("Education, job, income", True, "Yes. Each one carries a part of those before it."),
   ("Income, education, job", False, "For children, the income of the parents comes first. Their own income follows their job."),
   ("Job, education, income", False, "Most people finish school before they begin their working life."),
   ("All at the same time", False, "There are decades between a school certificate and the income at 60.")],
  ["Think of your own life."],
  "Education is settled by the late twenties in most cases, the job can change until retirement, and income moves every year. This order decides which measure illness can disturb, and how to read a common model.",
  "explainer#life", ["C9", "C29"])
p.choice("Q14", "refresh", "G2", "Who usually has no value if a survey measures social position by the current job?",
  [("People who are retired", True, "Yes, and also students and people who care for their family. Ways out are the last job, the job of the partner, or another measure."),
   ("People with more than one job", False, "They can name their main job."),
   ("Self-employed people", False, "Most classifications have groups for them."),
   ("People in elementary jobs", False, "They have a job and a class. They stand at the lower end.")],
  ["Who has no current job?"],
  "These groups are large, and their health differs from the health of employed people. If they are left out, the study describes employed people, and its title should say so.",
  "explainer#missing", ["C4"])
p.number("Q15", "refresh", "G3", "The lowest education group holds 30 per cent of the people, the highest one 20 per cent. How many per cent of the ranking lie between the middles of these two groups?", 75, 0.5, 0,
  [(50, "This is the distance between the inner edges, from 30 to 80 per cent. Take the middles."),
   (100, "This is the whole ranking."),
   (25, "This is the part that is missing at both ends together.")],
  ["The middle of the lowest group lies at 15 per cent."],
  "The middles lie at 15 and 90 per cent, so 75 per cent of the ranking lie between them. A gap between these groups shows about three quarters of the way from bottom to top.",
  "explainer#compare", ["C16"], unit="%")
p.choice("Q16", "refresh", "G4", "What does \"the gap by income at the same education\" say?",
  [("How people with low and high incomes differ who have the same education", True, "Yes. What income shares with education is taken out."),
   ("Which share of the whole inequality in this outcome is caused by income", False, "It is a comparison between people. It shows no cause and no share of the whole."),
   ("The whole inequality between people with low and high incomes", False, "The whole gap by income also contains what goes along with education."),
   ("The inequality by income among people who have no certificate", False, "The comparison is made at each level of education and then put together.")],
  ["Who is compared with whom?"],
  "Each number of a common model compares people who are alike in the other measures. It answers a narrower question than the gap by one measure alone, and both can stand in a report if the text says which is which.",
  "explainer#together", ["C28"])

c = p.check
p.task("smoking", "Three measures for smoking", "G4",
  ["Which three ranks belong in the model, and what is the outcome?",
   "The names of the ranks stand in the vector ranks. The outcome is the column on smoking, written as text.",
   "In the guided part, the same line stands in the chunk one-model. Only the outcome changes."],
  [c("Education in one model", "smoking_together[[\"rank_education\"]]", "a vector `smoking_together` with the element rank_education", 25.1008, 0.05, [(33.28, "This is education alone. Use the model with all three ranks."), (1.96, "This is the result for dissatisfaction. The outcome is smokes.")]),
   c("Income in one model", "smoking_together[[\"rank_income\"]]", "a vector `smoking_together` with the element rank_income", 5.1486, 0.05, [(18.99, "This is income alone. Use the model with all three ranks."), (18.94, "This is the result for dissatisfaction. The outcome is smokes.")])],
  "Education keeps 25 of its 33 points, occupation 9 of 28 and income 5 of 19. For satisfaction with health, it was the other way round: income kept almost everything. One reason lies in the time. Most smokers begin before they earn money of their own, so education and the family of origin are close to this decision. How satisfied people are with their health today can depend on their present income, and illness can lower it. No measure is the best one for all outcomes.",
  ["C2"])
p.task("generations", "Low education in each generation", "G2",
  ["You need a yes/no question on education and its weighted mean.",
   "education == \"primary\" is true or false for each person. The second blank is the column with the weights.",
   "The first blank compares education with the text \"primary\". Two equal signs ask whether both are the same."],
  [c("Primary education, 30-64", "primary[ages == \"30-64\", share]", "a table `primary` with the columns ages and share", 0.0952, 0.001, [(0.1064, "This share has no weights. Give the column weight as the second argument.")]),
   c("Primary education, 65+", "primary[ages == \"65+\", share]", "a table `primary` with the columns ages and share", 0.3885, 0.001, [(0.4115, "This share has no weights. Give the column weight as the second argument.")])],
  "Only 2 per cent of the people in their twenties have no more than primary education, 10 per cent of those aged 30 to 64, and 39 per cent from 65 on. The same certificate is the exception in one generation and common in another. A gap between primary and tertiary education therefore means something else at each age. Ranks help here too, if they are calculated within a generation. The primer on measuring education shows how.",
  ["C16"])
p.task("obesity", "Obesity by income in women and men", "G3",
  ["The guided part has a function for gaps, but it uses all people of main. What do you have to change?",
   "You need one regression for the women and one for the men, each with the rank of income and age. The gap is the slope of the rank with the sign turned round, times 100.",
   "The function gap_by() can do it if you give it the rows of one sex as d, the rank of income, and age as the only other variable."],
  [c("Gap among women", "obesity_women", "a number `obesity_women` in percentage points", 7.2866, 0.05, [(-7.2866, "The sign is turned round: positive means more obesity at the bottom."), (0.072866, "Multiply by 100 for percentage points.")]),
   c("Gap among men", "obesity_men", "a number `obesity_men` in percentage points", -2.9199, 0.05, [(2.9199, "The sign is turned round: positive means more obesity at the bottom."), (-0.029199, "Multiply by 100 for percentage points.")])],
  "Among women, obesity is 7 percentage points more frequent at the bottom of the incomes than at the top. Among men, the gap has the other sign: obesity is about 3 points more frequent at the top. One number for both sexes, 2 points, hides this. A sentence for a report: \"At the same age, obesity was 7 percentage points more frequent at the bottom of the incomes than at the top among women, and 3 points less frequent among men.\" The survey cannot say why, and 3 points are small for a sample of this size. By education, both sexes show more obesity at the bottom. Before you choose a measure, look at the groups for whom it should work.",
  ["C2"])
p.write(["data.table"])
def save(n, d): open(D + "/" + n, "w").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
save("practice/data.json", {"files": [{"file": "data/poland.csv", "title": "Social Diagnosis, Poland 2015, people aged 20 and over", "source": "S8", "licence": "The report calls the database public, and everybody may download it free of charge. Source: Council for Social Monitoring (2015), Social Diagnosis: integrated database, www.diagnoza.com, copied from the R package Diagnoza on 29 December 2026. A selection of rows and columns.", "retrieved": "2026-12-29", "rows": 21215, "preparation": "Taken from the integrated database of the Social Diagnosis (persons and households) as it stands in the R package Diagnoza (github.com/pbiecek/Diagnoza). Rows: people aged 20 and over with an individual weight in the round of 2015 who answered at least one of the questions on smoking, satisfaction with health, and problems with health. Education is the variable eduk4. Job is the current or last occupation in nine groups. Income is the net income of the household in the last month per equivalent adult, rounded to one zloty. dissatisfied is 1 for the answers rather dissatisfied, dissatisfied and very dissatisfied to the question on the state of one's own health. obese is 1 for a body mass index of 30 or more from stated height and weight. Weights were rounded to two decimals.", "variables": [{"name": "age", "description": "Age in years, 20 and over"}, {"name": "sex", "description": "female or male"}, {"name": "education", "description": "primary (or lower), vocational (basic vocational or lower secondary school), secondary, tertiary (including post-secondary schools)"}, {"name": "job", "description": "Current or last job: managers, professionals, technicians, clerks, service, farmers, craft, operators, elementary. Empty if there was none or it is unknown"}, {"name": "income", "description": "Net household income per month and equivalent adult in zloty. Empty if not known"}, {"name": "dissatisfied", "description": "1 = dissatisfied with the state of one's health, 0 = satisfied"}, {"name": "obese", "description": "1 = body mass index of 30 or more, 0 = below"}, {"name": "smokes", "description": "1 = smokes cigarettes, 0 = does not"}, {"name": "weight", "description": "Individual weight of the round 2015"}]}]})
save("package.json", {"format": "primer-package", "format_version": 5, "id": "measures-of-social-position", "version": "1.0.0", "title": "Measures of social position", "subtitle": "Which measure fits which question, and why the same people look more or less unequal with another one", "field": "Social epidemiology", "language": "en-GB", "created": "2026-12-29",
"learner": {"note": "Reads and writes studies on health inequalities and has used education or income as a measure. Wants to choose measures for a reason and to compare them fairly."},
"minutes": {"explainer": 30, "toy": 18, "case": 10, "quiz": 28, "practice": 45},
"goals": [{"id": "G1", "text": "Say which side of the social position each common measure captures, and when in life it is settled."}, {"id": "G2", "text": "Choose a measure that fits a question and a group of people, and name the people who have no value in it."}, {"id": "G3", "text": "Compare gaps by different measures on the same footing, and name the reasons why they differ."}, {"id": "G4", "text": "Interpret several measures in one model, and judge how a study used them."}],
"prerequisites": [{"term": "Percentage points", "explanation": "The difference of two percentages: from 30 to 20 per cent, there are 10 percentage points."}, {"term": "Correlation", "explanation": "How closely two measures go together, from 0 (not at all) to 1 (perfectly)."}, {"term": "Regression with several variables", "explanation": "Describes an outcome by several variables at once. Each coefficient compares people who are alike in the others."}, {"term": "Odds ratio", "explanation": "Compares how frequent an outcome is in two groups. A value of 1 means no difference, a value below 1 that it is rarer in the first group."}, {"term": "R with data.table (for the practice)", "explanation": "You can run a script and read table[rows, columns, by]. The practice explains the functions in short."}],
"scope": {"includes": ["Education, class, status, income, own judgement, area, index", "When in life each is settled", "Choosing by the reason", "People without a value", "Size of the groups and ranks", "Several measures in one model", "Errors in a measure"], "excludes": [{"topic": "How to build each measure", "reason": "Categories, scales and codes have primers of their own in this section."}, {"topic": "Effects of education or income", "reason": "This needs a causal question and its assumptions. The section on causes of health inequalities begins there."}, {"topic": "Measures for low-income countries", "reason": "Indices of assets and consumption follow the same logic, and the article by Howe and colleagues describes them."}]},
"follow_ups": [{"title": "Measuring education", "why": "Shows how to build categories that mean the same in each generation and country.", "relation": "next_step"}, {"title": "Measuring income", "why": "Turns the income of a household into a measure for its members, and deals with missing answers.", "relation": "next_step"}, {"title": "Indices of socioeconomic status", "why": "Asks when several measures may be joined into one score, and what is lost.", "relation": "next_step"}, {"title": "Slope and relative index of inequality", "why": "Works out the comparison from bottom to top, with intervals.", "relation": "background"}],
"open_points": ["The two glossaries of Galobardes and colleagues (Journal of Epidemiology and Community Health 2006), the standard reference on these measures, were available as abstracts only. The primer rests on the handbook chapter of the International Agency for Research on Cancer and on the paper of Howe, Galobardes and colleagues, which build on them.", "The chapter of the International Agency for Research on Cancer and the chapter of the WHO handbook were read in excerpts.", "The page of the ILO on its classification of occupations was seen in the excerpt of a search.", "In the practice, the intervals of the script for own data treat people as drawn one by one. The survey visited whole households, so true intervals are somewhat wider.", "The minutes are estimated from the length of the texts and the number of questions and steps. Nobody has measured them."]})
p.record([
  ("passed", "check_refs.py confirmed 10 of 10 sources."),
  ("passed_with_notes", "On 29 December 2026, all 30 statements were compared with the passage of their source and are supported. The handbook chapter of the International Agency for Research on Cancer, the chapter of the WHO handbook and the page of the ILO were read as excerpts or through a tool that returns paraphrases, so their wording could not be compared."),
  ("passed", "The figure and the R script of the toy example reproduce the reference cases, which a third calculation in Python gave. The practice ran in an empty session, and the solutions agree with a second calculation and with the lines of the cheat sheet. The questions Q2, Q4, Q11 and Q15 and the shares of the real-world example were calculated again by hand."),
  ("passed_with_notes", "The author wrote the key together with the questions, so this was no blind test. The independent learner answers all questions without the key. The questions in own words have not been marked by a separate agent yet."),
  ("passed", "The validator accepts the package. A script opened the page of the toy example, played its experiments and challenges, and found nothing wider than a window of 320 pixels. The author looked at pictures of the toy example and of both figures.")])
