import sys, json
sys.path.insert(0, "/home/claude/work")
import pack
pack.DAY = "2026-12-30"
D = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/work/v16/draft/occupational-status-and-prestige"
p = pack.Pack(D); X = "Crossref"; PP = "Publisher page"
p.source("S1", "application", True, ["Hensing G", "Müller M", "Ulfsdotter Eriksson Y", "Alexanderson K", "Farrants K"], 2025, "Occupational prestige and future sickness absence and disability pension in women and men: a Swedish nationwide prospective cohort study", "Scandinavian Journal of Public Health", 53, 7, "788-796", "10.1177/14034948241272936", "https://doi.org/10.1177/14034948241272936", used_for="The opening example, and the second study of the real-world example.", registry=X)
p.source("S2", "application", True, ["Nwaru CA", "Berglund T", "Hensing G"], 2021, "Occupational prestige and sickness absence inequality in employed women and men in Sweden: a registry-based study", "BMJ Open", 11, 6, "e050191", "10.1136/bmjopen-2021-050191", "https://doi.org/10.1136/bmjopen-2021-050191", used_for="What happens to a gradient by prestige if education, income and class enter the model, and the real-world example.", registry=X)
p.source("S3", "methods", True, ["Connelly R", "Gayle V", "Lambert PS"], 2016, "A Review of occupation-based social classifications for social survey research", "Methodological Innovations", 9, None, "2059799116638003", "10.1177/2059799116638003", "https://doi.org/10.1177/2059799116638003", read="part", used_for="How prestige scales, status scores and CAMSIS are made, how closely they go together, and advice on choosing one.", registry=X)
p.source("S4", "methods", True, ["Federal Institute for Vocational Education and Training (BIBB)"], 2026, "International Socio-Economic Index of Occupational Status (ISEI)", "BIBB, metadata portal", url="https://metadaten.bibb.de/en/classification/detail/11", read="part", used_for="How ISEI was calculated, on which data, and the ends of the scale.", registry=PP)
p.source("S5", "handbook", True, ["Conway DI", "McMahon AD", "Brown D", "Leyland AH"], 2019, "Measuring socioeconomic status and inequalities", "Reducing social inequalities in cancer: evidence and priorities for research. IARC Scientific Publication No. 168. International Agency for Research on Cancer", pages="29-40", url="https://publications.iarc.who.int/_publications/media/download/5317/8301d5d6df552c8172158edba49bb24de652eb9d.pdf", read="part", used_for="What occupation stands for as a measure of social position: prestige, working conditions, hazards and income.", registry=PP)
p.source("S6", "policy", True, ["Lampert T", "Hoebel J", "Kuntz B", "Müters S", "Kroll LE"], 2018, "Socioeconomic status and subjective social status measurement in KiGGS Wave 2", "Journal of Health Monitoring", 3, 1, "108-125", "10.17886/RKI-GBE-2018-033", "https://pmc.ncbi.nlm.nih.gov/articles/PMC8848843/", used_for="ISEI in the index of the German health surveys.", registry="PubMed")
p.source("S7", "data", True, ["Jann B"], 2019, "iscogen: Stata module to translate ISCO codes", "GitHub", url="https://github.com/benjann/iscogen", used_for="The lists of ISEI-08 and SIOPS-08, copied from its code lists, which go back to files by Harry Ganzeboom. Its help text also describes the two lists of ISEI-08.", registry=PP)
p.source("S8", "data", True, ["Czapiński J", "Panek T"], 2015, "Social Diagnosis 2015. Objective and Subjective Quality of Life in Poland", "Contemporary Economics", 9, 4, None, None, "https://ideas.repec.org/a/wyz/journl/id476.html", read="part", used_for="Data of the practice: the report on the panel study and its public database.", registry=PP)
p.source("S9", "software", False, ["Biecek P"], 2015, "Diagnoza: an R package with the database of the Social Diagnosis", "GitHub", url="https://github.com/pbiecek/Diagnoza", read="part", used_for="Copy of the public database with its code lists, from which the data file was made.", registry=PP)
p.source("S10", "software", False, ["Cimentada J", "Vidal-Lorda G", "Gil-Hernández C", "Smallenbroek O"], 2025, "DIGCLASS: a package to translate between occupational classes in R", "GitHub", url="https://github.com/cimentadaj/DIGCLASS", read="part", used_for="The names of the occupations in the practice, and an R package with keys for readers who want a finished tool.", registry=PP)
p.source("S11", "application", True, ["Hovanec J", "Siemiatycki J", "Conway DI", "Olsson A", "Stücker I", "Guida F", "Jöckel KH", "Pohlabeln H", "Ahrens W", "Brüske I", "Wichmann HE", "Gustavsson P", "Consonni D", "Merletti F", "Richiardi L", "Simonato L", "Fortes C", "Parent ME", "McLaughlin J", "Demers P", "Landi MT", "Caporaso N", "Tardón A", "Zaridze D", "Szeszenia-Dabrowska N", "Rudnai P", "Lissowska J", "Fabianova E", "Field J", "Dumitru RS", "Bencko V", "Foretova L", "Janout V", "Kromhout H", "Vermeulen R", "Boffetta P", "Straif K", "Schüz J", "Kendzia B", "Pesch B", "Brüning T", "Behrens T"], 2018, "Lung cancer and socioeconomic status in a pooled analysis of case-control studies", "PLOS ONE", 13, 2, "e0192999", "10.1371/journal.pone.0192999", "https://doi.org/10.1371/journal.pone.0192999", used_for="A study that repeats its analysis with a second measure.", registry=X)
p.source("S12", "application", False, ["Organisation for Economic Co-operation and Development"], 2013, "Programme for International Student Assessment 2012, data dictionary: variable HISEI", "International Household Survey Network, data catalogue", url="https://catalog.ihsn.org/catalog/5133/variable/F9/V2268?name=hisei", read="part", used_for="Shows which list of ISEI-08 the PISA study uses.", registry=PP)
p.source("S13", "methods", False, ["Ganzeboom HB", "De Graaf PM", "Treiman DJ"], 1992, "A standard international socio-economic index of occupational status", "Social Science Research", 21, 1, "1-56", "10.1016/0049-089X(92)90017-B", "https://doi.org/10.1016/0049-089X(92)90017-B", open=False, read="abstract", used_for="Further reading: the article that introduced ISEI. Only its abstract was read, and it supports no statement.", registry=X)

p.source("S14", "methods", False, ["Oesch D", "Lipps O", "Shahbazian R", "Bihagen E", "Morris K"], 2024, "Occupational Earning Potential: A new measure of social hierarchy applied to Europe", "SocArXiv (working paper, version of 10 October 2024)", None, None, None, "10.31235/osf.io/w9akc", "https://doi.org/10.31235/osf.io/w9akc", read="part", used_for="A critique of ISEI and a scale made from earnings alone. A changed version appeared in the European Sociological Review (2025, doi 10.1093/esr/jcaf035) and was not read.", registry=X)

p.claim("C1", "fact", "The index of socioeconomic status in the health surveys of the Robert Koch Institute adds up points for education, occupation and income, from 1 to 7 for each. The points for the occupation follow its ISEI score, by the job codes of ISCO-08.", [("S6", "Introduction, and section on the index of socioeconomic status")])
p.claim("C2", "number", "Among 2,605,227 people aged 25 to 59 in paid work in Sweden in 2010, sorted into five groups by SIOPS, the share with at least one sick leave of more than 14 days in 2011 to 2013 was 12.5, 16.5, 21.2, 22.8 and 30.3 per cent, from very high to very low prestige.", [("S1", "Abstract and Table II, all people")])
p.claim("C3", "definition", "The Standard International Occupational Prestige Scale (SIOPS) averages ratings of the standing of occupations, which people gave in surveys in about 60 countries.", [("S3", "p. 7"), ("S1", "Methods, Study cohort"), ("S2", "Methods, Occupational prestige")])
p.claim("C4", "fact", "Ratings of prestige differ little between societies and over time, which is called the Treiman constant. Critics say that people differ in their rankings and rate their own occupation higher.", [("S3", "p. 7")])
p.claim("C5", "definition", "The International Socio-Economic Index of occupational status (ISEI) joins the education and the income of the people in an occupation to one score. The version for ISCO-08 rests on data on 198,500 men and women and runs from 11.01 (farmers who grow food for themselves) to 88.96 (judges).", [("S4", "description of ISEI and of ISEI-08"), ("S7", "code list isco08-iseisps")])
p.claim("C6", "definition", "The CAMSIS scales are made from links of friendship and marriage between occupations. Their mean is 50 and their standard deviation 15, and there are often separate scales for countries and for women and men.", [("S3", "pp. 5-7")])
p.claim("C7", "number", "Across 127 occupations of ISCO-08 with three digits, without the armed forces, ISEI and SIOPS correlate with 0.89. Each occupation counts once.", [("S7", "code lists isco08-iseisps and isco08-siops")], "computed", "Correlation coefficient of both lists over the codes from 111 to 962 that do not end in 0.")
p.claim("C8", "definition", "The scores of ISEI are found with an algorithm that makes the indirect link of education with income, by way of the occupation, as strong as possible and the direct link as weak as possible. Age is taken into account.", [("S4", "description of the method")])
p.claim("C9", "fact", "The first ISEI was made from 31 data sets from 16 countries, with men aged 21 to 64 who worked at least 30 hours a week.", [("S4", "description of the data")])
p.claim("C10", "number", "There are two published lists of ISEI for ISCO-08, both from Harry Ganzeboom: one with decimals from 11.01 to 88.96, which PISA uses, and one with whole numbers from 10 to 89. Over 127 occupations, they correlate with 0.96. Nurses and midwives (222) have 68.70 points in the first list and 54 in the second. The largest distance is 28 points.", [("S7", "help text on isei() and iseisps(), and both code lists"), ("S12", "range of the variable HISEI")], "computed", "Both code lists compared over the codes from 111 to 962 that do not end in 0.")
p.claim("C11", "number", "Among 13,762 people aged 25 to 64 in Poland in 2015, the standard deviation is 13.1 points for SIOPS and 21.3 for ISEI. The means are 40.8 and 39.4.", [("S8", "database of 2015"), ("S7", "code lists")], "computed", "Weighted, with the data files of the practice.")
p.claim("C12", "fact", "In the German health survey of children and adolescents, the points for education and for occupation come from the parent with the higher score.", [("S6", "section on the index of socioeconomic status")])
p.claim("C13", "fact", "Measures of social position based on occupations correlate highly with each other, although they come from different theories.", [("S3", "p. 11, note 15")])
p.claim("C14", "interpretation", "The authors of the review advise to use existing and documented measures and to give reasons for the choice, to repeat an analysis with several measures, and to avoid changes that others cannot repeat.", [("S3", "pp. 8-10")])
p.claim("C15", "number", "Among 97,397 employees in Sweden, people in occupations with low prestige had 2.48 times as many days of sick leave as those with high prestige, with age in the model. With survey year, sex, marital status and earlier sick leave as well, it was 2.35, with education and income 1.44, and with occupational class 1.01 (95 per cent interval 0.98 to 1.04).", [("S2", "Results, Table 3")])
p.claim("C16", "fact", "The study followed 97,397 employees aged 25 to 59 from the Swedish Labour Force Survey of 2004, 2007 and 2010 for three years each. The register counts days of sick leave from the 15th day on.", [("S2", "Methods, Study population and design, and Sickness absence")])
p.claim("C17", "fact", "The occupations got their SIOPS score and were divided at the thirds of the sample: 15 to 34 points (low), 35 to 50 (medium) and 51 to 78 (high).", [("S2", "Methods, Occupational prestige")])
p.claim("C18", "number", "Ratios of days of sick leave to men in occupations with high prestige, for low, medium and high prestige. With age in the model: women 6.06, 3.59, 2.93, men 3.60, 2.15, 1. With survey year, marital status, earlier sick leave, education and income: women 2.56, 2.11, 2.38, men 1.93, 1.43, 1. With occupational class, contract, hours and sector as well: women 1.68, 2.01, 2.25, men 1.37, 1.17, 1.", [("S2", "Table 4, age-adjusted model, Model III and Model V")])
p.claim("C19", "interpretation", "The abstract says that women in occupations with high prestige had the highest rates of absence, with a ratio of 2.25.", [("S2", "Abstract, Results")])
p.claim("C20", "fact", "Occupations with high prestige were frequent among people with higher non-manual jobs, tertiary education and an income in the highest quarter.", [("S2", "Results, Descriptive statistics")])
p.claim("C21", "number", "In the analysis of women alone, with all characteristics in the model, those in occupations with low prestige had 1.22 times (1.18 to 1.27) as many days of sick leave as those with high prestige.", [("S2", "Results, Occupational prestige differences in number of sickness absence days")])
p.claim("C22", "fact", "The study had no data on physical workload and on demands, control and support at work. The authors name this as a limit.", [("S2", "Discussion, paragraph on strengths and limits")])
p.claim("C23", "number", "Of the women in occupations with very high, high, medium, low and very low prestige, 19.9, 22.0, 29.0, 28.8 and 35.1 per cent had a sick leave of more than 14 days in 2011 to 2013. Of the men, it was 7.9, 9.9, 13.6, 20.2 and 22.9 per cent.", [("S1", "Table II, women and men")])
p.claim("C24", "fact", "The Social Diagnosis is a panel study of the quality of life in Poland, run by the Council for Social Monitoring with eight rounds from 2000 to 2015. Interviewers visited the households, and the database is public.", [("S8", "report of 2015, method, and website of the study")])
p.claim("C25", "number", "In data on 17,021 people with lung cancer and 20,885 without, the odds ratio among men, with age, study and smoking in the model, was 1.84 (1.61 to 2.09) for the lowest against the highest of four groups of ISEI (10 to 29 against 71 to 90 points) and 1.53 (1.44 to 1.63) for the working class against the salariat of ESeC. Of the men without cancer, 13.5 per cent were in the lowest group of ISEI and 49.4 per cent in the working class.", [("S11", "Abstract, Methods and Table 2")])
p.claim("C26", "number", "Scores in SIOPS-08 and ISEI-08 (list with decimals): farmers with crops and animals (613) 43.53 and 17.79, office clerks (411) 42.09 and 43.33, cleaners (911) 20.00 and 14.64, drivers of heavy lorries and buses (833) 32.91 and 25.71, cooks (512) 30.98 and 24.53, software developers (251) 51.00 and 74.66. With three digits, SIOPS ends at 78.16 and ISEI at 88.70.", [("S7", "code lists isco08-siops and isco08-iseisps")])
p.claim("C27", "number", "In Poland in 2015, 9.5 per cent of the people aged 25 to 64 with a known present or last job were farmers who sell their products (codes 611 to 613).", [("S8", "database of 2015")], "computed", "Weighted, with the data file of the practice: 1,793 of 13,762 people.")
p.claim("C28", "interpretation", "As a measure of social position, occupation reflects prestige, working conditions, hazards at work and income.", [("S5", "Table 4.1, row on occupation")])

p.claim("C29", "interpretation", "Oesch and colleagues criticise that ISEI mixes education, which comes before the occupation, with income, which follows from it. They call this awkward for studies that use education as a variable. Their occupational earning potential uses only the median earnings of full-time employees in an occupation, as a place between 1 and 100 among all full-time earnings, with 50 for the median. It correlates with ISEI-08 at 0.90.", [("S14", "pp. 2-3, 6-7, 11 and 19")])

p.choice("Q1", "core", "G1", "Interviewers ask 2,000 people how much standing 60 occupations have, from 0 to 100. The averages form a scale. What does this scale measure?",
  [("The income that people in these occupations have on average", False, "Nobody was asked about income. A status score would use it."),
   ("How others rate the occupations", True, "Yes. Averages of such ratings are a scale of prestige."),
   ("How content people are with their own work", False, "The interviewers asked about 60 occupations, and not about people's own work."),
   ("The place that people give themselves in society", False, "This is subjective social status. People were asked about occupations.")],
  ["Who gave the numbers, and about what?"],
  "Prestige comes from the judgement of others. People's own schooling, income or contentment do not enter the number.",
  "explainer#idea", ["C3"])
p.choice("Q2", "core", "G1", "A team wants to know whether people whose work is little respected sleep worse. The job codes are known. Which scale answers the question best?",
  [("ISEI, because it contains schooling and income", False, "These are the resources of an occupation. The question is about respect."),
   ("ESeC, because its nine classes describe the contract", False, "Employment relations are another idea, and the classes have no order."),
   ("SIOPS, because it rests on ratings by others", True, "Yes. It is the closest measure of the respect for an occupation, though not of the respect that one person feels."),
   ("Either of them, because all scales go together closely", False, "For farmers and some others, they differ a lot, and exactly there the question could be tested.")],
  ["Which scale asks how others see an occupation?"],
  "The question decides. SIOPS measures the general respect for an occupation. How much respect people meet at their own workplace would need questions of its own.",
  "explainer#disagree", ["C3", "C14"])
p.number("Q3", "core", "G2", "You make a status score. Schooling runs from 8 to 20 years and pay from 1,200 to 6,200 euros in your list. Librarians have 17 years of schooling and 2,700 euros on average. Both count the same, and each runs from 0 to 100. Which score do librarians get? Give one decimal.", 52.5, 0.3, 1,
  [(75, "This is the schooling alone. Take the average with the pay."),
   (30, "This is the pay alone. Take the average with the schooling."),
   (105, "This is the sum. The score is the average of both."),
   (64.3, "You divided by the highest value. The lowest value has to become 0: subtract it first.")],
  ["How far is each value on the way from the lowest to the highest one?", "Schooling: (17 − 8) ÷ (20 − 8) = 75 per cent of the way."],
  "Schooling: 9 ÷ 12 = 75 per cent of the way. Pay: 1,500 ÷ 5,000 = 30 per cent. The average is 52.5.",
  "explainer#recipe", ["C5"])
p.choice("Q4", "core", "G2", "In a status score of schooling and pay, schooling gets more weight than before. Which occupation moves up?",
  [("Pilots, with 14 years of schooling and very high pay", False, "Their pay places them higher than their schooling. They lose."),
   ("Judges, who are first in schooling and in pay", False, "At the top of both, they keep 100 points with any weights."),
   ("Occupations with little schooling and little pay", False, "At the bottom of both, they keep 0 points with any weights."),
   ("Actors, with a long training and low pay", True, "Yes. Their schooling places them higher than their pay, so they gain.")],
  ["For which occupation is the place by schooling higher than the place by pay?"],
  "The weights only move occupations whose two places differ. Who stands higher by schooling than by pay gains if schooling counts more.",
  "explainer#recipe", ["C5", "C8"])
p.number("Q5", "core", "G3", "In a survey, back pain is 0.9 percentage points less frequent with every 10 points of a scale. The standard deviation of the scale is 18 points. How many percentage points is this per standard deviation?", 1.62, 0.02, 2,
  [(0.5, "You divided by 1.8. A standard deviation is a larger step than 10 points, so the number grows."),
   (16.2, "You multiplied by 18. The 0.9 points belong to 10 points of the scale."),
   (0.05, "You divided by 18. The 0.9 points belong to a step of 10 points, and a standard deviation is 1.8 such steps."),
   (0.09, "This is the gradient per point. Multiply it by the standard deviation.")],
  ["How many steps of 10 points are in one standard deviation?"],
  "One standard deviation is 1.8 steps of 10 points: 0.9 × 1.8 = 1.62 percentage points.",
  "explainer#use", ["C11"])
p.choice("Q6", "core", "G3", "In one survey, asthma falls by 2.1 points per standard deviation of scale A (interval 2.9 to 1.3) and by 1.5 points for scale B (2.3 to 0.7). Is the gradient along A steeper?",
  [("No, because the two intervals overlap for the most part", False, "Overlap is no test. The difference can still be clear."),
   ("Open: the difference needs an interval of its own", True, "Yes. Both gradients come from the same people, so each new sample has to give both of them and their difference."),
   ("Yes, because 2.1 is larger than 1.5", False, "Both numbers are estimates from a sample. The difference of 0.6 points could be chance."),
   ("Yes, because both intervals leave out 0", False, "This says that each gradient differs from zero. It does not compare the two.")],
  ["Which number does the question ask about, and what do you know about its uncertainty?"],
  "The number in question is the difference, 0.6 points. Its interval cannot be read from the two others, because both gradients move together from sample to sample.",
  "explainer#use", ["C11"])
p.text("Q7", "core", "G3", "In a coastal region, many people are fishermen: their prestige is in the middle, and their status score is close to the lowest. With ISEI, smoking is 20 points more frequent in the lowest than in the highest fifth, with SIOPS 14 points. A newspaper asks which number is true. What do you answer, and what do you look up in the data?",
  [(2, "Says that both numbers can be right, because the lowest fifth holds other people on each scale: with ISEI, the fishermen belong to it, with SIOPS they do not."),
   (1, "Says what each scale describes (respect for the occupation; schooling and income in it)."),
   (2, "Asks for the smoking and the number of people of the occupations that change their place, above all fishermen, or for the comparison without them.")],
  "Both numbers can be right. The two scales ask different questions, so they put other people into the lowest fifth. With the status score, the fishermen belong to it, because their schooling and income are low. By prestige, they stand in the middle. If many of them smoke, the gap is larger with ISEI. I would look up how many fishermen there are, how many of them smoke, and what both gaps are without them. For the report I would name the scale and show the fishermen on their own.",
  ["Who is in the lowest fifth on each scale?"],
  "A difference between two scales is a hint to a group of people. Look for the large occupations whose places lie far apart.",
  "explainer#disagree", ["C26"])
p.choice("Q8", "core", "G4", "Diabetes falls by 1.8 points per standard deviation of ISEI. With people's own education in the model, it falls by 0.8 points. Which sentence is right?",
  [("Among people with the same education, the gradient is 0.8 points.", True, "Yes. This is the question that the second model answers."),
   ("The inequality by occupational status is only 0.8 points.", False, "The inequality is described by the first number. The second one compares people with the same education."),
   ("Education causes more than half of the gradient.", False, "The models compare groups of people. They do not show causes."),
   ("ISEI measures the occupation badly, because its number has changed.", False, "Education is a part of ISEI by design. A change was to be expected.")],
  ["Which people does the second model compare?"],
  "A status score contains the education of an occupation. With people's own education in the model, a large part of the difference between high and low scores is no longer compared.",
  "explainer#inside", ["C5", "C15"])
p.text("Q9", "core", "G4", "An article compares men in respected professions with men in unskilled jobs. \"After adjustment for education, income, class and working hours, the professionals had 1.3 times as many burnouts.\" In a table, the ratio without any adjustment is 0.7. A friend, a physician, asks whether respect makes people ill. What do you say about the two numbers, and about the question?",
  [(2, "Explains the 0.7: in fact, men in respected professions have burnouts less often."),
   (2, "Explains the 1.3: it compares men who are alike in education, income, class and hours, and few such pairs exist, because these characteristics are part of a respected profession."),
   (1, "Says that neither number shows whether respect makes people ill, and that this would need another kind of study or that other reasons are possible.")],
  "The 0.7 tells what one would see: men in respected professions have fewer burnouts than men in unskilled jobs. The 1.3 answers another question. It compares men with the same education, income, class and working hours. Such men are rare, because a long education and a high income belong to a respected profession. So the 1.3 rests on unusual people and on the assumptions of the model. Neither number shows that respect makes people ill. For this, one would have to follow people whose respect at work changes while the rest stays the same.",
  ["Which men does each of the two numbers compare?"],
  "If a sign turns round after adjustment, first ask who is compared with whom. The answer often lies in characteristics that belong to the exposure itself.",
  "case#model", ["C18", "C20"])
p.number("Q10", "core", "G4", "All groups in a table are compared with men in occupations with high prestige. Women with low prestige have a ratio of 3.5 and women with high prestige of 2.8. How many times as many days of sick leave do women with low prestige have, compared with women with high prestige? Give two decimals.", 1.25, 0.01, 2,
  [(0.8, "You divided the other way round. The question compares low with high prestige."),
   (0.7, "This is the difference. Ratios with the same reference are divided."),
   (9.8, "You multiplied the two ratios. They share a reference, so divide them.")],
  ["Both ratios have the same number below the line."],
  "3.5 ÷ 2.8 = 1.25. The common reference cancels out.",
  "case#numbers", ["C18"])
p.choice("Q11", "core", "G2", "Two articles use ISEI-08. In one, nurses have 69 points, in the other 54. What is the most likely reason?",
  [("One of the teams used the older codes of ISCO-88.", False, "Then the article would name ISEI-88. Both say ISEI-08."),
   ("Nurses earn more in one of the two countries.", False, "The lists are international. A country does not change the score."),
   ("The teams used the two published lists of ISEI-08.", True, "Yes. One list has decimals, the other whole numbers, and they differ a lot for some occupations."),
   ("One of the two teams has made an error in its calculation.", False, "Possible, but the scores come from a list, and two lists exist.")],
  ["Where do the scores come from?"],
  "Both lists come from the same author and agree for most occupations. A report that names the list spares its readers this riddle.",
  "explainer#recipe", ["C10"])
p.choice("Q12", "core", "G1", "An electrician earns twice as much as other electricians. Which ISEI score does he get?",
  [("A higher one, because of his income", False, "The income of one person plays no role. The list has one score for the occupation."),
   ("The same as all other electricians", True, "Yes. The score belongs to the occupation and is looked up by the job code."),
   ("The average of his income and of the occupation's score", False, "Nothing is averaged for a single person."),
   ("None, because his income does not fit the occupation", False, "Everybody with a job code gets a score.")],
  ["From where does a person get the score?"],
  "ISEI describes occupations. Differences within an occupation stay invisible, which is a reason to measure income as well if it is part of the question.",
  "explainer#idea", ["C5"])
p.choice("Q13", "refresh", "G1", "Which statement fits ISEI and does not fit SIOPS?",
  [("It uses the job codes of ISCO.", False, "Both do."),
   ("Priests get a high score if many people respect them.", False, "This describes prestige, so it fits SIOPS."),
   ("It gives everybody in an occupation the same number.", False, "This holds for both scales."),
   ("Its scores come from data on schooling and income.", True, "Yes. SIOPS comes from ratings of standing.")],
  ["What are the two scales made from?"],
  "Both scales give a number to each job code. They differ in what the number is made from.",
  "explainer#summary", ["C3", "C5"])
p.number("Q14", "refresh", "G2", "On a way from 0 to 100, social workers stand at 80 for schooling and at 20 for pay. In a status score, schooling counts twice as much as pay. Which score do they get?", 60, 0.5, 0,
  [(50, "Here, both count the same. Schooling has to count twice."),
   (40, "Here, pay counts twice. It is the other way round."),
   (180, "This is the sum 2 × 80 + 20. Divide it by the three parts.")],
  ["There are three parts: two of schooling and one of pay."],
  "(2 × 80 + 20) ÷ 3 = 60.",
  "explainer#recipe", ["C5"])
p.number("Q15", "refresh", "G3", "A prestige scale has a mean of 42 and a standard deviation of 12 points in a survey. Musicians have 45 points on it. How many standard deviations above the mean is this? Give two decimals.", 0.25, 0.01, 2,
  [(3, "This is the distance in points. Divide it by the standard deviation."),
   (3.75, "You divided the score itself. Subtract the mean first."),
   (4, "You divided the other way round.")],
  ["First the distance from the mean, then its size in standard deviations."],
  "(45 − 42) ÷ 12 = 0.25 standard deviations.",
  "explainer#use", ["C11"])
p.choice("Q16", "refresh", "G4", "With income in the model, a gradient of poor health by ISEI disappears. What may a report conclude?",
  [("Occupational status plays no role for health.", False, "The first model still shows the gradient, and income is part of the score."),
   ("Among people with equal income, no gradient by ISEI is visible.", True, "Yes. This is what the model compares, and no more."),
   ("Income is the cause of the gradient by occupational status in this population.", False, "The model describes. It does not show a cause."),
   ("ISEI should not have been used in this study.", False, "It was a fair choice for the first question. The second model asks another one.")],
  ["Whom does the second model compare?"],
  "Each model answers one question. A report should print both and say which one describes the inequality.",
  "explainer#inside", ["C5", "C15"])

c = p.check
p.task("second-list", "The other list", "G2",
  ["Which column of scales holds the other list, and which function brings scores to standard deviations?",
   "The first blank is a lookup like the ones for isei and siops. The formula is the one of the first gradient with another score.",
   "In a lookup, i. stands before the name of the column in scales. standardise() needs the scores and the weights."],
  [c("Gradient with the other list", "gradient_whole", "a number `gradient_whole` in percentage points", -2.319512, 0.01, [(-2.223431, "This is the gradient with the first list. Use whole_z."), (-0.1409163, "This is the gradient per point. Standardise the scores first."), (-3.686642, "Sex and age are missing in the model."), (-2.407293, "The weights are missing in the model.")]),
   c("Lower limit, this list minus the other", "limits_lists[[1]]", "two numbers in `limits_lists`, the lower one first", -0.285, 0.07, [(-1.76, "Sex and age are missing in the model of the other list.")]),
   c("Upper limit, this list minus the other", "limits_lists[[2]]", "two numbers in `limits_lists`, the lower one first", 0.093, 0.07, [(-1.17, "Sex and age are missing in the model of the other list.")])],
  "The gradient is −2.3 points per standard deviation, close to the −2.2 points of the first list. The interval of the difference runs from about −0.3 to 0.1 points, so for this question the choice of the list hardly changes the result. It can do so for others: in a study on nurses, 15 points lie between the two lists. A report names the list, so that others can repeat the analysis.",
  ["C10"])
p.task("education", "People with the same education", "G4",
  ["What is the average score of a level, and which additional variable does the second model need?",
   "The first blank is a weighted mean of isei_z. The formula gets education as one more variable. R makes a column for each level but one.",
   "Write the outcome on the left of ~ and the four variables on the right, with + between them, and isei_z first."],
  [c("Distance between primary and tertiary education", "distance", "a number `distance` in standard deviations", 1.8060002, 0.0005, [(-1.8060002, "The sign is turned round: tertiary minus primary."), (38.519621, "These are points of ISEI. Use isei_z."), (1.804955, "The weights are missing.")]),
   c("Gradient among people with the same education", "with_education", "a number `with_education` in percentage points", -0.9484899, 0.005, [(-2.223431, "This model does not contain education yet."), (-1.050888, "This is the gradient along prestige. Use isei_z."), (-0.009484899, "This is a share. Give percentage points.")]),
   c("Lower limit of this gradient", "limits_education[[1]]", "two numbers in `limits_education`, the lower one first", -2.03, 0.3, [(-3.03, "This is a limit for the gradient without education. Put education into the formula.")]),
   c("Upper limit of this gradient", "limits_education[[2]]", "two numbers in `limits_education`, the lower one first", 0.12, 0.3, [(-1.42, "This is a limit for the gradient without education. Put education into the formula.")])],
  "Primary and tertiary education lie 1.8 standard deviations apart on the status score, and half of all variation in the score lies between the four levels. No wonder: schooling is one of its two ingredients. With education in the model, the gradient falls from −2.2 to −0.9 points, with an interval from about −2.0 to 0.1. This number compares people with the same education in occupations of different status. For the size of the inequality along the occupations, −2.2 is the answer. Neither number says that education or occupation makes people healthy.",
  ["C5", "C15"])
p.task("no-farmers", "Without the farmers", "G3",
  ["Which rows stay, and which function gives both gradients and their difference?",
   "Make a table without the codes 611 to 613 and give it to gradients(). For the interval, repeat the step with new samples, now with the households of the new table.",
   "setkey() has to be used on the new table as well. The limits come from the row of the draws that is called difference, with quantile() and the two probabilities 0.025 and 0.975."],
  [c("Gradient along the status score", "gradient_isei", "a number `gradient_isei` in percentage points", -2.276002, 0.005, [(-2.223431, "This is the gradient with the farmers."), (43.37239, "These are the farmers alone. Leave them out."), (-2.256243, "You standardised again. Keep isei_z as it is, so that the unit stays the same.")]),
   c("Gradient along prestige", "gradient_siops", "a number `gradient_siops` in percentage points", -2.305020, 0.005, [(-2.210153, "This is the gradient with the farmers."), (-2.416906, "You standardised again. Keep siops_z as it is, so that the unit stays the same.")]),
   c("Lower limit of the difference", "limits[[1]]", "two numbers in `limits`, the lower one first", -0.35, 0.12, [(-3.1, "This is a limit of a single gradient. Take the row difference.")]),
   c("Upper limit of the difference", "limits[[2]]", "two numbers in `limits`, the lower one first", 0.40, 0.12, [(-1.4, "This is a limit of a single gradient. Take the row difference.")])],
  "Both gradients are −2.3 points without the farmers, and their difference lies between about −0.35 and 0.4. So the farmers change next to nothing here, although they are nearly a tenth of the people. The reason is their health: 25 per cent of them are dissatisfied. The line of all other people along the status score expects just as many at the farmers' place and age. Somebody who stands on the line does not turn it. Along prestige, one would expect 22 per cent, so farmers lie above that line. But they stand close to the middle of the scale, where a group hardly turns a line. A report could say: \"Along both scales, dissatisfaction with health was 2.2 points less frequent per standard deviation (95 per cent interval 1.4 to 3.0 for both). Without farmers, the results were nearly the same.\"",
  ["C26", "C27"])
for x in p.C: x["checked"] = "2026-12-30"
p.write(["data.table"])
def save(n, d): open(D + "/" + n, "w").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
save("practice/data.json", {"files": [
 {"file": "data/people.csv", "title": "Social Diagnosis, Poland 2015, people aged 25 to 64 with their present or last job", "source": "S8", "licence": "Its makers call the database public and free of charge. No written licence was found. Source: Council for Social Monitoring (2015), Social Diagnosis: integrated database, www.diagnoza.com, copied from the R package Diagnoza on 29 December 2026, a selection of rows and columns.", "retrieved": "2026-12-29", "rows": 13762,
  "preparation": "Taken from the integrated database of the Social Diagnosis as it stands in the R package Diagnoza (github.com/pbiecek/Diagnoza). Rows: people aged 25 to 64 with a weight in the round of 2015 (14,427). Left out: 592 without a code for the present or last job, 56 without an answer on satisfaction with health, 17 without a level of education. The codes are those of the Polish version of ISCO-08. People with codes that exist only there (227, 228, 229, 244, 743 and 939) got the group with two digits. dissatisfied is 1 for the answers 4 to 6 on satisfaction with one's own health (hp63_04, from 1, very satisfied, to 6, very dissatisfied) and 0 for 1 to 3. education has the four levels of the database (eduk4_2015). The households have new numbers. Of the people aged 25 to 64 in the households, 29 per cent of the men and 18 per cent of the women (with weights) were not interviewed and are missing here.",
  "variables": [{"name": "household", "description": "Number of the household, the same for all its members"}, {"name": "sex", "description": "female or male"}, {"name": "age", "description": "Age in years"}, {"name": "education", "description": "primary (or less), vocational, secondary, tertiary"}, {"name": "job", "description": "Occupation, ISCO-08 with three digits; for people without work the last one"}, {"name": "works", "description": "1 has work, 0 has no work"}, {"name": "dissatisfied", "description": "1 = rather to very dissatisfied with the state of their health, 0 = rather to very satisfied"}, {"name": "weight", "description": "Weight for the people who were interviewed (waga_2015_ind), rounded to three decimals. It makes them resemble the population of Poland"}]},
 {"file": "data/scales.csv", "title": "ISEI-08 and SIOPS-08 for ISCO-08 with three digits", "source": "S7", "licence": "MIT licence, copyright 2019 Ben Jann. Copied from the code lists isco08-iseisps, isco08-isei and isco08-siops of the Stata module iscogen, which go back to files by Harry Ganzeboom. Names of the occupations: R package DIGCLASS.", "retrieved": "2026-12-30", "rows": 183,
  "preparation": "The rows of the three code lists whose code with four digits ends in 0, shortened to three digits and joined by the code. The names come from the R package DIGCLASS (github.com/cimentadaj/DIGCLASS), file labels/isco08.csv.",
  "variables": [{"name": "job", "description": "ISCO-08 with three digits; a zero in the third place stands for a group with two digits"}, {"name": "occupation", "description": "Name of the occupation"}, {"name": "isei", "description": "ISEI-08, list with decimals"}, {"name": "isei_whole", "description": "ISEI-08, list with whole numbers"}, {"name": "siops", "description": "SIOPS-08, prestige"}]}]})
save("package.json", {"format": "primer-package", "format_version": 5, "id": "occupational-status-and-prestige", "version": "1.0.0", "title": "Occupational status and prestige", "subtitle": "How an occupation gets a number, what two well-known scales measure, and whether the choice changes a health gradient", "field": "Social epidemiology", "language": "en-GB", "created": "2026-12-30",
"learner": {"note": "Knows how jobs are sorted into classes. Has met ISEI or a prestige score in articles or in an index and wants to know what the number says and how to use it."},
"minutes": {"explainer": 32, "toy": 18, "case": 14, "quiz": 28, "practice": 50},
"goals": [{"id": "G1", "text": "Say what a prestige scale and a status score measure, and choose the one that fits a question."}, {"id": "G2", "text": "Make a simple status score by hand, and say what the choice of its ingredients and of a list changes."}, {"id": "G3", "text": "Describe health along a scale per standard deviation, compare two scales with an interval, and find the occupations on which they disagree."}, {"id": "G4", "text": "Judge studies that adjust a gradient by status or prestige for education, income or class."}],
"prerequisites": [{"term": "Percentage point", "explanation": "The unit of a difference between two percentages. From 20 to 30 per cent is 10 percentage points."}, {"term": "Standard deviation", "explanation": "The typical distance of single values from their mean. In many distributions, about two thirds of the values lie within one standard deviation of the mean."}, {"term": "Regression coefficient", "explanation": "How much the outcome changes on average if a variable is one unit higher and the other variables in the model stay the same."}, {"term": "95 per cent interval and bootstrap", "explanation": "The interval is a range that shows how much an estimate from a sample can differ by chance. The bootstrap of the practice finds it: it draws many new samples from the people of the study and repeats the calculation."}, {"term": "Correlation", "explanation": "How closely two numbers go together, from −1 over 0 (no straight link) to 1."}, {"term": "R with data.table (for the practice)", "explanation": "You can run a script and read table[rows, columns, by]. The practice explains the other functions in short before they are needed."}],
"scope": {"includes": ["Prestige from ratings, a status score from schooling and income", "A simple status score by hand", "Gradients per point and per standard deviation", "Occupations on which the scales disagree", "Adjusting a status score for its own ingredients"], "excludes": [{"topic": "Classes of occupations", "reason": "They are groups without an order and have a primer of their own."}, {"topic": "One index from education, income and occupation of a person", "reason": "This joins several measures in one number, which is the topic of the primer on indices of socioeconomic status."}, {"topic": "The place that people give themselves in society", "reason": "Subjective social status is asked from the person and has a primer of its own."}, {"topic": "Whether respect or status changes health", "reason": "This is a causal question. It needs a design for it, and this primer describes."}]},
"follow_ups": [{"title": "Indices of socioeconomic status", "why": "Joins the status of the occupation with education and income, and asks what one number can still say.", "relation": "next_step"}, {"title": "Subjective social status", "why": "Asks people themselves where they stand, in place of rating their occupation.", "relation": "alternative"}, {"title": "Occupational class", "why": "Sorts the same job codes into groups by employment relations.", "relation": "alternative"}, {"title": "Stress at work", "why": "Looks at what differs between jobs from day to day.", "relation": "background"}],
"open_points": ["The review by Connelly and colleagues and the page of the BIBB on ISEI were read through a tool that returns paraphrases. The handbook chapter on cancer and the working paper on the occupational earning potential were read in the same way. The documentation of PISA was seen for one variable only.", "The original article on ISEI (1992) was not available in full. Only its abstract was read, and no statement rests on it. The working paper on the occupational earning potential says that ISEI-08 rests on the income of households. This was not checked in the documentation of ISEI-08.", "Two lists of ISEI-08 are in use. The help of the module iscogen says that it is unclear which one is to be preferred. The primer uses the one with decimals, because PISA uses it.", "The explanation why two analyses of the Swedish study contradict each other for women is a reading by the author of the primer. The article does not discuss it.", "The codes of the practice are those of the Polish version of ISCO-08. For people without work, it is the last job. 592 people without a known job were left out.", "The file of the practice does not tell how the households were drawn, so its intervals treat them as a simple random sample.", "The minutes are estimated from the length of the texts and the number of questions and steps. Nobody has measured them."]})
if "--record" in sys.argv: exec(open("/home/claude/work/v16/p/osp/record.py").read())
