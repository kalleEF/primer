import sys, json
sys.path.insert(0, "/home/claude/work")
import pack
pack.DAY = "2026-12-29"
D = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/work/v16/draft/measuring-income"
p = pack.Pack(D); X = "Crossref"; PP = "Publisher page"
p.source("S1", "handbook", True, ["Canberra Group"], 2011, "Canberra Group Handbook on Household Income Statistics", "United Nations Economic Commission for Europe, 2nd edition", url="https://digitallibrary.un.org/record/719970/files/Canberra_Group_Handbook_2nd_edition.pdf", read="part", used_for="Definitions of income, equivalence scales, the person as the unit, reference periods.", registry=PP)
p.source("S2", "policy", True, ["Eurostat"], 2021, "Glossary: Equivalised disposable income", "Statistics Explained", url="https://ec.europa.eu/eurostat/statistics-explained/SEPDF/cache/2129.pdf", read="part", used_for="The steps from the income of a household to the income of its members, and the weights of the modified OECD scale.", registry=PP)
p.source("S3", "application", True, ["Lampert T", "Hoebel J", "Kroll LE"], 2019, "Social differences in mortality and life expectancy in Germany. Current situation and trends", "Journal of Health Monitoring", 4, 1, "3-14", "10.25646/5872", "https://pmc.ncbi.nlm.nih.gov/articles/PMC8848850/", used_for="The opening numbers and the real-world example.", registry="OpenAlex")
p.source("S4", "methods", True, ["Karvonen S", "Moisio P", "Vepsäläinen K", "Ollonqvist J"], 2021, "Assessing health gradient with different equivalence scales for household income – A sensitivity analysis", "SSM - Population Health", 15, None, "100892", "10.1016/j.ssmph.2021.100892", "https://doi.org/10.1016/j.ssmph.2021.100892", used_for="How a link between income and health changes with the scale.", registry=X)
p.source("S5", "methods", False, ["Angel S", "Heuberger R", "Lamei N"], 2018, "Differences Between Household Income from Surveys and Registers and How These Affect the Poverty Headcount: Evidence from the Austrian SILC", "Social Indicators Research", 138, 2, "575-603", "10.1007/s11205-017-1672-7", "https://doi.org/10.1007/s11205-017-1672-7", used_for="What changes if incomes come from registers in place of interviews.", registry=X)
p.source("S6", "application", False, ["Rehnberg J", "Fritzell J"], 2016, "The shape of the association between income and mortality in old age: A longitudinal Swedish national register study", "SSM - Population Health", 2, None, "750-756", "10.1016/j.ssmph.2016.10.005", "https://doi.org/10.1016/j.ssmph.2016.10.005", used_for="The curve between income and mortality.", registry=X)
p.source("S7", "methods", False, ["Howe LD", "Galobardes B", "Matijasevich A", "Gordon D", "Johnston D", "Onwujekwe O", "Patel R", "Webb EA", "Lawlor DA", "Hargreaves JR"], 2012, "Measuring socio-economic position for epidemiological studies in low- and middle-income countries: a methods of measurement in epidemiology paper", "International Journal of Epidemiology", 41, 3, "871-886", "10.1093/ije/dys037", "https://doi.org/10.1093/ije/dys037", used_for="Income asked from one member of the household.", registry=X)
p.source("S8", "handbook", True, ["Conway DI", "McMahon AD", "Brown D", "Leyland AH"], 2019, "Measuring socioeconomic status and inequalities", "Reducing social inequalities in cancer: evidence and priorities for research. IARC Scientific Publication No. 168. International Agency for Research on Cancer", pages="29-40", url="https://publications.iarc.who.int/_publications/media/download/5317/8301d5d6df552c8172158edba49bb24de652eb9d.pdf", read="part", used_for="Income as a measure of social position: strengths and weaknesses.", registry=PP)
p.source("S9", "application", True, ["Kyriopoulos I", "Machado S", "Papanicolas I"], 2024, "Wealth‐related inequalities in self‐reported health status in the United States and 14 high‐income countries", "Health Services Research", 59, 6, "e14366", "10.1111/1475-6773.14366", "https://doi.org/10.1111/1475-6773.14366", used_for="Why wealth is used for older people.", registry=X)
p.source("S10", "application", True, ["Rattay P", "Beese F", "Sperlich S", "Dragano N", "Michalski N"], 2026, "Poverty and health – does parenthood matter? Trends in income inequality in self-rated health among parents and non-parents in Germany from 2009 to 2024", "BMC Public Health", 26, 1, "1518", "10.1186/s12889-026-27495-x", "https://doi.org/10.1186/s12889-026-27495-x", used_for="The line of 60 per cent of the median, and how the Robert Koch Institute fills in missing incomes.", registry=X)
p.source("S11", "application", True, ["Hernandez D", "Schlander M"], 2021, "Income loss after a cancer diagnosis in Germany: An analysis based on the socio‐economic panel survey", "Cancer Medicine", 10, 11, "3726-3740", "10.1002/cam4.3913", "https://doi.org/10.1002/cam4.3913", used_for="How illness lowers income.", registry=X)
p.source("S12", "data", True, ["Czapiński J", "Panek T"], 2015, "Social Diagnosis 2015. Objective and Subjective Quality of Life in Poland", "Contemporary Economics", 9, 4, None, None, "https://ideas.repec.org/a/wyz/journl/id476.html", read="part", used_for="Data of the practice: the report on the panel study and its public database.", registry=PP)
p.source("S13", "software", True, ["Biecek P"], 2015, "Diagnoza: an R package with the database of the Social Diagnosis", "GitHub", url="https://github.com/pbiecek/Diagnoza", read="part", used_for="Copy of the public database with its code lists, from which the data file was made.", registry=PP)
p.source("S14", "methods", True, ["Lampert T", "Hoebel J", "Kuntz B", "Müters S", "Kroll LE"], 2018, "Socioeconomic status and subjective social status measurement in KiGGS Wave 2", "Journal of Health Monitoring", 3, 1, "108-125", "10.17886/RKI-GBE-2018-033", "https://pmc.ncbi.nlm.nih.gov/articles/PMC8848843/", used_for="Estimating a missing income from education, occupation and region.", registry="OpenAlex")

p.claim("C1", "number", "Mean life expectancy at birth in Germany by income in per cent of the median, 1992 to 2016. Below 60: women 78.4 and men 71.0 years. 60 to below 80: 79.7 and 73.3. 80 to below 100: 80.7 and 75.2. 100 to below 150: 82.1 and 76.0. 150 and more: 82.8 and 79.6. Between the outer groups, this is 4.4 years among women and 8.6 among men.", [("S3", "Table 1, and Results")])
p.claim("C2", "definition", "Disposable income is the sum of all monetary incomes that the members of a household receive from any source, minus the taxes and social contributions that they pay.", [("S2", "steps of the calculation"), ("S1", "p. 17, disposable income")])
p.claim("C3", "definition", "The modified OECD scale counts the first adult as 1.0, the second and each further person aged 14 or older as 0.5, and each child under 14 as 0.3. The income is divided by the sum, and the result is attributed equally to each member of the household.", [("S2", "steps of the calculation"), ("S1", "pp. 68-70")])
p.claim("C4", "number", "Needs of one adult, two adults, and two adults with two children: 1, 1 and 1 with total household income, 1, 1.4 and 2.0 with the square root, 1, 1.5 and 2.1 with the modified OECD scale, 1, 2 and 4 with income per head.", [("S1", "Table 6.1")])
p.claim("C5", "position", "According to the Canberra Group, no single standard for equivalence scales has emerged, and the OECD recommends none for general use. The choice affects comparisons of poverty and inequality between countries.", [("S1", "pp. 68-70")])
p.claim("C6", "fact", "In statistics of income by person, every member of a household gets its characteristics and counts once. A person in a household of four counts as much as a person in a household of two.", [("S1", "pp. 65 and 72")])
p.claim("C7", "definition", "By the definition of the European Union, people are at risk of poverty if they have less than 60 per cent of the median equivalised income of the national population.", [("S10", "Methods, income"), ("S3", "Methodology")])
p.claim("C8", "fact", "In a register study of 801,017 people in Sweden, the link between income and mortality was curved, for the income at the ages 50 to 60 and for the one at 65 to 75. Mortality fell less and less as income increased.", [("S6", "Abstract, and Results")])
p.claim("C9", "fact", "Karvonen and colleagues tried 121 combinations of weights for further adults and children with data of 2017 from Finland. The larger the weights, the larger the difference in perceived health per 1,000 euros of equivalised income. The coefficient was 0.007 with total household income and 0.027 with income per head.", [("S4", "Analysis, and Table 3")])
p.claim("C10", "fact", "Analyses that add up the incomes of several people assume that all members of the household share equally. The handbook notes that this may not be entirely valid.", [("S1", "p. 64")])
p.claim("C11", "number", "Often one person answers for the income of the household. In a study in Malawi, what a husband reported as his wife's income agreed with her own report in 6 per cent of the households.", [("S7", "section on income")])
p.claim("C12", "fact", "An income over a full year covers the variation between the seasons, but it is harder to recall and may not fit the household at the time of the interview. The current income is more recent and fits the period of most other questions.", [("S1", "pp. 27-28")])
p.claim("C13", "position", "Kyriopoulos and colleagues argue that wealth reflects financial security and social position better than income, above all among older people. Wealth buffers a temporary loss of income, and people in retirement can live on it.", [("S9", "Introduction")])
p.claim("C14", "position", "According to the Canberra Group, household income is the most important determinant of economic well-being for most people. The handbook also recommends a look at wealth and consumption.", [("S1", "pp. 2-4")])
p.claim("C15", "number", "In Austria in 2010, 12.2 per cent of the people were at risk of poverty by incomes from interviews. With incomes from registers, the share was 2.5 to 3 percentage points higher.", [("S5", "section on poverty rates, and Fig. 3")])
p.claim("C16", "number", "In Germany, incomes from work fell by 26 to 28 per cent within the year in which a diagnosis of cancer was reported. The loss lasted for two years and was no longer seen after four years.", [("S11", "Abstract, and Conclusion")])
p.claim("C17", "fact", "In its health surveys, the Robert Koch Institute fills in missing incomes with estimates from a regression. In the survey of children, the estimates used the age, education and occupation of the parents and the mean income of the region.", [("S14", "section on income"), ("S10", "Methods, income")])
p.claim("C18", "number", "The analysis used 83,287 participants of the Socio-Economic Panel between 1992 and 2016, of whom 4,193 died during this time.", [("S3", "Methodology")])
p.claim("C19", "fact", "Relative risks of dying by income group came from regression models with the survey. They were then applied to the official life tables of Germany.", [("S3", "Methodology")])
p.claim("C20", "definition", "The article uses the new OECD scale. Every further person aged 15 or older counts 0.5, and every child under 15 counts 0.3 of the head of the household.", [("S3", "Methodology")])
p.claim("C21", "number", "The median net equivalised income was 1,495 euros. Less than 60 per cent of it means less than 897 euros, and the line of 150 per cent stands at 2,243 euros.", [("S3", "Methodology")])
p.claim("C22", "fact", "The study used the income at the beginning of each period of observation.", [("S3", "Discussion")])
p.claim("C23", "fact", "Life expectancy increased more in the middle and highest income groups than in the lowest, so the gap may have widened. The authors could not test this statistically, because the number of cases was small.", [("S3", "Results on trends, and Discussion")])
p.claim("C24", "fact", "People in poor health drop out of such surveys more often, and since 2009 nobody has followed up systematically who has died. Mortality may therefore be underestimated.", [("S3", "Discussion")])
p.claim("C25", "fact", "The Social Diagnosis is a panel study of the quality of life in Poland, run by the Council for Social Monitoring with eight rounds from 2000 to 2015. Interviewers visited the households, and the database is public.", [("S12", "report of 2015, method, and website of the study")])
p.claim("C26", "definition", "In the round of 2015, the households were asked for their net income of the previous month in zloty.", [("S13", "code list, variable hl1")])
p.claim("C27", "fact", "Health has an influence on the level of income. The chapter names this reverse direction as a weakness of income as a measure of social position.", [("S8", "section on income")])

p.number("Q1", "core", "G1", "A couple lives with three children aged 3, 7 and 15. The household has 4,200 euros net a month. Which income counts for each member with the modified OECD scale? Give whole euros.", 1615, 1, 0,
  [(1750, "You counted all three children with 0.3. The one of 15 counts 0.5."),
   (840, "This is income per head. The scale lets the members share a part."),
   (1878, "This is the square root of 5. The question asks for the modified OECD scale."),
   (1909, "You counted 2.2 persons. Add up again: 1, then 0.5 twice, then 0.3 twice.")],
  ["From which age on does a child count like an adult?"],
  "The household counts for 1 + 0.5 + 0.5 + 0.3 + 0.3 = 2.6 single persons. The child of 15 counts like an adult. 4,200 ÷ 2.6 = 1,615 euros.",
  "explainer#scale", ["C3"], unit="euros")
p.choice("Q2", "core", "G1", "A study sorts people by the total income of their household and divides by nothing. What does it assume?",
  [("Five people live as cheaply as one.", True, "Yes. Without a division, a second person costs nothing."),
   ("Every further person needs as much as the first one.", False, "This is the assumption behind income per head."),
   ("Large households have more income than small ones.", False, "This is often true, but nobody has to assume it."),
   ("All members of a household earn the same.", False, "Who earns the money plays no role for any of the rules.")],
  ["What does a second person cost if nothing is divided?"],
  "Total income gives a person in a household of five the same place as somebody who lives alone on the same sum. This would be right if everything could be shared. Heating comes close to it, and food does not.",
  "explainer#scale", ["C4"])
p.choice("Q3", "core", "G2", "In a country, the incomes of the richest tenth double. Nobody else's income changes. What happens to the share of people below 60 per cent of the median?",
  [("It stays the same.", True, "Yes. The median belongs to the person in the middle, and this income has not changed."),
   ("It rises, because the distance to the top has grown.", False, "The distance has grown, but the line follows the middle and not the top."),
   ("It rises, because the average income is higher.", False, "The average rises. The line uses the median, which does not move."),
   ("It falls, because the country has become richer.", False, "Nobody at the bottom has more money, and the line has not moved.")],
  ["Whose income is the median?"],
  "The line depends on the income of the person in the middle. If only the top moves, the median and the line stay. The mean income rises, and so do measures of inequality that look at the whole row. One number never tells everything about a distribution.",
  "explainer#position", ["C7"])
p.number("Q4", "core", "G2", "Seven people have equivalised incomes of 700, 900, 1,300, 1,500, 1,800, 2,400 and 6,100 euros. Below which income does somebody count as at risk of poverty? Give whole euros.", 900, 1, 0,
  [(1260, "You took 60 per cent of the mean, 2,100 euros. The line uses the median."),
   (750, "This is half of the median. The line stands at 60 per cent."),
   (1500, "This is the median itself."),
   (780, "You took 60 per cent of 1,300. Count again: which income stands in the middle of seven?")],
  ["Which income stands in the middle of the row?"],
  "The median is 1,500 euros, the fourth of seven incomes. 60 per cent of it are 900 euros. Only the person with 700 euros lies below, because 900 is not less than 900. The mean would be 2,100 euros, pulled up by one high income.",
  "explainer#position", ["C7"], unit="euros")
p.choice("Q5", "core", "G3", "In a health survey, asthma is most frequent among children. A team first uses the modified OECD scale, then income per head. What happens to asthma in the lowest fifth?",
  [("It becomes more frequent, because more children enter this fifth.", True, "Yes. Per head, households with children move down, and they bring asthma with them."),
   ("It becomes rarer, because this happened with poor health in the explainer.", False, "There, older people were ill. The direction depends on who has the illness."),
   ("It stays the same, because nobody gets asthma from a calculation.", False, "Nobody gets ill, but other people form the lowest fifth."),
   ("It becomes rarer, because larger households share more.", False, "Income per head assumes that nothing is shared, so large households move down.")],
  ["Which households move down if each person counts fully?"],
  "Income per head divides by the number of people. Households with children lose places, and people who live alone gain some. So the lowest fifth holds more children. An illness of children becomes more frequent there, an illness of old age rarer.",
  "explainer#bottom", ["C4", "C6"])
p.choice("Q6", "core", "G3", "Study A finds a gap in poor health of 6 points between the lowest and the highest income fifth, study B one of 14 points in another country. Study A used income per head, study B the square root of household size. What follows?",
  [("The rules have to agree before the gaps are compared.", True, "Yes. The same data can give very different gaps under these two rules."),
   ("Health is more unequal in the country of study B.", False, "This may be so, but the rules alone can produce such a difference."),
   ("Health is more unequal in the country of study A.", False, "Nothing in the numbers points to this."),
   ("Study A made a mistake, because income per head is never used.", False, "Income per head is a rule like others. It assumes that nothing is shared.")],
  ["How would the gap of study B look with the rule of study A?"],
  "Income per head moves large households down and people who live alone up. If illness is frequent among older people who live alone, the gap shrinks by this alone. Ask one of the teams for a calculation with the other rule.",
  "explainer#bottom", ["C5"])
p.text("Q7", "core", "G4", "A study of people aged 70 and older measures social position by the net household income of the last month. What does this number miss at this age? Suggest what the study should ask in addition, and give a reason.",
  [(2, "Names wealth: savings, or a home of one's own, which can make people with the same pension live very differently."),
   (1, "Names a second gap, for example the position during working life, the income over many years, or care costs."),
   (2, "Suggests a concrete question, such as whether the household owns its home, the size of its savings, or education and last job, and gives a reason.")],
  "Two widows with the same pension can live very differently: one pays rent, the other owns her house and has savings for hard times. The income of one month does not show this. It also says little about the decades before retirement. I would ask whether the household owns its home and how many months it could live on its savings, because wealth cushions a loss. The last job and education would show the position during working life.",
  ["What can older people live on besides their pension?"],
  "Income stays useful at this age, because most people live on a pension. Wealth becomes more important than among young adults, and education is known for nearly everybody and no longer changes. A study with two measures can show whether they tell the same story.",
  "explainer#limits", ["C13", "C14"])
p.text("Q8", "core", "G4", "In a survey with 2,000 people, 240 do not state their income. The report says: \"People without information on income were excluded.\" It then compares fifths of the other 1,760. What do you want to know before you trust the comparison, and what would you ask the authors to do?",
  [(2, "Wants to know whether the 240 differ from the others, for example in age, education, household or health, or whether they stand at one end of the incomes."),
   (2, "Asks for one of the two: a separate row for the 240 with their health, or estimated incomes from other information, and best a comparison with the result without them."),
   (1, "Says that the direction of the error is open without this information.")],
  "I want to know who the 240 people are. Are they older, less educated or more often ill than the others? If many of them have very little money and poor health, the lowest fifth looks healthier than it is. If they are wealthy, the highest fifth is affected. Without this information, I cannot say in which direction the gap is wrong. The authors should show the 240 as a group of their own, and repeat the analysis with incomes that are estimated from education, job and household.",
  ["Are these 240 people like the others?", "What could the report show about them, although their income is unknown?"],
  "Twelve per cent are missing here. Leaving them out is only harmless if they resemble the others. A table by age, education and health takes little work and answers this. Estimated incomes use the same information in a more complete way.",
  "explainer#missing", ["C17"])
p.choice("Q9", "core", "G4", "A survey of 2024 finds that people in the lowest income fifth have had a stroke more often than others. Which information would help most to judge whether the illness has lowered the income?",
  [("Their income in the years before the stroke", True, "Yes. If it was already low, the illness cannot be the reason for it."),
   ("The result with a second equivalence scale", False, "This shows how the rule matters. It says nothing about what came first."),
   ("A larger sample", False, "The gap would be known more exactly, and its direction would stay open."),
   ("The share of people below 60 per cent of the median", False, "This is another line in the same incomes of 2024.")],
  ["What has to be known about the time?"],
  "In one survey, income and illness are measured on the same day. A stroke can end a working life, and a low income can come before it. Incomes from earlier years separate the two. In Germany, incomes from work fell by about a quarter after a diagnosis of cancer.",
  "explainer#limits", ["C16", "C27"])
p.choice("Q10", "core", "G2", "A report forms fifths of households by total income. The lowest fifth of the households holds only 12 per cent of the people. How can this be?",
  [("Many people who live alone are in it.", True, "Yes. Small households have less income in total, so they fill the lowest fifth, and few people live in them."),
   ("Poor people do not take part in surveys.", False, "This may happen, but it does not explain why 20 per cent of the households hold 12 per cent of the people."),
   ("The report has made an error, because a fifth holds 20 per cent.", False, "It holds 20 per cent of the households. The number of people in them differs."),
   ("Large families have little money.", False, "Then the lowest fifth would hold more than 20 per cent of the people.")],
  ["How many people live in a household of the lowest fifth?"],
  "A fifth of the households is not a fifth of the people. If total income sorts the row, small households gather at the bottom. A statement about the population needs people as the unit: every person gets the income that counts for the household, and every person counts once.",
  "explainer#position", ["C6"])
p.number("Q11", "core", "G3", "With one rule, the lowest fifth of a town consists of 60 per cent older people and 40 per cent members of families. Of these two groups, 35 and 10 per cent are in poor health. With another rule, it consists of 20 per cent older people and 80 per cent members of families. By how many percentage points does poor health in the lowest fifth fall?", 10, 0.1, 0,
  [(15, "This is the share in poor health under the second rule. The question asks for the change."),
   (25, "This is the share in poor health under the first rule, or the difference between both groups."),
   (40, "This is the change in the share of older people. Now include how often both groups are ill."),
   (14, "You took 60 minus 20 per cent of the 35. The families that enter are ill as well, with 10 per cent.")],
  ["What is the average of the lowest fifth under each rule?"],
  "First rule: 0.60 × 35 + 0.40 × 10 = 25 per cent. Second rule: 0.20 × 35 + 0.80 × 10 = 15 per cent. The lowest fifth looks healthier by 10 points, and nobody's health has changed.",
  "explainer#bottom", ["C4"], unit="points")
p.number("Q12", "refresh", "G1", "A mother and a father live with a daughter of 5 years on 2,520 euros net a month. Which income counts for each of them with the modified OECD scale? Give whole euros.", 1400, 1, 0,
  [(840, "This is income per head."),
   (1455, "This is the square root of 3. The question asks for the modified OECD scale."),
   (1680, "You forgot the daughter. She counts 0.3."),
   (1260, "You counted the daughter as 0.5. She is under 14 and counts 0.3.")],
  ["For how many single persons does this household count?"],
  "The household counts for 1 + 0.5 + 0.3 = 1.8 single persons, and 2,520 ÷ 1.8 = 1,400 euros.",
  "explainer#scale", ["C3"], unit="euros")
p.choice("Q13", "refresh", "G2", "Which of these numbers could fall to zero in a country?",
  [("The share of people below 60 per cent of the median", True, "Yes. If all incomes lie close enough together, nobody is below the line."),
   ("The share of people in the lowest income fifth", False, "It is 20 per cent by construction, whatever the incomes are."),
   ("The share of people below the median", False, "Half of the people stand below the middle, or nearly half if many incomes are equal."),
   ("The number of people in the lowest tenth", False, "A tenth of the people stands there in every country.")],
  ["Which of these groups has a size that is not fixed in advance?"],
  "Fifths, tenths and halves have a fixed size. The line at 60 per cent of the median looks at the distance from the middle. In a country with small differences, few people or nobody could be below it.",
  "explainer#position", ["C7"])
p.choice("Q14", "refresh", "G3", "Under which rule does a person who lives alone stand highest in the row of all people?",
  [("Income per head", True, "Yes. All larger households are divided by the full number of their members and fall behind."),
   ("Total income of the household", False, "Here the person stands lowest, because larger households keep all their money."),
   ("The square root of the number of people", False, "It divides by less than income per head, so more households stay in front."),
   ("The modified OECD scale", False, "A couple is divided by 1.5 and not by 2, so more households stay in front.")],
  ["The own income stays the same under every rule. What happens to the others?"],
  "A person who lives alone counts 1 under every rule. What changes is the income that counts for all others. The more a rule divides it, the more households fall behind the person living alone.",
  "explainer#scale", ["C4"])
p.choice("Q15", "refresh", "G4", "Two retired teachers have the same pension. One pays rent, the other lives in a flat of her own. Which measure shows the difference between them?",
  [("Wealth", True, "Yes. The flat belongs to it, and it saves her the rent every month."),
   ("Disposable household income", False, "It is the same for both, because the pension is the same."),
   ("Education", False, "Both have studied, so they stand in the same group."),
   ("Equivalised income", False, "Both live alone or with equally many people as far as we know, so it does not differ.")],
  ["What does one of them own?"],
  "Income is what comes in, wealth is what is there. Among older people, the two can lie far apart. Kyriopoulos and colleagues therefore use wealth for people above 50.",
  "explainer#limits", ["C13"])
p.choice("Q16", "refresh", "G1", "Study A reports that poor health falls by 2 points per 1,000 euros of total household income. Study B reports 4 points per 1,000 euros of income per head. What do the two numbers say about which link is stronger?",
  [("Nothing, because 1,000 euros mean different sums.", True, "Yes. For a family of four, 1,000 euros per head are 4,000 euros for the household."),
   ("The link is twice as strong in study B.", False, "The number is twice as large, but its unit is larger as well."),
   ("The link is stronger in study A, because its unit is smaller.", False, "The unit alone does not decide this either. The studies need the same measure."),
   ("The link is equally strong, because both use 1,000 euros.", False, "The word is the same, but one means the household and the other each person.")],
  ["How much money does a family of four need for 1,000 euros more per head?"],
  "If all incomes are divided by a number, the same difference in health belongs to fewer euros. So a number per 1,000 euros grows with the scale. Fifths, or differences in per cent of income, can be compared.",
  "explainer#position", ["C9"])

c = p.check
p.task("by-age", "Two age groups", "G3",
  ["Which column holds the outcome, and which one the weight?",
   "The table per_age has five rows for each age group, sorted by the fifth. Which two rows give the gap?",
   "Inside each group, rate[1] is the lowest fifth. Subtract the last one in the same way."],
  [c("Gap from 25 to 64", "age_gaps[group == \"25 to 64\", gap]", "a table `age_gaps` with the columns `group` and `gap`", 7.5584, 0.05, [(-7.5584, "The sign is turned round: lowest minus highest fifth."), (13.5311, "This is the older group."), (0.075584, "This is a share. Give percentage points.")]),
   c("Gap from 65 on", "age_gaps[group == \"65 and older\", gap]", "a table `age_gaps` with the columns `group` and `gap`", 13.5311, 0.05, [(-13.5311, "The sign is turned round: lowest minus highest fifth."), (7.5584, "This is the younger group.")])],
  "Within each age group, the gap is larger than among everybody: 7.6 points from 25 to 64 and 13.5 points from 65 on, against 4.0 for all. Per head, older people stand in the upper fifths more often, because few people live with them. They are dissatisfied with their health far more often, and they carry this into the upper fifths. So the small gap for everybody mixes income with age. Compare people of similar age, or standardise for age.",
  ["C4"])
p.task("risk", "At risk of poverty", "G2",
  ["When is half of the row reached, if each person counts with a weight?",
   "Half of all weights is sum(weight) / 2. The line is 0.6 times the median.",
   "For the children, the first part of the brackets selects the rows: known[age < 14, ...]. The rest is the same as for all."],
  [c("Line in zloty", "line", "a number `line` in zloty", 1050, 0.5, [(1750, "This is the median. The line stands at 60 per cent of it."), (875, "This is half of the median. The line stands at 60 per cent.")]),
   c("All below the line", "at_risk[[\"all\"]]", "three numbers in `at_risk` with the names all, children and aged_65", 16.33337, 0.05, [(0.1633337, "This is a share. Give per cent.")]),
   c("Children below the line", "at_risk[[\"children\"]]", "three numbers in `at_risk` with the names all, children and aged_65", 18.20693, 0.05, [(11.7135, "This is the group from 65 on."), (0.1820693, "This is a share. Give per cent.")]),
   c("People aged 65 or older below the line", "at_risk[[\"aged_65\"]]", "three numbers in `at_risk` with the names all, children and aged_65", 11.7135, 0.05, [(18.20693, "These are the children.")])],
  "The median is 1,750 zloty and the line 1,050. Below it are 16.3 per cent of all people, 18.2 per cent of the children and 11.7 per cent of the people aged 65 or older. With the square root, more older people and fewer children would be below the line, because this rule divides couples and people alone by less. The numbers come from one question on last month's income. Official rates use a full year and ask for each source of income, so they can differ.",
  ["C7"])
p.task("missing", "People without a stated income", "G4",
  ["Which people have an empty income, and how large is their weight?",
   "Make a column with is.na(income) in people. The share is a sum of weights over the sum of all weights, and the difference is one weighted mean minus another.",
   "Put the difference in a function of a table. Then draw whole households from people as in the chunk bootstrap: setkey(people, household), and people[.(sample(numbers, replace = TRUE)), allow.cartesian = TRUE]."],
  [c("People without a stated income", "missing_share", "a number `missing_share` in per cent", 9.361867, 0.05, [(8.313638, "This counts rows. Use the weights."), (0.09361867, "This is a share. Give per cent.")]),
   c("Difference in dissatisfaction", "missing_difference", "a number `missing_difference` in percentage points", -3.507, 0.05, [(3.507, "The sign is turned round: missing minus known."), (-0.03507, "This is a share. Give percentage points.")]),
   c("Lower limit of the difference", "missing_limits[[1]]", "two numbers in `missing_limits`", -5.76, 0.9),
   c("Upper limit of the difference", "missing_limits[[2]]", "two numbers in `missing_limits`", -1.23, 0.9)],
  "Of all people, 9.4 per cent live in households without a stated income. They are dissatisfied with their health 3.5 points less often, with an interval from about −6 to −1. So leaving them out makes the population look a little less healthy than it is. They are younger on average and live in larger households. In which fifth they would stand, nobody knows, and so the effect on the gap stays open. A report should give the 9.4 per cent and this comparison.",
  ["C26"])
p.write(["data.table"])
def save(n, d): open(D + "/" + n, "w").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
save("practice/data.json", {"files": [{"file": "data/households.csv", "title": "Social Diagnosis, Poland, all members of the households in the round of 2015", "source": "S12", "licence": "Its makers call the database public and free of charge. No written licence was found. Source: Council for Social Monitoring (2015), Social Diagnosis: integrated database, www.diagnoza.com, copied from the R package Diagnoza on 29 December 2026, a selection of rows and columns.", "retrieved": "2026-12-29", "rows": 28772,
  "preparation": "Taken from the integrated database of the Social Diagnosis as it stands in the R package Diagnoza (github.com/pbiecek/Diagnoza). Rows: all members of the households in the round of 2015 whose list of members is complete, that is, with as many people as the household stated, all with age, sex and weight, and with somebody aged 14 or older. 1,574 of 11,743 households do not meet this and were left out. income is the net income of the household in the previous month (hl1). dissatisfied is 1 for the answers 5 and 6 on satisfaction with one's own health (hp63_04, from 1, very satisfied, to 6, very dissatisfied) and 0 for 1 to 4, for interviewed people aged 16 or older. The households have new numbers.",
  "variables": [{"name": "household", "description": "Number of the household, the same for all its members"}, {"name": "adults", "description": "Members aged 14 or older"}, {"name": "children", "description": "Members under 14"}, {"name": "income", "description": "Net income of the household in the previous month in zloty, empty if not stated"}, {"name": "age", "description": "Age in years"}, {"name": "sex", "description": "female or male"}, {"name": "dissatisfied", "description": "1 dissatisfied with the own health, 0 not, empty for people under 16 and for those who were not interviewed"}, {"name": "weight", "description": "Weight of the person for the population of Poland, rounded to three decimals"}]}]})
save("package.json", {"format": "primer-package", "format_version": 5, "id": "measuring-income", "version": "1.0.0", "title": "Measuring income", "subtitle": "How the money of a household becomes the position of a person, and why the rule for its size decides how unequal health looks", "field": "Social epidemiology", "language": "en-GB", "created": "2026-12-29",
"learner": {"note": "Has read or made comparisons of health by income and wants to know what stands behind the groups. Knows percentages, averages and the median."},
"minutes": {"explainer": 28, "toy": 18, "case": 12, "quiz": 28, "practice": 45},
"goals": [{"id": "G1", "text": "Turn the income of a household into an income for each person with the modified OECD scale and other rules, and say what each of them assumes."}, {"id": "G2", "text": "Place people in fifths and beside the line at 60 per cent of the median, and say what both can show."}, {"id": "G3", "text": "Predict how another rule changes who stands at the bottom, and with it a gap in health, and test this in R."}, {"id": "G4", "text": "Judge what a measure of income leaves out, and deal with people who do not state their income."}],
"prerequisites": [{"term": "Percentage point", "explanation": "The unit of a difference between two percentages. From 20 to 30 per cent is 10 percentage points."}, {"term": "Median", "explanation": "The value in the middle if all values stand in a row from the smallest to the largest. Half of them lie below it."}, {"term": "Weighted average", "explanation": "An average in which some values count more than others, for example larger groups or people with a larger weight."}, {"term": "Logarithm", "explanation": "A scale on which equal steps are equal factors. From 1,000 to 2,000 is as far as from 2,000 to 4,000."}],
"scope": {"includes": ["Disposable income of a household", "Equivalence scales: modified OECD, square root, per head", "Fifths and the line at 60 per cent of the median", "Who stands at the bottom under which rule", "Period, sharing, wealth and errors in stated incomes", "People without a stated income"], "excludes": [{"topic": "Indices of wealth from belongings", "reason": "They replace income where few people have a regular wage. Building a score from several signs is a topic of its own."}, {"topic": "Whether more income improves health", "reason": "This is a causal question, and it needs designs that a comparison of groups does not offer."}, {"topic": "Income inequality of whole societies", "reason": "It asks what an unequal distribution means for everybody. This primer places single persons."}]},
"follow_ups": [{"title": "Concentration index", "why": "Uses the whole row of people by income, without cutting it into fifths.", "relation": "next_step"}, {"title": "Indices of socioeconomic status", "why": "Joins income, education and occupation in one number, and asks what this number can still say.", "relation": "next_step"}, {"title": "Causation, selection and common causes", "why": "Income influences health, and health influences income. How studies try to tell these directions apart.", "relation": "background"}, {"title": "Income inequality and health", "why": "Asks whether an unequal distribution of incomes goes along with worse health for a whole society.", "relation": "next_step"}],
"open_points": ["The handbook of the Canberra Group, the page of Eurostat, the chapter of the International Agency for Research on Cancer and the report on the Polish study were read through a tool that returns paraphrases or in excerpts.", "Table 2a of Karvonen and colleagues shows fewer people in the lowest fifth with the modified than with the older OECD scale. One would expect the opposite order, so this table is not used here.", "Whether wealth or income describes the position of older people better is disputed. Both positions are given.", "The file of the practice does not tell how the households were drawn, so its intervals treat them as a simple random sample."]})
p.record([
  ("passed", "check_refs.py confirmed 14 of 14 sources: nine in Crossref or OpenAlex, and five without an entry there by hand. The date of the page of Eurostat stands in its header, and the version of the R package Diagnoza dates from November 2015 in its own history."),
  ("passed_with_notes", "On 29 December 2026, all 27 statements were compared with the passage of their source, and each is supported. The handbook of the Canberra Group, the page of Eurostat, the chapter of the International Agency for Research on Cancer and the report on the Polish study were read through a tool that returns paraphrases or in excerpts, so their wording could not be compared. The order of the scales in table 2a of Karvonen and colleagues looks exchanged when compared with the Polish data, so the package does not use this table."),
  ("passed", "The figure and the R script of the toy example reproduce ten cases that were calculated with fractions from a list of single persons. The practice ran in an empty session, its numbers in the text were compared with the output, and the solutions agree with a second calculation in base R and with the lines of the cheat sheet. The interval of the last task agrees with a jackknife within the tolerance. The four questions with numbers, the worked examples of the explainer and those of the real-world example were calculated again by hand."),
  ("passed_with_notes", "The author wrote the key together with the questions, so this was no blind test. The independent learner answers all questions without the key. The questions in own words have not been marked by a separate agent yet."),
  ("passed", "The validator accepts the package. A script opened the page of the toy example, played its experiments and challenges, and found nothing wider than a window of 320 pixels. The author looked at pictures of the start page and of two experiments, at the figure of the explainer and at the plot of the practice.")])
