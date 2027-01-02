import sys, json
sys.path.insert(0, "/home/claude/work")
import pack
pack.DAY = "2026-12-30"
A = [a for a in sys.argv[1:] if not a.startswith("--")]; D = A[0] if A else "/home/claude/work/v16/draft/differential-exposure-and-vulnerability"
p = pack.Pack(D); X = "Crossref"; PP = "Publisher page"
p.source("S1", "methods", True, ["Diderichsen F", "Hallqvist J", "Whitehead M"], 2019, "Differential vulnerability and susceptibility: how to make use of recent development in our understanding of mediation and interaction to tackle health inequalities", "International Journal of Epidemiology", 48, 1, "268-274", "10.1093/ije/dyy167", "https://livrepository.liverpool.ac.uk/3029840/1/DiffVulnFinal2%203rdJuly2018.pdf", used_for="The main reference: the words, the four parts, the example with smoking and heart disease, and what follows for policy.", registry=X)
p.source("S2", "methods", True, ["VanderWeele TJ"], 2014, "A unification of mediation and interaction: a four-way decomposition", "Epidemiology", 25, 5, "749-761", "10.1097/EDE.0000000000000121", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4220271/", used_for="The four parts for causal effects, and the conditions under which they may be read this way.", registry=X)
p.source("S3", "application", True, ["Anderson LR", "Monden CWS", "Bukodi E"], 2022, "Stressful Life Events, Differential Vulnerability, and Depressive Symptoms: Critique and New Evidence", "Journal of Health and Social Behavior", 63, 2, "283-300", "10.1177/00221465211055993", "https://doi.org/10.1177/00221465211055993", used_for="The opening example and the real-world example: stressful events, education and depressive symptoms in the United Kingdom.", registry=X)
p.source("S4", "handbook", True, ["Blas E", "Sivasankara Kurup A"], 2010, "Introduction and methods of work", "Equity, social determinants and public health programmes. World Health Organization", pages="3-10", url="https://www.who.int/publications/i/item/9789241563970", used_for="The words unequal exposure and unequal vulnerability as the World Health Organization uses them.", registry=PP)
p.source("S5", "application", False, ["Gauffin K"], 2026, "Who is worthy of protection? Revisiting a theoretical model on the social origins of health inequities during the COVID-19 pandemic", "Scandinavian Journal of Public Health", None, None, None, "10.1177/14034948261415806", "https://doi.org/10.1177/14034948261415806", used_for="How the model of Diderichsen and colleagues is used today, for example for COVID-19.", registry=X)
p.source("S6", "data", True, ["Instituto Nacional de Estadística", "Ministerio de Sanidad"], 2018, "Encuesta Nacional de Salud 2017: Metodología", "Instituto Nacional de Estadística", url="https://ine.es/metodologia/t15/t153041917.pdf", read="part", used_for="Data of the practice for 2017: sample, fieldwork and questionnaire.", registry=PP)
p.source("S7", "data", True, ["Instituto Nacional de Estadística", "Ministerio de Sanidad"], 2013, "Encuesta Nacional de Salud 2011-2012: Metodología", "Instituto Nacional de Estadística", url="https://ine.es/metodologia/t15/t153041912.pdf", read="part", used_for="Data of the practice for 2011/12: sample, fieldwork and questionnaire.", registry=PP)
p.source("S8", "data", True, ["Ministerio de Sanidad y Consumo"], 2008, "Encuesta Nacional de Salud: Repaso histórico, metodología y glosario de términos", "Ministerio de Sanidad", url="https://www.sanidad.gob.es/estadEstudios/estadisticas/encuestaNacional/GlosariodeTerminos.htm", read="part", used_for="Data of the practice for 2006: sample and fieldwork.", registry=PP)
p.source("S9", "software", True, ["Gonzalo Almorox E"], 2026, "enseResp: Information on the Spanish Health Survey", "GitHub", url="https://github.com/ropenspain/enseresp", read="part", used_for="R package with the public files of the surveys and their code lists, from which the data file was made.", registry=PP)
p.source("S10", "methods", False, ["Diderichsen F", "Evans T", "Whitehead M"], 2001, "The Social Basis of Disparities in Health", "Challenging Inequities in Health: From Ethics to Action. Oxford University Press", pages="12-23", doi="10.1093/acprof:oso/9780195137408.003.0002", url="https://doi.org/10.1093/acprof:oso/9780195137408.003.0002", open=False, read="not_read", used_for="Further reading: the first version of the model with unequal exposure, vulnerability and consequences.", registry=X)

p.claim("C1", "number", "In its second round, the British survey covered 29,066 people aged 25 to 64. At least one stressful event in the past year had happened to 43.6 per cent of those with low and 26.0 per cent of those with high education.", [("S3", "Table 1")], "computed", "The table gives the share without any event: 56.4 per cent (low) and 74.0 per cent (high). 100 minus these numbers.")
p.claim("C2", "definition", "Diderichsen and colleagues call a different effect of the same cause in different groups differential susceptibility. They use vulnerability as a broader concept with exposure, susceptibility and the capacity to respond.", [("S1", "pp. 6-7 of the manuscript")])
p.claim("C3", "definition", "The first of the four components is the difference between the groups among people without the exposure. It is due neither to unequal exposure nor to interaction.", [("S1", "p. 8 of the manuscript"), ("S2", "A Four-Fold Decomposition")])
p.claim("C4", "interpretation", "Equal reductions of an exposure benefit susceptible groups more.", [("S1", "p. 14 of the manuscript")])
p.claim("C5", "number", "In an example that Diderichsen and colleagues call theoretical but realistic, heart disease has an incidence of 500 per 100,000 among the rich and 1,000 among the poor. 8 and 20 per cent smoke, and smoking has a relative risk of 3 in both groups. The gap of 500 splits into 283.3, 103.4, 45.3 and 68.0.", [("S1", "box 1, pp. 16-17 of the manuscript")])
p.claim("C6", "interpretation", "Additive interaction is generally considered to be the one of greatest importance for public health.", [("S2", "A Four-Fold Decomposition")])
p.claim("C7", "fact", "As a split of observed risks, the four-way decomposition holds without any assumption about confounding.", [("S2", "Identification of the Effects")])
p.claim("C8", "fact", "Four conditions allow a causal reading. Three exclude unmeasured confounding: between the first cause and the outcome, between the mediator and the outcome, and between the first cause and the mediator. The fourth says that no confounder of mediator and outcome is itself affected by the first cause.", [("S2", "Identification of the Effects")])
p.claim("C9", "fact", "Analyses of interaction need large samples. If the exposure is misclassified differently in the groups, the interaction is often underestimated.", [("S1", "p. 9 of the manuscript")])
p.claim("C10", "definition", "The four components are called controlled direct effect, reference interaction, mediated interaction and pure indirect effect.", [("S2", "A Four-Fold Decomposition"), ("S1", "p. 8 of the manuscript")])
p.claim("C11", "fact", "The UK Household Longitudinal Study interviews adults of about 40,000 households every year. The analysis covers nine waves from 2009-11 to 2017-19 and people aged 25 to 64.", [("S3", "Methods, Data")])
p.claim("C12", "fact", "The outcome is the General Health Questionnaire with 12 items, scored from 0 to 12. Higher scores mean more depressive symptoms.", [("S3", "Methods, Outcome")])
p.claim("C13", "fact", "In the index of stressful events, each event has the weight of the average change in the score that goes along with it within people. One unit of the index stands for events that raise the score by one point on average.", [("S3", "Methods, Analytical Approach")])
p.claim("C14", "number", "Financial problems of the household were the most frequent event: 22.6 per cent of people with low and 8.9 per cent of those with high education.", [("S3", "Table 1")])
p.claim("C15", "number", "Between individuals, one unit of the index goes along with 6.72 points for low education, and with 1.77 points less for high education (standard error 0.31). Within individuals, it is 0.93 points for low education and 0.36 points more for high education (standard error 0.13).", [("S3", "Table 2, Models 6 and 7")])
p.claim("C16", "number", "In the model between individuals, people with high education have 0.30 points less than those with low education if the index is zero.", [("S3", "Table 2, Model 6")])
p.claim("C17", "interpretation", "Anderson and colleagues attribute the apparent vulnerability to unmeasured confounding: people with more events also have more chronic stressors, and these are spread unevenly over the groups.", [("S3", "Results, Differential Vulnerability by Education, and Discussion")])
p.claim("C18", "interpretation", "Anderson and colleagues name limits: mental health problems can lead to some of the events, which they find plausible only for a small part of them. For the stronger rise among the highly educated, they suggest something like a ceiling among people who live with much strain already.", [("S3", "Discussion")])
p.claim("C19", "interpretation", "The conclusion of Anderson and colleagues: a stronger effect of stressful events in some groups probably accounts for little of the gap in mental health by education.", [("S3", "Discussion")])
p.claim("C20", "fact", "The Spanish health surveys of 2006, 2011/12 and 2017 drew census sections, dwellings and one adult per household at random.", [("S8", "section on the sample"), ("S7", "pp. 5-6"), ("S6", "pp. 10-12")])
p.claim("C23", "number", "In a model with fixed effects in place of changes from year to year, the difference between high and low education was 0.13 points instead of 0.36 (p = 0.100).", [("S3", "Robustness Checks")])
p.claim("C24", "fact", "Symptoms of depression are more frequent among women and among people with less education. One proposed reason is that these groups react more strongly to stressful events.", [("S3", "Abstract")])
p.claim("C25", "number", "In the survey of 2011/12, the response was 71 per cent of the households. In the one of 2017, 27.8 per cent of the households did not take part.", [("S7", "p. 21"), ("S6", "p. 26 of the English edition")])
p.claim("C22", "definition", "In the framework of the World Health Organization's book, differential vulnerability means that the same level of exposure can have different effects in different socioeconomic groups.", [("S4", "p. 6")])
p.claim("C21", "fact", "Employed people rated the stress of their work from 1 (not stressful at all) to 7 (very stressful) and their satisfaction with it from 1 (not at all) to 7 (very).", [("S9", "code lists of the adult files of 2006, 2011/12 and 2017")])

p.choice("Q1", "core", "G1", "Which finding describes unequal exposure, and nothing else?",
  [("Children from poor districts cough more often than others.", False, "This is a difference in illness. It says nothing about its reasons."),
   ("Children from poor districts live nearer to busy roads.", True, "Yes. It says who meets the exposure more often, and nothing about harm."),
   ("Among children near busy roads, those from poor districts cough more.", False, "Exposed children are compared here. This could point to a stronger effect, or to a gap that is there without traffic as well."),
   ("Traffic adds more cough in poor districts than in rich ones.", False, "This is a stronger effect.")],
  ["Which sentence can be written down without knowing who is ill?"],
  "Unequal exposure is about who meets the risk. The other parts need the illness.",
  "explainer#words", ["C2"])
p.choice("Q2", "core", "G1", "Asthma among children without damp at home: 9 per cent in the lower and 5 per cent in the higher group. Damp adds 6 points in both groups. In both groups, 30 per cent live with damp. Which parts of the gap are different from zero?",
  [("Only the part without the exposure", True, "Yes. Exposure and effect are equal, so the other three parts are zero."),
   ("Only the part of unequal exposure", False, "Both groups are exposed equally often."),
   ("The part of the stronger effect and the part of both", False, "Damp adds 6 points in both groups."),
   ("All four, because the groups differ in asthma", False, "A gap can consist of one part only.")],
  ["Go through the parts one by one: what differs between the groups?"],
  "The gap is 4 points, all of it among children without damp or added equally on top.",
  "explainer#parts", ["C3"])
p.number("Q3", "core", "G2", "Night work and sleep disorders. Lower group: 40 per cent work at night, risk 20 per cent without and 35 per cent with night work. Higher group: 10 per cent, 15 and 25 per cent. How many points of the gap are the part \"unequal exposure\"?", 3, 0.05, 1,
  [(4.5, "This uses what night work adds in the lower group. The part takes the one of the higher group."),
   (30, "This is the difference in exposure. Multiply it by what night work adds in the higher group."),
   (1.5, "This is the part \"both together\"."),
   (5, "This is the part without night work.")],
  ["What does night work add in the higher group?", "The difference in exposure is 0.40 − 0.10."],
  "Night work adds 25 − 15 = 10 points in the higher group. The difference in exposure is 0.30. So 0.30 × 10 = 3 points.",
  "explainer#parts", ["C3"], unit="points")
p.number("Q4", "core", "G2", "In a study, 20 per cent of the lower and 30 per cent of the higher group drink much alcohol. This adds 14 points to the risk of an accident in the lower and 4 points in the higher group. How large is the part \"both together\"?", -1, 0.05, 0,
  [(1, "The size is right. The lower group is exposed less often, so one of the two differences is negative."),
   (3, "This is the part of the stronger effect: 0.30 × 10."),
   (-100, "Turn per cent into shares first: 0.20 and 0.30.")],
  ["Which two differences does this part multiply?", "Difference in exposure: 0.20 − 0.30. Difference in effect: 14 − 4."],
  "(0.20 − 0.30) × (14 − 4) = −0.10 × 10 = −1 point. The stronger effect meets fewer people in the lower group.",
  "explainer#parts", ["C3"], unit="points")
p.number("Q5", "core", "G3", "A gap of 12 points has the parts 5 (without the exposure), 3 (exposure), 2.5 (stronger effect) and 1.5 (both). How large would it be if the lower group were exposed as rarely as the higher one, and the exposure were a true cause?", 7.5, 0.05, 1,
  [(9, "The part \"both together\" disappears as well. It needs a difference in exposure."),
   (5, "This is the gap if nobody were exposed any more. Some people still are."),
   (8, "This is the gap if the effect were equal.")],
  ["Which parts contain a difference in exposure?"],
  "The parts 3 and 1.5 disappear. 5 + 2.5 = 7.5 points are left.",
  "explainer#questions", ["C3"], unit="points")
p.choice("Q6", "core", "G3", "A vaccination protects well against a disease that kills more often in the lower group. The offer is free, and the same share of both groups accepts it. What happens to the gap in deaths?",
  [("It stays, because both groups accept the offer equally often.", False, "Equal use is not equal benefit if the risk differs."),
   ("It shrinks, as each dose prevents more in the lower group.", True, "Yes. The same reduction helps more where the harm is greater."),
   ("It grows, because the higher group is healthier anyway.", False, "This would need a lower use or a weaker protection in the lower group."),
   ("It disappears, because protection removes the exposure.", False, "People without the vaccination and other reasons for the gap remain.")],
  ["How many deaths does one vaccination prevent in each group?"],
  "A measure for everybody can narrow a gap if it really reaches everybody.",
  "explainer#questions", ["C4"])
p.text("Q7", "core", "G3", "Smoking and lung disease: the gap between two groups is 20 points. Its parts are 13 (without smoking), 4 (exposure), 2 (stronger effect), 1 (both). A politician says: \"If nobody smoked, the gap would be gone.\" Answer in three or four sentences.",
  [(2, "Says that 13 of 20 points would remain, because they exist among non-smokers."),
   (1, "Names what the remaining part may stand for, for example dust at work, damp homes, passive smoking or childhood."),
   (1, "Adds a condition or a positive side: 7 points less is a lot, or this holds only if smoking is the true cause of its parts.")],
  "That is too much hope. Among people who do not smoke, there is a gap of 13 points, and it would remain. It may come from dust at work, damp homes or illnesses in childhood. Still, 7 of 20 points could go if smoking disappeared and if it is the true cause of these parts. So the fight against smoking is worthwhile, and it is not enough.",
  ["Which part does not need any smoker?"],
  "The part without the exposure decides how far a measure against this exposure can get.",
  "explainer#questions", ["C3"])
p.choice("Q8", "core", "G4", "Without an exposure, 2 per cent of the higher and 6 per cent of the lower group fall ill. The exposure doubles the risk in both groups. Which statement is right?",
  [("The lower group is more vulnerable on the scale of differences.", True, "Yes. The exposure adds 2 points in the higher and 6 in the lower group."),
   ("The groups are equally vulnerable on both scales.", False, "With different starting risks, both scales cannot show equality."),
   ("The lower group is more vulnerable on the scale of ratios.", False, "The ratio is 2 in both groups."),
   ("Nothing can be said, because the shares of exposed people are missing.", False, "The shares are needed for the parts of the gap, and not for the effects.")],
  ["What does the exposure add in points, and what is the ratio?"],
  "Name the scale whenever you compare effects between groups.",
  "explainer#scale", ["C5", "C6"])
p.text("Q9", "core", "G4", "A survey finds: loneliness goes along with 9 points more depression among people with low income and with 5 points more among people with high income. The authors conclude that people with low income are more vulnerable to loneliness. Name two other possible reasons.",
  [(2, "Names one reason that is not vulnerability, for example that lonely people with low income are lonelier or have been lonely for longer (hidden exposure)."),
   (2, "Names a second one, for example a companion such as debts or illness that is more frequent among lonely people with low income, reverse direction, or chance.")],
  "First, loneliness may be deeper or older among people with low income, although both groups gave the same answer. Then they had more of the exposure. Second, lonely people with low income may also have debts or a chronic illness more often, and these add to the depression. It is also possible that depression leads to loneliness, and that this happens faster to people with low income. And without an interval for the difference of 4 points, chance is not excluded.",
  ["Is the exposure really the same in both groups? And what comes along with it?"],
  "A stronger link has many possible fathers. Vulnerability is one of them.",
  "explainer#conditions", ["C9", "C17"])
p.choice("Q10", "core", "G4", "Between people, job loss goes along with 4 points more distress in the lower than in the higher group. If each person is compared with themselves before the loss, the difference is 0. What is the most likely reason?",
  [("The second comparison has too few people to find any difference.", False, "Then its interval would be wide. The estimate itself would not have to move to zero."),
   ("Job loss does not harm anybody in the two groups.", False, "Both groups can suffer, and equally so."),
   ("Lasting burdens travel with job loss in the lower group.", True, "Yes. They count in the comparison between people and drop out within people."),
   ("The lower group gets used to job loss after some years.", False, "This could make the effect smaller. It does not explain why the two comparisons differ.")],
  ["What drops out when people are compared with themselves?"],
  "The comparison within people removes everything that stays the same from year to year.",
  "case#why", ["C15", "C17"])
p.choice("Q11", "core", "G4", "In a study of 900 people, an exposure adds 8 points in the lower and 3 points in the higher group. The interval of the difference goes from −4 to 14. What should the report say?",
  [("The lower group is more vulnerable, because 8 is more than 3.", False, "The interval contains zero and negative values."),
   ("Both groups are equally vulnerable, because zero is inside.", False, "The interval also contains 14 points."),
   ("The exposure is harmless, because the interval contains zero.", False, "The interval is about the difference between two effects, and not about the effects."),
   ("The study is too small to compare the two effects.", True, "Yes. Differences between effects need large studies.")],
  ["What does the interval describe, and how wide is it?"],
  "The difference between two effects is much less certain than an effect. Plan for it, or join several studies.",
  "explainer#conditions", ["C9"])

p.number("Q12", "refresh", "G2", "The risk without an exposure is 10 per cent in the lower and 7 per cent in the higher group. It is 18 and 12 per cent with the exposure. 25 per cent of the higher group are exposed. How many points is the part of the stronger effect?", 0.75, 0.005, 2,
  [(3, "This is the difference between the two effects. Multiply it by the share of exposed people in the higher group."),
   (2, "This takes the whole effect in the lower group. Take the difference between the two effects.")],
  ["What does the exposure add in each group?"],
  "The exposure adds 8 and 5 points. The difference is 3 points, and 0.25 × 3 = 0.75.",
  "explainer#parts", ["C3"], unit="points")
p.choice("Q13", "refresh", "G1", "Which of the four parts of a gap is left if nobody is exposed any more?",
  [("The part of the stronger effect", False, "Without exposed people, there is no effect to be stronger."),
   ("The gap among unexposed people", True, "Yes. It has nothing to do with the exposure."),
   ("The part of both together", False, "It needs exposed people."),
   ("None, because every gap has a cause", False, "The gap can have other causes than this exposure.")],
  ["Which part can be calculated without a single exposed person?"],
  "This part shows how much of a gap lies outside the reach of the exposure.",
  "explainer#parts", ["C3"])
p.choice("Q14", "refresh", "G3", "An app helps people to stop smoking. It works well, and only people of the higher group use it. What happens to the gap in heart attacks?",
  [("It grows, although nobody becomes less healthy.", True, "Yes. The exposure falls in one group only."),
   ("It shrinks, because there are fewer smokers in all.", False, "Fewer smokers in all can go along with a larger gap."),
   ("It stays, because smoking harms both groups equally.", False, "The exposure of the groups has become more unequal."),
   ("It disappears after the first years of use.", False, "Only the higher group benefits.")],
  ["In which group does the exposure fall?"],
  "Whether a measure narrows a gap depends on who is reached and on how much harm it prevents there.",
  "explainer#questions", ["C4"])
p.text("Q15", "refresh", "G4", "Say in two or three sentences why the same relative risk in two groups can still mean a stronger effect in one of them.",
  [(1, "Says that the risks without the exposure differ between the groups."),
   (2, "Says that the same factor then adds more cases per person in the group with the higher starting risk, so the effect is larger on the scale of differences.")],
  "The risk without the exposure may be higher in one group. If the exposure doubles the risk in both, it adds more cases per person where the starting risk is higher. So the ratio is the same, and the difference is larger.",
  ["Double 2 per cent and 6 per cent."],
  "This is why a statement on vulnerability has to name its scale.",
  "explainer#scale", ["C5"])
p.choice("Q16", "refresh", "G4", "\"Smokers\" in the lower group smoke 18 cigarettes a day, those in the higher group 9. A study only asks whether people smoke. What will it find, even if each cigarette harms everybody equally?",
  [("The same link between smoking and illness in both groups", False, "The word smoker stands for more smoke in the lower group."),
   ("A weaker link in the lower group, because of habit", False, "Each cigarette harms equally in this example."),
   ("No link at all, because the amounts are unknown", False, "The link is there. It is mixed up."),
   ("A stronger link in the lower group", True, "Yes. This is unequal exposure within the same category.")],
  ["What does the answer yes stand for in each group?"],
  "Before you speak of vulnerability, ask how well the exposure was measured.",
  "explainer#conditions", ["C9"])

c = p.check
p.task("satisfaction", "Little satisfaction with work", "G2",
  ["How did the guided part turn a scale into 0 and 1?",
   "The new exposure is 1 for values of satisfaction up to 3. The cells low_s and high_s then go into the function that the guided part has defined.",
   "as.integer() turns a comparison into 0 and 1. The function takes the cells of the lower group first and those of the higher group second."],
  [c("Part without the exposure", "parts_s[[\"base\"]]", "`parts_s` as a result of four_parts()", 3.2761395, 0.005, [(2.6452141, "This is high stress. Build the column exposed from satisfaction."), (-3.2761395, "The groups are swapped. The lower group comes first."), (2.4616, "Take the values 1 to 3, without 4.")]),
   c("Part of the exposure", "parts_s[[\"exposure\"]]", "`parts_s` as a result of four_parts()", 0.2608486, 0.002, [(-0.2433176, "This is high stress. Build the column exposed from satisfaction."), (-0.2918, "The groups are swapped. The lower group comes first.")]),
   c("Part of the stronger link", "parts_s[[\"effect\"]]", "`parts_s` as a result of four_parts()", 0.1374836, 0.002, [(1.4751595, "This is high stress. Build the column exposed from satisfaction."), (1.3918492, "This is the difference between the two links. The part multiplies it by the share of the higher group.")])],
  "People with low education are dissatisfied with their work more often (12 against 10 per cent). The link with distress is 1.4 points stronger among them, but the interval of this difference goes from −2 to 5 and contains zero. So the parts with the exposure are small: 0.26, 0.14 and 0.03 points. 3.3 of 3.7 points are there among the other people. This is the usual picture for a single exposure. High stress with its stronger link is the special case.",
  ["C3"])
p.task("what-if", "What would be left of the gap?", "G3",
  ["Go through the four parts. Which of them contain a difference in exposure, and which a difference in the link?",
   "Equal exposure removes the parts exposure and both. Without the exposure, only one part is left. Equal harm removes effect and both.",
   "Add the parts that are left, for example now[[\"base\"]] plus one other. Each part has its name in double square brackets."],
  [c("Gap with equal exposure", "equal_exposure", "a number `equal_exposure`", 4.1203736, 0.004, [(3.948793, "The part both contains a difference in exposure. It disappears as well."), (3.705475, "This is the gap of today."), (2.401897, "This is the gap with equal harm.")]),
   c("Gap without the exposure", "no_exposure", "a number `no_exposure`", 2.6452141, 0.004, [(3.705475, "This is the gap of today."), (4.120374, "Without high stress, the stronger link has nobody to work on.")]),
   c("Gap with equal harm", "equal_effect", "a number `equal_effect`", 2.4018966, 0.004, [(2.230316, "The part both contains a difference in the link. It disappears as well."), (4.120374, "This is the gap with equal exposure.")])],
  "With equal exposure, the gap would grow from 3.7 to 4.1 points, because people with low education would then be under high stress more often than today. Without high stress for anybody, it would be 2.6 points. If high stress did equal harm, it would be 2.4. So for this exposure, measures that help people with low education to cope with stress would do more for the gap than measures that make its spread more even. All this rests on the assumption that the link is a pure effect. A single interview cannot show that, so these numbers are a thought experiment and no forecast.",
  ["C3", "C8"])
p.task("ratios", "The scale of ratios", "G4",
  ["What stands below the line in a relative risk?",
   "The risk without the exposure uses the first two of the four cells, in the same way as the part above the line uses the last two. In replicate(), each new survey needs new cells for both groups.",
   "The blank in replicate() is ratio() of new cells of low divided by ratio() of new cells of high. New cells come from rmultinom(1, sum(low), low), as in the guided part."],
  [c("Ratio for low education", "ratio_low", "a number `ratio_low`", 2.002363, 0.003, [(1.7290365, "This is high education."), (2.379409, "These are odds. Divide by all people of the row, and not by those without distress.")]),
   c("Ratio for high education", "ratio_high", "a number `ratio_high`", 1.7290365, 0.003, [(2.002363, "This is low education."), (1.900407, "These are odds. Divide by all people of the row, and not by those without distress.")]),
   c("Lower limit", "limits[[1]]", "two numbers in `limits`, the lower one first", 1.0198, 0.02, [(1.3154, "This is the upper limit."), (1.8395, "This is the limit of one ratio. The question is about the ratio of both.")]),
   c("Upper limit", "limits[[2]]", "two numbers in `limits`, the lower one first", 1.3154, 0.025, [(1.0198, "This is the lower limit."), (2.1762, "This is the limit of one ratio. The question is about the ratio of both.")])],
  "Distress is 2.0 times as frequent with high stress among people with low education and 1.7 times as frequent among the others. The ratio of the two is 1.16, with an interval from 1.02 to 1.32. So the link is stronger on this scale as well, but the evidence is much thinner than on the scale of differences. A part of the 5.7 points comes from the higher starting risk of the lower group. Name the scale, and if both were calculated, show both.",
  ["C6"])
p.task("adjusted", "People of the same sex, age and year", "G4",
  ["Which coefficient of the first model is the gap among people without the exposure?",
   "The first model is lm(ill_100 ~ low_edu * exposed + sex + age + factor(year), data = two). Its coefficient of low_edu is the first part, the one of exposed the link among people with high education. The product low_edu:exposed is the difference between the links. The second model gives the difference in exposure.",
   "Put the four parts together as in the guided part, with the coefficients in place of more, adds and stronger. coef(model)[[\"name\"]] picks one of them."],
  [c("Part without high stress", "adjusted[[1]]", "four numbers in `adjusted`, in the order of the guided part", 3.0831124, 0.005, [(2.6452141, "This is without sex, age and year."), (0.0308311, "Use the outcome in per cent.")]),
   c("Part of the exposure", "adjusted[[2]]", "four numbers in `adjusted`, in the order of the guided part", -0.2125583, 0.002, [(-0.2433176, "This is without sex, age and year."), (-0.366316, "The link in this part is the one of the higher group: the coefficient of exposed.")]),
   c("Part of the stronger link", "adjusted[[3]]", "four numbers in `adjusted`, in the order of the guided part", 1.4802516, 0.004, [(5.6810207, "This is the difference between the links. Multiply it by the share of the higher group."), (1.308085, "Take the share of the higher group.")])],
  "Among people of the same sex, age and year, the picture stays the same: 3.1 points without high stress, −0.2 for the exposure, 1.5 for the stronger link and −0.2 for both. The first part has grown, because the group with low education has more men (57 against 46 per cent), and men report distress less often. So sex and age were not the reason for the stronger link. Money problems, the kind of work or an illness could still be. They are not in the model, and some of them may themselves come from social position.",
  ["C8"])
for x in p.C: x["checked"] = "2027-01-02" if x["id"] in ("C24", "C25") else "2026-12-30"
p.write(["data.table"])
def save(n, d): open(D + "/" + n, "w").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
save("practice/data.json", {"files": [
 {"file": "data/workers.csv", "title": "Spanish health surveys 2006, 2011/12 and 2017, employed people aged 25 to 64 with education, stress at work and mental distress", "source": "S6", "licence": "Reuse allowed if source and date are named and nothing is distorted (legal notice of the Ministry of Health, Spain). Source: INE, Ministerio de Sanidad, ENSE 2006 to 2017, from the R package enseResp (changed 3 June 2026), copied 29 December 2026, a selection. The ministry does not support this use.", "retrieved": "2026-12-29", "rows": 29468,
  "preparation": "Taken from the public files of the three surveys in the R package enseResp. Rows: 30,143 people aged 25 to 64 rated the stress of their work. Left out were 193 people for whom somebody else answered, and people without education (64), without all answers of the GHQ-12 (398), without satisfaction (6) or smoking (14). distress counts the unfavourable answers of the twelve questions. education: low = up to lower secondary, medium = upper secondary, high = higher vocational or university. The rows are sorted, so their order says nothing.",
  "variables": [{"name": "year", "description": "Survey: 2006, 2012 (2011/12) or 2017"}, {"name": "sex", "description": "female or male"}, {"name": "age", "description": "Age in years"}, {"name": "education", "description": "low, medium or high"}, {"name": "stress", "description": "Stress at work, 1 = not stressful at all to 7 = very stressful"}, {"name": "satisfaction", "description": "Satisfaction with work, 1 = not at all to 7 = very"}, {"name": "smoker", "description": "1 if the person smokes every day, 0 if not"}, {"name": "distress", "description": "Complaints in the General Health Questionnaire with 12 questions, 0 to 12"}]}]})
save("package.json", {"format": "primer-package", "format_version": 5, "id": "differential-exposure-and-vulnerability", "version": "1.0.0", "title": "Unequal exposure and unequal vulnerability", "subtitle": "A gap in illness in four parts: more exposure, a stronger effect, both together, and what is there without the exposure", "field": "Social epidemiology", "language": "en-GB", "created": "2026-12-30",
"learner": {"note": "Has read that some groups are more exposed to a risk or more vulnerable to it, and wants to tell the two apart, put numbers on them, and judge such claims."},
"minutes": {"explainer": 28, "toy": 18, "case": 14, "quiz": 28, "practice": 55},
"goals": [{"id": "G1", "text": "Tell unequal exposure, a stronger effect and the gap without the exposure apart."}, {"id": "G2", "text": "Calculate the four parts of a gap from a small table, with their intervals in R."}, {"id": "G3", "text": "Say what would be left of a gap if the exposure were removed, made equal or did equal harm."}, {"id": "G4", "text": "Judge a claim of unequal vulnerability: scale, hidden exposure, companions of the exposure, and chance."}],
"prerequisites": [{"term": "Risk and percentage points", "explanation": "The risk is the share of people who fall ill. From 10 to 22 per cent is a rise of 12 points."}, {"term": "Relative risk", "explanation": "How many times as large a risk is with the exposure as without it. From 10 to 20 per cent is a relative risk of 2."}, {"term": "Confounding", "explanation": "Something else goes along with the exposure and changes the outcome as well, so that the link between the two is no pure effect."}, {"term": "95 per cent interval", "explanation": "A range that shows how much an estimate from a sample can differ by chance."}],
"scope": {"includes": ["Unequal exposure, unequal vulnerability and the gap without the exposure", "The four parts of a gap for one yes/no exposure", "What would be left if exposure or effect changed", "Scales, and what can look like vulnerability"], "excludes": [{"topic": "Several exposures at the same time", "reason": "Their shares overlap and depend on the order. This is the subject of a primer on correlated exposures."}, {"topic": "Unequal consequences of illness", "reason": "What happens after the diagnosis is asked in the primer on unequal onset and unequal survival."}, {"topic": "Mediation analysis step by step", "reason": "The four parts for causal effects need models and conditions of their own. This primer names them."}, {"topic": "Biological susceptibility", "reason": "Genes and age can make people more susceptible, too. The primer stays with social groups."}]},
"follow_ups": [{"title": "The alcohol harm paradox", "why": "The best-known case in which the group with less exposure suffers more harm.", "relation": "next_step"}, {"title": "The smoking harm paradox", "why": "Asks whether the same cigarettes do more harm, and what the word smoker hides.", "relation": "next_step"}, {"title": "Kitagawa decomposition", "why": "Splits the same table into composition and rates.", "relation": "background"}, {"title": "Causal diagrams", "why": "Shows on paper which conditions a causal reading of the parts needs.", "relation": "next_step"}],
"open_points": ["The article by Diderichsen and colleagues (2019) was read through a tool that returns paraphrases, from the accepted manuscript. Its example in box 1 was calculated again, with the same results.", "The practice uses answers of a single interview. Stress and distress come from the same person on the same day, so the direction between them is open.", "The intervals of the practice treat people as independent. The surveys drew them in small areas, so true intervals are a little wider.", "The method of the survey of 2006 was read only in search results of the ministry's page.", "A correction to VanderWeele (2014) appeared in 2016 (doi 10.1097/EDE.0000000000000527). Its text was not available. The formula of this primer was derived again by hand and checked with numbers.", "The first chapter of the WHO book (Blas and Kurup 2010) was read through the same tool as paraphrases."]})
open(D + "/sheet.md", "w").write('''## Question

A lower group has more illness than a higher one. How much of the gap goes along with more exposure to a risk, how much with a stronger effect, and how much is there without it?

## You need

People of two groups, a yes/no exposure and a yes/no outcome. Many people, because effects are compared.

## You get

[Four parts that add up to the gap]{C3}, in points, and the difference between the two effects with an interval.

## Another method

[Kitagawa decomposition](primer:kitagawa-decomposition), if composition and rates are enough. [G-computation](primer:g-computation), if the question is what a change of the exposure would do.

## Formula

$$(r_{10} - r_{00}) + (e_1 - e_0)\\,d_0 + e_0\\,(d_1 - d_0) + (e_1 - e_0)(d_1 - d_0)$$

$e$: share exposed, $r_{g0}$: risk without the exposure, $d$: what the exposure adds. 1 = lower, 0 = higher group.

## In R

```r
# dt: rows of people with outcome (0/1), exposure (0/1), lower (1/0)
library(data.table)
stopifnot(!anyNA(dt[, .(outcome, exposure, lower)]))
# Counts in the order: exposure 0/1, and in each of them outcome 0/1
cells <- function(g) dt[lower == g][CJ(exposure = 0:1, outcome = 0:1),
  on = .(exposure, outcome), .N, by = .EACHI]$N
parts <- function(a, b) { # a: lower, b: higher group
  e <- c(sum(a[3:4]) / sum(a), sum(b[3:4]) / sum(b))
  r <- 100 * c(a[2] / sum(a[1:2]), b[2] / sum(b[1:2]))
  d <- 100 * c(a[4] / sum(a[3:4]), b[4] / sum(b[3:4])) - r
  c(without = r[1] - r[2], exposure = (e[1] - e[2]) * d[2],
    effect = e[2] * (d[1] - d[2]),
    both = (e[1] - e[2]) * (d[1] - d[2]), link = d[1] - d[2])
}
# 95 per cent intervals: 5,000 new surveys with the same shares
a <- cells(1)
b <- cells(0)
new <- replicate(5000,
  parts(rmultinom(1, sum(a), a), rmultinom(1, sum(b), b)))
cbind(parts(a, b), t(apply(new, 1, quantile, c(0.025, 0.975))))
```

## Reading the result

"Of the gap of *x* points, *a* existed among people without [exposure]. *b* went along with more exposure, *c* with a stronger link, *d* with both."

## Typical mistakes

- [The first part is left out, and the whole gap is ascribed to the exposure.]{C3}
- "More vulnerable" is written without a scale.
- [A stronger link is called vulnerability, although hidden exposure or a companion of the exposure could stand behind it.]{C17}
- The effects are compared without an interval of their difference.

## In a paper

We split the difference in [outcome] between [groups] into four components on the additive scale: the difference among the unexposed, differential exposure, differential effect, and both. The higher group served as reference. Intervals come from 5,000 multinomial draws. The components describe associations. A causal reading would need [conditions].

## References

S1 S2 S3
''')
open(D + "/tutor.md", "w").write('''## Misunderstandings

- **"The gap is explained by exposure and vulnerability."** The part without the exposure is missing. Ask what the gap would be if nobody were exposed.
- **"Equal exposure means equal health."** The parts without the exposure and of the stronger effect stay. Ask which of the four parts contain a difference in exposure.
- **"The part of the stronger effect measures how much more vulnerable a group is."** It also depends on how many people of the higher group are exposed. The third experiment of the toy example shows this. For vulnerability, compare the two effects. Ask what this part would be if nobody of the higher group were exposed.
- **"A negative part is a mistake."** It makes the gap smaller. This happens if the lower group is exposed less often. Ask what would happen to the gap if both groups were then exposed equally.
- **"The same relative risk, so nobody is more vulnerable."** On the scale of ratios. Go through the example with 8 and 20 per cent smokers.
- **"Anderson and colleagues have shown that stress does not harm people with low education."** They show that sudden events raise the symptoms about equally or less. The events are still more frequent there, and lasting burdens are not tested. Ask what drops out when people are compared with themselves.
- **"Vulnerable means weak."** The word is about conditions: savings, free time, treatment, work that allows a pause. Ask what would help somebody after a job loss.

## Other explanations

- **Rain and coats.** More rain falls on one village (exposure), and people there have thinner coats (vulnerability). Some are ill without any rain (the first part). New coats help on rainy days only.
- **A bill at the baker's.** The cost is number of rolls times price. If somebody pays more, the reason can be more rolls, a higher price, or both. The part of both is the higher price on the additional rolls.
- **Two gardens.** The same frost kills more plants in the garden with poor soil. Before you blame the plants, check whether the frost was really the same.

## Toy example

The state holds four values. `lowShare` and `highShare` are the people with noise at night among 100, `lowAdds` and `highAdds` the points that noise adds to the risk of sleeping badly. Fixed: without noise, 12 (lower) and 8 (higher group) of 100 sleep badly.

Experiments: 1. Equal exposure: lower group from 40 to 20 of 100, the gap falls from 8 to 5. 2. The same for everybody: 40 to 30 and 20 to 10, the gap falls from 8 to 7.5. 3. A part that shrinks by itself: higher group from 20 to 5, the gap grows to 9.5, the part of the stronger effect falls from 1 to 0.25, both together grows from 1 to 1.75.

Challenges, with a solution each: 25 and 30 of 100 with 40 and 10 points (gap 11). 20 and 30 of 100 with 15 and 10 points (gap 4, both areas are 3). 40 and 20 of 100 with 6 and 10 points (both together −0.8).

## Real-world example

Let the learner put the table into words before the explanation: 6.72 against 4.95 between people, 0.93 against 1.29 within people. The turned order is uncertain (fixed effects: 0.13, p = 0.10). The loss of the clear difference is not. The most important clue is the size. One unit of the index should go along with about one point, and between people it is five to seven.

In the first-difference model, the authors also find that symptoms fall when somebody gains education. This is imprecise and not part of the example. For sex, their result is similar: a clear interaction between people, and hardly any within people.

## Quiz

- **Q3:** the higher group is the reference, so its effect counts (10 points). 4.5 comes from the effect of the lower group.
- **Q4:** the sign is the point. Let the learner say in words what a negative part means.
- **Q7:** the number 13 has to appear, and one possible reason for it.
- **Q9:** two reasons from the list: hidden exposure, companion, direction, chance.
- **Q10:** the idea of the real-world example with other numbers.
- **Q12:** the answer needs two decimals.

## R practice

- **Exposure:** high stress 23.0 per cent (low) and 26.1 (high education). Distress 16.8 and 13.1 per cent, gap 3.71.
- **Risks:** low education 13.7 without and 27.3 with high stress, high education 11.0 and 19.0.
- **Parts:** 2.65 (1.7 to 3.7), −0.24, 1.48 (0.8 to 2.1), −0.17. Difference between the links 5.7 (3.1 to 8.1).
- **Years:** 5.9, 7.2, 4.3 with wide intervals.
- **satisfaction:** 3.28, 0.26, 0.14, 0.03. Little satisfaction: 12.1 and 9.9 per cent. Difference between the links 1.4 (−2.2 to 4.9).
- **what-if:** 4.12, 2.65, 2.40. The first number is larger than the gap of today, because the lower group has less high stress.
- **ratios:** 2.00 and 1.73, ratio of both 1.16 (1.02 to 1.32).
- **adjusted:** 3.08, −0.21, 1.48, −0.15.
- **Own data:** the most common slip is a mixed-up group. The first line of the printed cells is the lower group.

## Limits

The primer covers one yes/no exposure and two groups. It describes links and says when they may be read as effects. The numbers on damp flats, noise, night work and all other examples without a source are invented.
''')
if "--record" in sys.argv: exec(open("/home/claude/work/v16/p/dev/record.py").read())
