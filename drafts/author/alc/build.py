import sys, json
sys.path.insert(0, "/home/claude/work")
import pack
pack.DAY = "2026-12-30"
A = [a for a in sys.argv[1:] if not a.startswith("--")]; D = A[0] if A else "/home/claude/work/v16/draft/alcohol-harm-paradox"
p = pack.Pack(D); X = "Crossref"; PP = "Publisher page"
p.source("S1", "application", True, ["Boyd J", "Sexton O", "Angus C", "Meier P", "Purshouse RC", "Holmes J"], 2022, "Causal mechanisms proposed for the alcohol harm paradox: a systematic review", "Addiction", 117, 1, "33-56", "10.1111/add.15567", "https://pmc.ncbi.nlm.nih.gov/articles/PMC8595457/", used_for="The main reference: what the paradox is, which explanations have been named, and which of them have been tested.", registry=X)
p.source("S2", "data", True, ["Katikireddi SV", "Whitley E", "Lewsey J", "Gray L", "Leyland AH"], 2017, "Socioeconomic status as an effect modifier of alcohol consumption and harm: analysis of linked cohort data", "The Lancet Public Health", 2, 6, "e267-e276", "10.1016/S2468-2667(17)30078-6", "https://pmc.ncbi.nlm.nih.gov/articles/PMC5463030/", used_for="Harm at the same level of drinking, the test of the other direction, and the Scottish table of the practice.", registry=X)
p.source("S3", "application", True, ["Boyd J", "Hayes K", "Green D", "Angus C", "Holmes J"], 2023, "The contribution of health behaviour to socioeconomic inequalities in alcohol harm: Analysis of the UK biobank, a large cohort study with linked health outcomes", "SSM - Population Health", 23, None, "101443", "10.1016/j.ssmph.2023.101443", "https://pmc.ncbi.nlm.nih.gov/articles/PMC10275713/", used_for="The real-world example: how much of the gap goes along with behaviour?", registry=X)
p.source("S4", "application", True, ["Bellis MA", "Hughes K", "Nicholls J", "Sheron N", "Gilmore I", "Jones L"], 2016, "The alcohol harm paradox: using a national survey to explore how alcohol may disproportionately impact health in deprived individuals", "BMC Public Health", 16, None, "111", "10.1186/s12889-016-2766-x", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4758164/", used_for="Heavy sessions, companions and forgotten occasions among people who drink the same, and one of the two views.", registry=X)
p.source("S5", "methods", True, ["Boyd J", "Bambra C", "Purshouse RC", "Holmes J"], 2021, "Beyond Behaviour: How Health Inequality Theory Can Enhance Our Understanding of the 'Alcohol-Harm Paradox'", "International Journal of Environmental Research and Public Health", 18, 11, "6025", "10.3390/ijerph18116025", "https://pmc.ncbi.nlm.nih.gov/articles/PMC8199939/", used_for="The other view: theories of unequal health as a frame for new studies.", registry=X)
p.source("S6", "application", False, ["Lewer D", "Meier P", "Beard E", "Boniface S", "Kaner E"], 2016, "Unravelling the alcohol harm paradox: a population-based study of social gradients across very heavy drinking thresholds", "BMC Public Health", 16, None, "599", "10.1186/s12889-016-3265-9", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4950253/", read="part", used_for="Who goes beyond the recommended amount, and who drinks extremely much, in England.", registry=X)
p.source("S7", "application", False, ["Probst C", "Lange S", "Kilian C", "Saul C", "Rehm J"], 2021, "The dose-response relationship between socioeconomic deprivation and alcohol-attributable mortality risk: a systematic review and meta-analysis", "BMC Medicine", 19, None, "268", "10.1186/s12916-021-02132-z", "https://pmc.ncbi.nlm.nih.gov/articles/PMC8569998/", read="part", used_for="The size of the gap in deaths due to alcohol.", registry=X)
p.source("S8", "handbook", False, ["Schmidt LA", "Mäkelä P", "Rehm J", "Room R"], 2010, "Alcohol: equity and social determinants", "Equity, social determinants and public health programmes. World Health Organization", pages="11-29", url="https://www.who.int/publications/i/item/9789241563970", read="part", used_for="Living conditions: the social margin that cushions the consequences of drinking.", registry=PP)
p.source("S9", "policy", False, ["Loring B"], 2014, "Alcohol and inequities: guidance for addressing inequities in alcohol-related harm", "World Health Organization, Regional Office for Europe", url="https://www.iccp-portal.org/system/files/resources/Alcohol-and-Inequities.pdf", read="part", used_for="Alcohol together with obesity, and measures against unequal harm.", registry=PP)
p.source("S10", "application", False, ["Mäkelä P", "Lindell E"], 2025, "Changes in socio-economic inequality in alcohol-attributable mortality in periods of increasing and decreasing alcohol affordability", "Drug and Alcohol Review", 44, 2, "424-433", "10.1111/dar.13989", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11814370/", read="part", used_for="Finland: deaths due to alcohol by income, and what happened when alcohol became cheaper and dearer.", registry=X)
p.source("S11", "data", False, ["Instituto Nacional de Estadística", "Ministerio de Sanidad"], 2018, "Encuesta Nacional de Salud 2017: Metodología", "Instituto Nacional de Estadística", url="https://ine.es/metodologia/t15/t153041917.pdf", read="part", used_for="The Spanish survey of the practice: sample and fieldwork.", registry=PP)
p.source("S12", "software", False, ["Gonzalo Almorox E"], 2026, "enseResp: Information on the Spanish Health Survey", "GitHub", url="https://github.com/ropenspain/enseresp", read="part", used_for="R package with the public files of the survey, its questionnaire and its code lists.", registry=PP)
p.source("S13", "application", False, ["Donat M", "Barrio G", "Guerras JM", "Herrero L", "Pulido J", "Belza MJ", "Regidor E"], 2022, "Educational Gradients in Drinking Amount and Heavy Episodic Drinking among Working-Age Men and Women in Spain", "International Journal of Environmental Research and Public Health", 19, 7, "4371", "10.3390/ijerph19074371", "https://pmc.ncbi.nlm.nih.gov/articles/PMC8998990/", read="part", used_for="Another Spanish survey, as a comparison for the practice.", registry=X)
p.source("S14", "application", False, ["Peña S", "Mäkelä P", "Laatikainen T", "Härkänen T", "Männistö S", "Heliövaara M", "Koskinen S"], 2021, "Joint effects of alcohol use, smoking and body mass index as an explanation for the alcohol harm paradox: causal mediation analysis of eight cohort studies", "Addiction", 116, 8, "2220-2230", "10.1111/add.15395", "https://doi.org/10.1111/add.15395", read="abstract", used_for="Finland, in the real-world example: another way to count the share of behaviour. Only the summary was read.", registry=X)

p.claim("C1", "number", "In the United Kingdom, 45 per cent of people in the highest and 22 per cent in the lowest social group drink more than 4 units (men) or 3 units (women) a day. Among the most deprived, the rate of deaths wholly due to alcohol is 5.5 times as high.", [("S1", "Introduction")])
p.claim("C2", "fact", "The paradox has been found in the United Kingdom, Australia, the Netherlands and Finland. It holds for education, income, work, housing and other measures of position.", [("S1", "Introduction")])
p.claim("C3", "number", "A meta-analysis joined 25 studies with data from 21 countries. Compared with the most educated, people at the lowest end of education had a relative risk of death due to alcohol of 4.50 (women) and 6.28 (men).", [("S7", "Abstract and Results")])
p.claim("C4", "number", "In Scotland, among people in less deprived areas, excessive drinkers had a hazard ratio of 6.12 (4.45 to 8.41) for alcohol-attributable hospital stays or deaths compared with light drinkers. Moderate drinkers had 1.40 and heavy drinkers 2.77.", [("S2", "Table 3")])
p.claim("C5", "number", "In England, people in routine occupations had 0.65 times the odds of higher managers to go beyond the recommended weekly amount. For the highest threshold, 85 units (women) or 110 units (men), they had 2.15 times the odds.", [("S6", "Table 3 and Methods")])
p.claim("C6", "number", "0.6 per cent of the participants went beyond the most extreme weekly threshold.", [("S6", "Results")])
p.claim("C7", "fact", "In an English telephone survey, binge drinking went along with deprivation, independently of total consumption.", [("S4", "Results, Table 2")])
p.claim("C8", "fact", "13 studies tested the causal role of risk behaviour. It accounted for a part of the excess harm, and not for all of it. Two studies found that the drinking pattern accounted completely for differences in alcohol-related problems.", [("S1", "Results, Life-style")])
p.claim("C9", "fact", "In an English survey with questions on atypical and special occasions, deprived drinkers did not more often have large additional amounts than others with the same typical consumption.", [("S4", "Table 2")])
p.claim("C10", "number", "In one study, taking biomarkers of alcohol into account made the social differences in deaths due to alcohol 1.0 to 12.1 per cent smaller.", [("S1", "Results, Artefactual")])
p.claim("C11", "number", "Among increased-risk drinkers in England, 29.9 per cent of deprived and 12.4 per cent of other people smoked. 63.4 and 51.9 per cent were overweight, and 14.4 and 5.0 per cent ate at most one portion of fruit or vegetables a day.", [("S4", "Table 2")])
p.claim("C12", "fact", "Obesity together with alcohol raises the risk of liver disease greatly.", [("S9", "p. 16")])
p.claim("C13", "interpretation", "Wealthier drinkers have a social margin that cushions the consequences of drinking. Good nutrition protects heavy drinkers from cirrhosis, and access to care differs.", [("S8", "pp. 17-20")])
p.claim("C14", "number", "One study also compared people with themselves. They reported 5 per cent more negative consequences of alcohol when they lived in neighbourhoods with more poverty (95 per cent interval 0 to 11 per cent).", [("S1", "Results, Contextual")])
p.claim("C15", "number", "79 papers were included. Risk behaviour was named as an explanation in 51 and analysed in 21 of them. None of them tested whether structural factors account for the paradox.", [("S1", "Abstract, and Results, Upstream")])
p.claim("C16", "fact", "In Scotland, heavy or excessive drinkers did not move to more deprived areas more often than light or moderate drinkers (7 per cent in both groups).", [("S2", "Results, Table 4")])
p.claim("C17", "fact", "In Finland, about half of the alcohol-attributable deaths of 2000 to 2017 occurred in the lowest fifth of income. The authors note that people may drift towards lower incomes.", [("S10", "Results, Table 1")])
p.claim("C18", "position", "Bellis and colleagues see a syndrome of smoking, excess weight, poor diet and heavy sessions behind the paradox, which together can multiply risks. They ask for public health messages about it, especially in deprived communities.", [("S4", "Abstract and Discussion")])
p.claim("C19", "position", "Boyd and colleagues hold that research on the paradox has relied too much on individual behaviour. They ask for studies that start from theories of health inequality.", [("S5", "Discussion and Conclusions")])
p.claim("C20", "interpretation", "Boyd and colleagues note that there is little of a paradox if the finding only shows the general causes of unequal health.", [("S5", "Discussion")])
p.claim("C21", "number", "In Finland, alcohol-attributable mortality of men rose by 0.55 per cent a month at low and 0.17 at high income while alcohol became more affordable (2000 to 2007). It fell by 0.40 and 0.21 per cent a month while it became less affordable (2008 to 2017).", [("S10", "Abstract and Results")])
p.claim("C22", "fact", "The Spanish survey of 2017 drew census sections, dwellings and one adult per household at random.", [("S11", "pp. 10-12")])
p.claim("C23", "fact", "The survey asked for the drinks of a usual week. Its files give the average amount of pure alcohol per day in grams, with 10 g for a beer or a glass of wine and 20 g for spirits.", [("S12", "questionnaire of 2017, questions 127 to 129, and code list of the adult file")])
p.claim("C24", "fact", "50,236 participants of eight Scottish health surveys were linked to hospital records and deaths. The outcome was the first alcohol-attributable admission or death. Alcohol-attributable means that alcohol is the only cause.", [("S2", "Methods and Introduction")])
p.claim("C25", "definition", "Excessive drinkers are men with at least 51 units and women with at least 36 units a week.", [("S2", "Methods")])
p.claim("C26", "number", "Another Spanish survey asked men aged 25 to 64. Each further year of education went along with 2.9 per cent more men who drink less than 21 g a day. It went along with 6.0 per cent fewer who drink more than 40 g.", [("S13", "Abstract")])
p.claim("C27", "number", "Adjusted for age, sex, survey, alcohol, binge drinking, body mass index and smoking, the hazard ratio of the most compared with the least deprived fifth of areas was 2.71 (2.01 to 3.64).", [("S2", "Table 2")])
p.claim("C28", "number", "The analysis of the UK Biobank covers 432,722 participants living in England, recruited between 2006 and 2010 at ages 40 to 69. They were observed for 3,496,431 person-years.", [("S3", "Abstract and Methods")])
p.claim("C29", "number", "In the least and the most deprived fifth, 3.5 and 10.2 per cent never drank, 2.8 and 8.4 per cent were former drinkers, and 5.2 and 8.9 per cent were high-risk drinkers.", [("S3", "Table 1")])
p.claim("C30", "number", "The hazard ratio of the most compared with the least deprived fifth is 1.54 (1.51 to 1.57) in model A. It is 1.48 (1.45 to 1.51) with alcohol consumption, and 1.41 (1.38 to 1.44) with other drinking behaviour. With smoking and body mass index, it is 1.28 (1.26 to 1.31).", [("S3", "Table 2")])
p.claim("C31", "interpretation", "The authors write that alcohol consumption explains only 4 per cent of the elevated risk. All behavioural factors, they write, reduce the risk of the lowest group by 5.6 to 18.0 per cent, depending on the measure of position.", [("S3", "Results and Discussion")])
p.claim("C32", "fact", "The outcome also includes admissions that are not causally linked to alcohol. 29.5 per cent of the participants had an event during the study.", [("S3", "Methods, Alcohol harm, and Table 1")])
p.claim("C33", "fact", "Participation was voluntary. People from deprived areas are underrepresented, and there is evidence of a healthy volunteer selection.", [("S3", "Strengths and limitations")])
p.claim("C34", "number", "68.4 per cent of the answers on binge drinking are missing.", [("S3", "Table 1")])
p.claim("C35", "number", "In eight Finnish cohorts with 53,632 people, alcohol use mediated a negative share of the income difference in alcohol-attributable deaths (-69.3 per cent). Smoking and body mass index with their interactions with income explained 18.1 per cent. There were joint effects of income with alcohol use and with smoking.", [("S14", "Abstract")], "abstract")
p.claim("C37", "fact", "The review found 41 explanations and grouped them into 16 themes. Risk behaviour, social surroundings, material conditions, downward drift and errors of measurement are among them.", [("S1", "Abstract, and Results, Thematic analysis")])
p.claim("C36", "definition", "The alcohol harm paradox: disadvantaged groups suffer more alcohol-related harm than advantaged groups, although they report similar or lower average consumption.", [("S1", "Abstract")])

p.choice("Q1", "core", "G1", "Why does the alcohol harm paradox look like a contradiction?",
  [("Alcohol harms some people and leaves others unharmed.", False, "This is true of every risk. It is no contradiction."),
   ("People in lower positions drink more than they tell in surveys.", False, "This is one possible way to resolve the paradox."),
   ("One expects more harm in the group that drinks more on average.", True, "Yes. The expectation is broken, because the group with less alcohol has more harm."),
   ("Deaths due to alcohol are more frequent than other deaths.", False, "The paradox compares social groups, and not causes of death.")],
  ["Which simple picture does the paradox go against?"],
  "Without the expectation that harm follows the average amount, there would be no paradox.",
  "explainer#places", ["C36"])
p.choice("Q2", "core", "G1", "At the same amount of alcohol, liver disease is found two years later in patients from poor areas. Which explanation of the paradox does this support?",
  [("Living conditions and care", True, "Yes. The same drinking does more harm if the illness is found late."),
   ("Hidden drinking", False, "This would need drinkers who tell less than they drink."),
   ("The way of drinking", False, "The finding is about the diagnosis, and not about days or amounts."),
   ("The other direction, from drinking to position", False, "This would need drinkers who move to poor areas.")],
  ["Is the difference in the drinking, or in what happens afterwards?"],
  "Care is one of the least tested explanations.",
  "explainer#conditions", ["C15", "C37"])
p.number("Q3", "core", "G2", "In group A, 60 of 100 people drink nothing, and 40 drink 30 units a week. In group B, everybody drinks 12 units. The yearly risk of harm per 1,000 is 1 without alcohol, 2 at 12 units and 5 at 30 units. How many times as much harm does group A have?", 1.3, 0.05, 1,
  [(1.0, "The averages are equal, 12 units each. The harm is not, because it rises faster than the amount."),
   (2.6, "This is the harm in group A per 1,000. Divide it by the harm in group B."),
   (2.5, "This compares the drinkers of A with group B. The people who drink nothing belong to group A as well.")],
  ["Calculate the harm in group A: 60 people with a risk of 1 and 40 with a risk of 5."],
  "Group A: 0.6 × 1 + 0.4 × 5 = 2.6. Group B: 2. So 2.6 / 2 = 1.3, although both drink 12 units on average.",
  "explainer#average", ["C4"])
p.choice("Q4", "core", "G2", "Two groups drink 9 g of alcohol a day on average. Which further number helps most to judge their harm?",
  [("The average with two more decimals", False, "More digits do not show how the alcohol is spread."),
   ("The share of people above 60 g a day", True, "Yes. A few extreme drinkers carry much of the harm."),
   ("The average for men and women together", False, "It hides even more than separate averages."),
   ("The average in the years before the survey", False, "It can help with former drinking. It does not show the spread.")],
  ["What does an average leave out?"],
  "Harm rises faster than the amount, so the upper end of the drinking counts most.",
  "explainer#average", ["C4"])
p.number("Q5", "core", "G3", "In the higher group, 80 per cent drink. Harm per 1,000 is 1 among people who do not drink and 4 among drinkers. In the lower group, 60 per cent drink, and harm is 2 and 7. How large would the gap be if 80 per cent drank in the lower group as well?", 2.6, 0.05, 1,
  [(1.6, "This is the gap of today."),
   (6.0, "This is the harm of the lower group with equal drinking. Subtract the harm of the higher group."),
   (1.0, "This is how much the gap would grow.")],
  ["First calculate the harm in the higher group: 0.2 × 1 + 0.8 × 4.", "Then the harm in the lower group with 20 per cent who do not drink and 80 per cent who drink."],
  "Higher group: 0.2 + 3.2 = 3.4. Lower group with equal drinking: 0.2 × 2 + 0.8 × 7 = 6.0. The gap would be 2.6. Today it is 5.0 − 3.4 = 1.6.",
  "explainer#same", ["C8"], unit="per 1,000")
p.choice("Q6", "core", "G3", "In a study, the lower group has more harm in all. Among people with the same answers on drinking, harm is equal in both groups. What follows?",
  [("The same amount does more harm in the lower group.", False, "Then harm would differ among people with the same answers."),
   ("Both groups drink alike, and only the care differs.", False, "Better care would also show among people with the same answers."),
   ("The lower group hides more of its drinking.", False, "Then people with the same answers would have unequal harm."),
   ("The gap goes along with different drinking.", True, "Yes. Once people with equal drinking are compared, the gap is gone.")],
  ["What is compared, and what disappears?"],
  "If the gap goes in a comparison at the same level, it went along with the drinking.",
  "explainer#same", ["C8"])
p.number("Q7", "core", "G4", "A hazard ratio falls from 2.5 to 1.9 once smoking is taken into account. Which share of the excess risk has gone, in per cent?", 40, 0.5, 0,
  [(24, "This is the fall of the whole ratio. Only the part above 1 is excess."),
   (60, "This is the share that is left.")],
  ["A ratio of 1 means no gap. How large is the part above 1 before and after?"],
  "The excess falls from 1.5 to 0.9: (1.5 − 0.9) / 1.5 = 40 per cent.",
  "case#explained", ["C30", "C31"], unit="per cent")
p.text("Q8", "core", "G4", "Researchers compare people with the same reported amount of alcohol. The lower group has twice the harm. They write: \"Hidden drinking cannot be the reason, because we have taken drinking into account.\" What is wrong, and how could they check it?",
  [(2, "Says that they took only the reported amount into account, so people with the same answer can drink different amounts if one group hides more."),
   (1, "Names a check, such as markers of alcohol in the body, detailed questions, or how much would have to be hidden."),
   (1, "Judges the plausibility or says that the size of the needed difference decides.")],
  "They have only taken into account what people said. If the lower group leaves out more, its members drink more than others with the same answer, and their harm is higher for this reason. The researchers could use markers of alcohol in the blood, or calculate how many units a week would have to be hidden to double the harm. If this is a bottle of wine a day for light drinkers, hidden drinking is hardly the whole reason.",
  ["What exactly is equal between the people who are compared?"],
  "A comparison at the same reported amount cannot tell hidden drinking from a stronger effect.",
  "explainer#same", ["C9", "C10"])
p.choice("Q9", "core", "G4", "Which comparison is least likely to be turned round by the other direction, from drinking to a low position?",
  [("By education at age 30, with harm after age 50", True, "Yes. Education was finished long before the harm, and for most people before years of heavy drinking."),
   ("By income in the year of the hospital stay", False, "Illness and drinking may already have lowered this income."),
   ("By the area where people lived when they died", False, "Drinkers may have moved to this area late in life."),
   ("By job, for people who lost it in the last month", False, "The drinking may have cost them the job.")],
  ["Which measure of position is fixed before the drinking can change it?"],
  "What was measured earlier cannot be a consequence of what came later.",
  "explainer#direction", ["C16"])
p.choice("Q10", "core", "G4", "A study counts all hospital stays for high blood pressure, falls and liver disease as alcohol-related. It finds a large social gap. What is the main problem?",
  [("High blood pressure has nothing to do with alcohol.", False, "Alcohol raises blood pressure. It is one cause among several."),
   ("Hospital stays say nothing about the harm of alcohol.", False, "Stays that are wholly due to alcohol say a lot."),
   ("Other causes of these illnesses differ as well.", True, "Yes. A part of the gap may have little to do with alcohol."),
   ("Too few people have such an illness for a clear result.", False, "They are frequent. The study would have many events.")],
  ["Is alcohol the only cause of these illnesses?"],
  "The wider the outcome, the more it shows the general gap in health.",
  "case#limits", ["C32"])
p.text("Q11", "core", "G3", "A colleague reads: \"With equal drinking, the gap in deaths due to alcohol would be as large as it is now.\" Explain in three or four sentences what this means. Then name two things that could account for the gap.",
  [(2, "Says that the lower group would still have more deaths if it drank as the higher group does, because its harm at each level of drinking is higher."),
   (2, "Names two of these: companions such as smoking or weight, living conditions or stress, care, hidden drinking.")],
  "Suppose people in the lower group drank exactly as people in the higher group do. They would still die of alcohol more often, and the gap would stay the same. The reason is that at each level of drinking, more of them come to harm. This could be due to smoking or poor food that go along with alcohol, or to illnesses that are found and treated later. It could also be that they drink more than they say.",
  ["What is made equal in this thought, and what stays different?"],
  "The sentence speaks about the reported drinking. It does not say what fills the gap.",
  "explainer#same", ["C8", "C27"])

p.choice("Q12", "refresh", "G1", "What does the alcohol harm paradox say about people in lower positions?",
  [("They drink more, and they have more harm.", False, "This would be no paradox."),
   ("They drink no more on average, and have more harm.", True, "Yes. More harm with a similar or smaller average amount."),
   ("They drink more, and they have less harm.", False, "The harm is higher in lower positions."),
   ("They drink less on average, and they have less harm.", False, "The harm is higher in lower positions.")],
  ["Compare the average amount and the harm."],
  "It holds for average amounts. Extremes and people who drink nothing are both more frequent in lower positions in many surveys.",
  "explainer#motivation", ["C36"])
p.choice("Q13", "refresh", "G2", "A group has more people who drink nothing and more who drink extremely much than another group. What do we know about its average?",
  [("It must be higher, because of the extreme drinkers.", False, "The people who drink nothing pull it down."),
   ("It must be lower, because of those who drink nothing.", False, "The extreme drinkers pull it up."),
   ("It must be equal, because both cancel out.", False, "They cancel out only by chance."),
   ("It can be higher, lower or equal.", True, "Yes. This is why an average is not enough.")],
  ["Do the two ends pull the average in the same direction?"],
  "Look at both ends of the drinking before you look at the average.",
  "explainer#average", ["C29"])
p.number("Q14", "refresh", "G3", "Harm doubles with every 15 units of alcohol a week. At the same reported amount, the lower group has four times the harm. How many units a week would its drinkers have to hide if this were the only reason?", 30, 0.5, 0,
  [(15, "This gives twice the harm. Four times needs two doublings."),
   (60, "Four times the harm needs two doublings, and not four steps of 15.")],
  ["How many doublings lead from 1 to 4?"],
  "Two doublings, 2 × 15 = 30 units a week for each drinker.",
  "explainer#same", ["C4"], unit="units")
p.number("Q15", "refresh", "G4", "A ratio of rates falls from 1.8 to 1.6 when body weight is taken into account. Which share of the excess has gone, in per cent?", 25, 0.5, 0,
  [(11, "This is the fall of the whole ratio. Count only the part above 1."),
   (75, "This is the share that is left.")],
  ["How large is the part above 1 at first?"],
  "The excess falls from 0.8 to 0.6: 0.2 / 0.8 = 25 per cent.",
  "case#explained", ["C31"], unit="per cent")
p.text("Q16", "refresh", "G4", "\"Smoking and weight account for half of the gap.\" Say in two sentences why this does not mean that the social conditions are unimportant.",
  [(2, "Says that smoking and weight themselves go along with living conditions such as money, stress or work, so they can be a step between position and harm."),
   (1, "Adds that half of the gap is left, or that a comparison is no proof of a cause.")],
  "People smoke and eat under the conditions in which they live, for example with little money or much stress, so behaviour can be a step on the way from social position to harm. And half of the gap is left after smoking and weight have been taken into account.",
  ["Why do people in deprived areas smoke more often?"],
  "Taking something into account does not say where it comes from.",
  "case#limits", ["C19"])

c = p.check
p.task("women", "How do women drink?", "G2",
  ["The guided part has calculated the same four numbers for men.",
   "Take the lines of the guided part with the table women. For the interval, go 1.96 standard errors down and up from the difference.",
   "The names of the columns are people, no_alcohol, average, over_40 and heavy_sessions, and keyby = education puts the high group first. c(-1.96, 1.96) * error gives both steps at once."],
  [c("No alcohol, low education", "women_table$no_alcohol[2]", "a table `women_table` with the names of the guided part, high education first", 51.2109921, 0.01, [(25.3861652, "This is high education. It belongs in the first row."), (48.7890079, "These are the women who drink. The column holds the others.")]),
   c("Average, low education", "women_table$average[2]", "a table `women_table` with the names of the guided part, high education first", 1.9250815, 0.002, [(3.2743452, "This is high education. It belongs in the first row."), (9.7227317, "This is the average of men.")]),
   c("Difference in heavy sessions", "difference", "a number `difference`, low minus high education", -3.0466082, 0.003, [(3.0466082, "The sign is turned: low minus high education.")]),
   c("Lower limit", "limits[[1]]", "two numbers in `limits`, the lower one first", -3.9661924, 0.004, [(-2.127024, "This is the upper limit."), (-3.515804, "This is one standard error. Go 1.96 of them down.")])],
  "Women with low education drink less by every measure. Half of them drink nothing, against a quarter of the others. Their average is 1.9 against 3.3 grams a day, and heavy sessions are 3.0 points rarer (2.1 to 4.0). Here, the average hides little, because all numbers point in the same direction. If women with low education have more harm from alcohol, the reason can hardly be the drinking of today. Among men, the picture was mixed.",
  ["C1", "C26"])
p.task("education", "Education as the measure of position", "G3",
  ["What stood in the column ratio of the guided part?",
   "Divide the two columns with the rates. For the gaps, multiply shares and rates of the levels, add up, and divide by 100, as in the guided part.",
   "The table edu_both has the columns share_higher, share_lower, rate_higher and rate_lower. For the gap with equal drinking, both sums use share_higher."],
  [c("Ratio among excessive drinkers", "ratios[[5]]", "five numbers in `ratios`, from none to excessive", 3.1189046, 0.004, [(0.3206254, "This is higher divided by lower group."), (2.1580976, "This is the area. Take the table for education.")]),
   c("Gap now", "gap_now", "a number `gap_now`", 1.6877727, 0.003, [(168.77727, "The shares are per cent. Divide by 100."), (1.8778711, "This is the area. Take the table for education.")]),
   c("Gap with equal drinking", "gap_equal", "a number `gap_equal`", 2.1054684, 0.003, [(1.6877727, "This is the gap now. Give the lower group the shares of the higher one."), (3.4541507, "This is the rate of the lower group. Subtract the rate of the higher group."), (2.0183907, "This is the area. Take the table for education.")])],
  "At every level of drinking, the group with low education has 2.1 to 3.1 times the harm. The gap is 1.7 events per 1,000 person-years. With equal drinking it would be 2.1, a quarter larger. The group with low education drinks less by its own account: more people drink nothing, and fewer drink heavily. So the paradox is even stronger for education than for the area. Age plays a part here, since older people have shorter education on average. The table cannot take this into account.",
  ["C8", "C24"])
p.task("ratio", "How sure is a ratio?", "G3",
  ["How many events stand behind this ratio in each group? Look at the table none.",
   "Put the two numbers of events into the formula. The interval is calculated on the scale of the logarithm and turned back with exp().",
   "The middle of the interval is log(ratio_none). From there, go 1.96 standard errors down and up, and put exp() around everything."],
  [c("Lower limit", "limits_none[[1]]", "two numbers in `limits_none`, the lower one first", 1.1397971, 0.003, [(5.5553944, "This is the upper limit."), (1.6798, "This is one standard error. Go 1.96 of them down."), (1.7244, "Calculate on the scale of the logarithm: exp(log(ratio) - 1.96 * error).")]),
   c("Upper limit", "limits_none[[2]]", "two numbers in `limits_none`, the lower one first", 5.5553944, 0.012, [(1.1397971, "This is the lower limit."), (3.3083, "Calculate on the scale of the logarithm: exp(log(ratio) + 1.96 * error).")])],
  "The interval goes from 1.1 to 5.6. In the higher group, only 7 events happened among people who drink nothing, so the ratio of 2.5 is very unsure. Among light drinkers, with 63 and 203 events, the interval is much narrower (1.6 to 2.7). Single levels of a table seldom carry a conclusion. The pattern over all levels does.",
  ["C24"])
p.task("hidden", "How much would have to be hidden?", "G4",
  ["By how much does the logarithm of the rate rise if the rate doubles?",
   "Each unit raises the logarithm by b[[\"units\"]]. The lower group lies b[[\"low\"]] higher at the same units. Both questions ask: how many units give a certain rise?",
   "A doubling is a rise of log(2). Divide the rise that you need by the rise for one unit. This holds for doubling and for hidden."],
  [c("Units for a doubling", "doubling", "a number `doubling`", 17.8023082, 0.03, [(25.683301, "This is a rise of 1 on the logarithm. A doubling is log(2), about 0.69."), (0.0389358, "This is the rise for one unit.")]),
   c("Hidden units", "hidden", "a number `hidden`", 23.2807196, 0.04, [(0.9064535, "This is the difference on the scale of the logarithm. Divide it by the rise for one unit."), (0.0429539, "Turn the division round."), (17.8023082, "This is the amount for a doubling. The lower group has 2.5 times the rate.")])],
  "The rate doubles with every 18 units a week. At the same reported amount, it is 2.5 times as high in the group with low education. To account for this, every drinker with low education would have to hide 23 units a week more than the others, about two bottles of wine and a beer. A light drinker who reports 5 units would drink 28 in truth. This is not plausible for a whole group, so hidden drinking alone is hardly the reason. A smaller difference may well add its part. The four amounts are guesses, and other amounts would change the number somewhat.",
  ["C9", "C10"])
for x in p.C: x["checked"] = "2026-12-30"
p.write(["data.table"])
def save(n, d): open(D + "/" + n, "w").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
save("practice/data.json", {"files": [
 {"file": "data/spain.csv", "title": "Spanish health survey 2017, adults aged 25 to 74 with low or high education and their drinking", "source": "S11", "licence": "Reuse allowed if source and date are named and nothing is distorted (legal notice of the Ministry of Health, Spain). Source: INE, Ministerio de Sanidad, ENSE 2017, from the R package enseResp (changed 3 June 2026), copied 29 December 2026, a selection. The ministry does not support this use.", "retrieved": "2026-12-29", "rows": 13840,
  "preparation": "Taken from the public adult file of the survey. Of 17,804 people aged 25 to 74, those for whom somebody else answered (270) and people with medium education (3,670) were left out, as well as 24 people without an answer on drinking. grams is the average daily amount of the survey's file, rounded to one decimal. The rows are sorted, so their order says nothing.",
  "variables": [{"name": "sex", "description": "female or male"}, {"name": "age", "description": "Age in years"}, {"name": "education", "description": "low (up to lower secondary) or high (higher vocational or university)"}, {"name": "drinker", "description": "never, former (no alcohol in the last 12 months) or current"}, {"name": "grams", "description": "Pure alcohol in grams per day in a usual week, 0 for people who drink less than once a week"}, {"name": "binge", "description": "1 if the person had at least 6 (men) or 5 (women) drinks on one occasion at least once a month, 0 if not"}]},
 {"file": "data/scotland.csv", "title": "Events wholly due to alcohol and person-years by level of drinking, for two groups by area, education, class and income", "source": "S2", "licence": "CC BY 4.0. Table 3 of Katikireddi et al. (2017), The Lancet Public Health 2(6):e267-e276, with new names for rows and columns.", "retrieved": "2026-12-30", "rows": 40,
  "preparation": "Read by a script from the open full text of the article. The article joined ten versions of the data in which missing answers were filled in, for its hazard ratios. The numbers of events and person-years are printed in the same table.",
  "variables": [{"name": "position", "description": "Measure of position: area (deprivation), education, class (occupation) or income"}, {"name": "group", "description": "higher or lower part of the people"}, {"name": "drinking", "description": "none (never or former), light, moderate, heavy or excessive"}, {"name": "events", "description": "First hospital stays and deaths wholly due to alcohol"}, {"name": "person_years", "description": "Years of observation, added over all people"}]}]})
save("package.json", {"format": "primer-package", "format_version": 5, "id": "alcohol-harm-paradox", "version": "1.0.0", "title": "The alcohol harm paradox", "subtitle": "People in lower positions do not drink more on average, and yet alcohol harms them more: five explanations and how to test them", "field": "Social epidemiology", "language": "en-GB", "created": "2026-12-30",
"learner": {"note": "Has heard that alcohol harms people in lower positions more although they do not drink more, and wants to understand which explanations there are and how to test them."},
"minutes": {"explainer": 28, "toy": 16, "case": 14, "quiz": 28, "practice": 50},
"goals": [{"id": "G1", "text": "Say why the paradox looks like a contradiction, and name five places at which an explanation can sit."}, {"id": "G2", "text": "Describe the drinking of two groups with more than an average, and calculate which harm a different spread brings."}, {"id": "G3", "text": "Compare harm at the same level of drinking, and calculate the gap that would be left with equal drinking."}, {"id": "G4", "text": "Judge explanations: hidden drinking, companions, the other direction, and claims of so many per cent explained."}],
"prerequisites": [{"term": "Unequal vulnerability", "explanation": "The same exposure does more harm in one group than in another. The primer on unequal exposure and unequal vulnerability explains it."}, {"term": "Hazard ratio", "explanation": "How many times as high the rate of events is in one group as in another, at any time of the study."}, {"term": "Rate per 1,000 person-years", "explanation": "Events divided by the years of observation of all people, times 1,000. One person watched for ten years gives ten person-years."}, {"term": "Taking into account (adjusting)", "explanation": "Comparing people who are alike in something, such as age or smoking, usually with a regression."}],
"scope": {"includes": ["What the paradox is and which picture makes it look strange", "Five places at which explanations sit, each with a test", "Harm at the same level of drinking and the gap with equal drinking", "Hidden drinking, and per cent explained"], "excludes": [{"topic": "Whether a little alcohol is healthy", "reason": "This is a question of its own, with other problems of comparison."}, {"topic": "How many deaths are due to alcohol", "reason": "This needs attributable fractions, which belong to another area."}, {"topic": "Mediation analysis step by step", "reason": "The primer reads such results. How to run the models needs its own primer."}, {"topic": "Alcohol policy in detail", "reason": "One example shows that prices can reach unequal groups unequally. More would be another subject."}]},
"follow_ups": [{"title": "The smoking harm paradox", "why": "Asks the same question for tobacco, where the answer differs.", "relation": "next_step"}, {"title": "The physical activity paradox", "why": "Activity at work and in leisure time go along with health in opposite directions.", "relation": "next_step"}, {"title": "Fixed effects regression", "why": "Compares people with themselves, as one of the studies on neighbourhoods does.", "relation": "background"}, {"title": "Causation, selection and common causes", "why": "Goes deeper into the other direction, from health to social position.", "relation": "next_step"}],
"open_points": ["The chapter by Schmidt and colleagues (2010) and the guide by Loring (2014) were read through a tool that returns paraphrases. Their page numbers are approximate.", "Two results on hidden drinking and on neighbourhoods (C10 and C14) come from the review by Boyd and colleagues (2022). The studies themselves were not read.", "Peña and colleagues (2021) was read only as an abstract. It is used in one paragraph of the real-world example.", "The Scottish table is not adjusted for age. The article shows the same pattern with adjustment, in other groups.", "The amounts per level in the last task (5, 14, 28 and 60 units) are guesses within the published limits."]})
open(D + "/sheet.md", "w").write('''## Question

A lower group has more harm from something, although it is not exposed to it more on average. How much of the gap is left when people with the same exposure are compared?

## You need

Two groups, the level of exposure, events, and time of observation. Better still: former exposure, extremes, and the pattern in time.

## You get

[Ratios of the rates at each level of exposure]{C4}, the gap now, and the gap with equal exposure, in events per 1,000 person-years.

## Another method

[Four parts of a gap](primer:differential-exposure-and-vulnerability), if the exposure is yes or no. A regression with exposure and companions, if there is one row for each person.

## Formula

$$G_{\\text{equal}} = \\sum_k p_{k0}\\,(r_{k1} - r_{k0}) \\qquad h = D \\log_2 R$$

$p_{k0}$: share of level $k$ in the higher group, $r_{k1}, r_{k0}$: rates of the lower and the higher group. $h$: exposure that would have to be hidden, if harm doubles with every $D$ units and the lower group has $R$ times the harm.

## In R

```r
# dt: one row per level and group: events, years, level, lower (1/0)
library(data.table)
w <- dcast(dt, level ~ lower, value.var = c("events", "years"))
# Ratio of the rates at each level, with its 95 per cent interval
w[, ratio := (events_1 / years_1) / (events_0 / years_0)]
w[, se := sqrt(1 / events_1 + 1 / events_0)]
w[, .(level, ratio, from = ratio * exp(-1.96 * se),
  to = ratio * exp(1.96 * se))]
# Gap now, and gap with the exposure of the higher group
gaps <- function(e0, e1) {
  r0 <- 1000 * e0 / w$years_0
  r1 <- 1000 * e1 / w$years_1
  p0 <- w$years_0 / sum(w$years_0)
  p1 <- w$years_1 / sum(w$years_1)
  c(now = sum(p1 * r1) - sum(p0 * r0), equal = sum(p0 * (r1 - r0)))
}
# 95 per cent intervals: 5,000 new sets of counts
n <- nrow(w)
new <- replicate(5000, gaps(rpois(n, w$events_0), rpois(n, w$events_1)))
cbind(gaps(w$events_0, w$events_1),
  t(apply(new, 1, quantile, c(0.025, 0.975))))
```

## Reading the result

"At the same reported level, the rate was *x* to *y* times as high in the lower group. With equal exposure, a gap of *z* per 1,000 person-years would be left."

## Typical mistakes

- Two groups are compared by their average alone.
- [Former drinkers are counted with people who never drank.]{C29}
- ["Explains 4 per cent" is calculated from the whole ratio, and not from the part above 1.]{C31}
- The outcome has many other causes, and the whole gap is ascribed to alcohol.

## In a paper

We compared rates of [outcome] between [groups] within levels of reported exposure. We then standardised the lower group to the exposure of the higher group. Intervals come from 5,000 Poisson draws. Under-reporting would have to exceed [*h*] units per week in the lower group to account for the remaining difference.

## References

S1 S2 S3
''')
open(D + "/tutor.md", "w").write('''## Misunderstandings

- **"People in lower positions simply lie more about alcohol."** Two studies speak against it as the main reason. Let the learner calculate how much would have to be hidden.
- **"The average is equal, so the drinking is equal."** Go back to the two groups with 13 units. Ask who drinks nothing and who drinks very much.
- **"The gap is left after adjustment, so the same glass harms more."** Only if the answers are true and nothing else comes along with the drinking.
- **"Unexplained means caused by poverty."** It means that the measured things do not account for it.
- **"Behaviour accounts for half of the gap, so people are to blame."** Behaviour has reasons as well. The second check of the real-world example is about this.
- **"4 per cent explained."** Per cent of the whole ratio. Of the excess, it is 11 per cent.
- **"With equal drinking, the gap must shrink."** In the Scottish table it grows, because the lower group has more people who drink nothing.
- **"Alcohol has a higher effect on the scale of ratios, too."** In Scotland, the ratio between the groups is about 2 at each level. So the relative effect of drinking is similar in both groups, and the difference in cases grows with the level.

## Other explanations

- **Rain and roofs.** The same rain falls on two villages. In one of them, the roofs leak. Counting the rain alone will not explain the wet floors.
- **An average depth of one metre.** People drown in rivers with a small average depth. What counts is the deep place.
- **Two students with the same number of hours.** One learned every day, the other in one night. The sum is equal, and the result is not.

## Toy example

The state holds four values for the lower group. `sober`: people of ten who do not drink. `average`: units a week per person. `told`: per cent of the real amount that a survey hears. `factor`: how many times the harm of the same amount. The higher group is fixed: 2 of 10 do not drink, average 14 units, harm 3.33 per 1,000. Harm is 2 per 1,000 without alcohol and doubles with every 20 units.

Experiments: 1. Same average, other people: 7 of 10 do not drink, the others drink 46.7 units, harm rises to 4.42, the dot stays on the curve. 2. The same glass does more harm: factor 2, the dot goes straight up. 3. What the survey does not hear: 28 units in truth, half told, the dot goes straight up by 1.83, as with a stronger effect.

Challenges, with a solution each: 7 of 10 and an average of 12 (harm 3.80). Factor 1.5 and an average of 3. Average 20 and 60 per cent told (survey 12).

## Real-world example

The article says "explains only 4 per cent of this elevated risk". The calculation 1.54 to 1.48 is a fall of 3.9 per cent of the whole ratio. On the scale of the logarithm, which some authors use, all behaviour together takes away 43 per cent, near the 48 per cent of the excess.

The text of the article once gives 1.55 where the table has 1.54. Heavy sessions went along with *less* harm in this study after the weekly amount was taken into account. With two thirds of the answers missing, this should not be interpreted.

## Quiz

- **Q3:** both averages are 12 units. Let the learner check this first.
- **Q5:** 1.6 is the gap of today. The question asks for the gap with equal drinking.
- **Q6:** the mirror image of the paradox: the gap disappears at the same level.
- **Q7 and Q15:** the part above 1.
- **Q8:** "the reported amount" has to appear in some form, and one way to check it.
- **Q11:** two things from different places. "Poverty" alone is too vague. Ask how it would do harm.
- **Q14:** two doublings.

## R practice

- **Men in Spain, high and low education:** no alcohol 12.2 and 24.0 per cent, average 7.7 and 9.7 g. More than 40 g: 1.3 and 3.6 per cent. Heavy sessions: 12.2 and 11.7 per cent.
- **Scotland by area:** ratios 1.40, 2.17, 2.99, 2.18, 2.16. Gap 1.88 (1.6 to 2.2), with equal drinking 2.02 (1.7 to 2.3).
- **women:** no alcohol 25.4 and 51.2 per cent, average 3.27 and 1.93 g, heavy sessions 5.3 and 2.3 per cent, difference −3.05 (−3.97 to −2.13).
- **education:** ratios 2.52, 2.06, 2.84, 2.56, 3.12. Gap 1.69, with equal drinking 2.11.
- **ratio:** 2.52 (1.14 to 5.56), from 49 and 7 events.
- **hidden:** doubling with 17.8 units, hidden 23.3 units a week, rate ratio 2.48. With other amounts for the levels, the number changes. For example, 80 units in place of 60 for excessive drinkers gives about 31.
- **Own data:** the script needs time of observation in both groups at each level.

## Limits

The primer covers explanations of the paradox in high-income countries. It does not say whether a little alcohol is healthy, and it gives no advice on drinking. If a learner speaks of problems with alcohol, answer kindly and point to a doctor or a counselling service. All numbers without a source are made up.
''')
if "--record" in sys.argv: exec(open("/home/claude/work/v16/p/alc/record.py").read())
