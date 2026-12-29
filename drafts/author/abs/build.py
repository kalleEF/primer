"""Claims, sources, quiz and tasks of the primer on absolute and relative inequality"""
import sys, json
sys.path.insert(0, "/home/claude/work")
import pack
pack.DAY = "2026-12-29"
D = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/work/v16/draft/absolute-and-relative-inequality"
p = pack.Pack(D)

# ---- sources -------------------------------------------------------------------------------------
p.source("S1", "application", True, ["Mackenbach JP", "Kulhánová I", "Artnik B", "Bopp M", "Borrell C", "Clemens T", "Costa G", "Dibben C", "Kalediene R", "Lundberg O", "Martikainen P", "Menvielle G", "Östergren O", "Prochorskas R", "Rodríguez-Sanz M", "Strand BH", "Looman CWN", "de Gelder R"], 2016, "Changes in mortality inequalities over two decades: register based study of European countries", "BMJ", 353, None, "i1732", "10.1136/bmj.i1732", "https://doi.org/10.1136/bmj.i1732", used_for="The real-world example, the opening, and the argument for the absolute view.", registry="Crossref")
p.source("S2", "handbook", True, ["World Health Organization"], 2024, "Health inequality monitoring: harnessing data to advance health equity. Chapters 19, 20 and 22", "World Health Organization", url="https://whoequity.github.io/book_2024", read="part", used_for="The current WHO handbook: simple measures, the choice of groups, limits of a comparison of two groups, and trends in both measures.", registry="Publisher page")
p.source("S3", "teaching", True, ["Schlotheuber A", "Hosseinpoor AR"], 2022, "Summary Measures of Health Inequality: A Review of Existing Measures and Their Application", "International Journal of Environmental Research and Public Health", 19, 6, "3697", "10.3390/ijerph19063697", "https://doi.org/10.3390/ijerph19063697", read="part", used_for="Definitions of difference and ratio as WHO uses them.", registry="Crossref", notice="A correction of June 2022 (doi 10.3390/ijerph19126969) replaced two appendix tables and repaired formatting. It states that the scientific conclusions are unaffected.")
p.source("S4", "methods", True, ["Houweling TAJ", "Kunst AE", "Huisman M", "Mackenbach JP"], 2007, "Using relative and absolute measures for monitoring health inequalities: experiences from cross-national analyses on maternal and child health", "International Journal for Equity in Health", 6, None, "15", "10.1186/1475-9276-6-15", "https://doi.org/10.1186/1475-9276-6-15", used_for="How both measures depend on the level of the outcome, and what follows for comparisons.", registry="Crossref")
p.source("S5", "methods", True, ["Moonesinghe R", "Beckles GLA"], 2015, "Measuring health disparities: a comparison of absolute and relative disparities", "PeerJ", 3, None, "e1438", "10.7717/peerj.1438", "https://doi.org/10.7717/peerj.1438", used_for="The conditions under which both measures move in opposite directions, and the argument for the relative view.", registry="Crossref")
p.source("S6", "methods", True, ["Kjellsson G", "Gerdtham UG", "Petrie D"], 2015, "Lies, Damned Lies, and Health Inequality Measurements: Understanding the Value Judgments", "Epidemiology", 26, 5, "673-680", "10.1097/EDE.0000000000000319", "https://doi.org/10.1097/EDE.0000000000000319", used_for="Why a relative measure depends on the side of the outcome that is counted.", registry="Crossref")
p.source("S7", "methods", True, ["King NB", "Harper S", "Young ME"], 2012, "Use of relative and absolute effect measures in reporting health inequalities: structured review", "BMJ", 345, None, "e5774", "10.1136/bmj.e5774", "https://doi.org/10.1136/bmj.e5774", used_for="How often articles report only one of the two measures, and what guidelines recommend.", registry="Crossref")
p.source("S8", "methods", True, ["Altman DG", "Bland JM"], 2003, "Interaction revisited: the difference between two estimates", "BMJ", 326, 7382, "219", "10.1136/bmj.326.7382.219", "https://doi.org/10.1136/bmj.326.7382.219", read="part", used_for="The interval of a difference between two estimates, also for two ratios. Read in excerpts.", registry="Crossref")
p.source("S9", "methods", True, ["Greenland S", "Senn SJ", "Rothman KJ", "Carlin JB", "Poole C", "Goodman SN", "Altman DG"], 2016, "Statistical tests, P values, confidence intervals, and power: a guide to misinterpretations", "European Journal of Epidemiology", 31, 4, "337-350", "10.1007/s10654-016-0149-3", "https://doi.org/10.1007/s10654-016-0149-3", read="part", used_for="What two overlapping intervals say about a difference. The list of misinterpretations was read.", registry="Crossref")
p.source("S10", "policy", False, ["Low A", "Low A"], 2006, "Importance of relative measures in policy on health inequalities", "BMJ", 332, 7547, "967-969", "10.1136/bmj.332.7547.967", "https://doi.org/10.1136/bmj.332.7547.967", read="part", used_for="An early plea for relative targets in health policy. Read in excerpts.", registry="Crossref")
p.source("S11", "data", True, ["Instituto Nacional de Estadística", "Ministerio de Sanidad"], 2013, "Encuesta Nacional de Salud 2011-2012: Metodología", "Instituto Nacional de Estadística", url="https://ine.es/metodologia/t15/t153041912.pdf", read="part", used_for="Data of the practice for 2011/12: sample, fieldwork, interviews and weights.", registry="Publisher page")
p.source("S12", "data", True, ["Instituto Nacional de Estadística", "Ministerio de Sanidad"], 2025, "Encuesta de Salud de España 2023 (ESdE 2023): Metodología", "Instituto Nacional de Estadística", url="https://ine.es/metodologia/t15/esde23_meto.pdf", read="part", used_for="Data of the practice for 2023: sample, fieldwork, interviews and weights.", registry="Publisher page")
p.source("S13", "software", False, ["Gonzalo Almorox E"], 2026, "enseResp: Information on the Spanish Health Survey", "GitHub", url="https://github.com/ropenspain/enseresp", read="part", used_for="R package with the public files of the surveys and their code lists, from which the data file was made.", registry="Publisher page")
p.source("S14", "software", False, ["Lumley T"], 2004, "Analysis of Complex Survey Samples", "Journal of Statistical Software", 9, 8, None, "10.18637/jss.v009.i08", "https://doi.org/10.18637/jss.v009.i08", read="part", used_for="The R package survey, which calculates the intervals of the practice. The help pages of version 4.5 were read.", registry="Crossref")

p.source("S15", "data", False, ["Ministerio de Sanidad"], 2026, "Aviso legal", "Ministerio de Sanidad", url="https://www.sanidad.gob.es/avisoLegal", read="part", used_for="The terms for the reuse of the Spanish survey data.", registry="Publisher page")

# ---- statements ----------------------------------------------------------------------------------
p.claim("C1", "fact", "Reducing inequalities in health between socioeconomic groups is one of the great challenges for public health, even in the welfare states of Europe. A target of the World Health Organization from 1985, renewed in 1998, was to make health inequalities smaller by 25 per cent. Several European countries, among them England, Finland and Lithuania, adopted national targets to reduce social inequalities in mortality.", [("S1", "Introduction, first paragraph")])
p.claim("C2", "fact", "Between about 1990 and 2010, mortality fell among people with low and with high education in most of eleven European populations. Relative inequalities widened almost everywhere. Absolute inequalities narrowed in several populations, by up to 35 per cent, particularly among men.", [("S1", "Abstract, results, and Discussion, first paragraph")])
p.claim("C3", "number", "Of 344 articles on social inequalities in health that ten leading journals published in 2009, 75 per cent reported only relative measures in the full text, 18 per cent only absolute measures, and 7 per cent both.", [("S7", "Abstract, results, and Table 2")])
p.claim("C4", "number", "Among the articles that reported only relative measures of inequality, 46 per cent (119 of 258) contained no information on absolute baseline risks, so readers could not calculate absolute measures.", [("S7", "Abstract, results")])
p.claim("C5", "definition", "The difference between the values of two groups is an absolute measure of inequality. It keeps the unit of the health indicator, such as percentage points, and is 0 if there is no inequality.", [("S2", "Chapter 20, section Calculating difference"), ("S3", "sections 3 and 3.1")])
p.claim("C6", "definition", "The ratio of the values of two groups is a relative measure of inequality. It has no unit and is 1 if there is no inequality. A ratio multiplies, so 0.5 describes the same distance as 2, seen from the other group. On a logarithmic scale, both lie equally far from 1.", [("S2", "Chapter 20, section Calculating ratio, and Box 20.1"), ("S3", "sections 3 and 3.1")])
p.claim("C7", "fact", "If the groups have an order, such as levels of education or income, difference and ratio usually compare the most and the least advantaged group. Values of groups in the middle are left out.", [("S3", "section 3.1, first paragraph"), ("S2", "Chapter 20, sections Ordered dimensions of inequality, and Strengths and limitations")])
p.claim("C8", "fact", "If an outcome becomes rarer in two groups, the ratio rises when the percentage decline is smaller in the group that is worse off, and the difference falls when the decline in points is larger in that group. Both can happen at the same time.", [("S2", "Chapter 22, section Using absolute and relative measures to assess trends"), ("S5", "Methods, third paragraph, and Conclusion"), ("S1", "Abstract, results")])
p.claim("C9", "fact", "If an outcome falls in one group and rises in the other, both measures move in the same direction: both fall if the group that is worse off improves, and both rise if it falls further behind, as long as the order of the groups stays the same.", [("S5", "Methods, fourth paragraph")])
p.claim("C10", "fact", "If an outcome becomes more frequent in both groups, the difference can grow while the ratio shrinks.", [("S5", "Methods, second paragraph, and Conclusion")])
p.claim("C11", "interpretation", "Outcomes such as illness have two sides, the ill and the healthy. A relative measure can order populations differently for each side, and the choice of a side contains a value judgement of its own.", [("S6", "sections on bounded health variables, and Figure 3")])
p.claim("C12", "interpretation", "Houweling and colleagues warn against using common definitions of an outcome as positive or negative without thinking. Each definition shows another aspect of reality, and it can make sense to give the inequality for both.", [("S4", "section Implications for monitoring health inequalities")])
p.claim("C13", "fact", "A small ratio is unavoidable if an outcome is very frequent, and a small difference if it is very rare or very frequent. Houweling and colleagues call this a necessity and no accomplishment.", [("S4", "section Mathematical ceilings, and Summary"), ("S2", "Chapter 22, Box 22.1")])
p.claim("C14", "fact", "Ratios such as relative risks are analysed on the logarithmic scale, since the logarithms come closer to a normal distribution. The result is then transformed back.", [("S8", "p. 219, paragraph on relative risks and odds ratios")])
p.claim("C15", "fact", "Two 95 per cent intervals can overlap although a test finds a difference between the two estimates. A comparison therefore needs an estimate and an interval of its own.", [("S9", "section on common misinterpretations of confidence intervals, item 21")])
p.claim("C16", "fact", "Over the two decades of the European study, the groups with low education became much smaller. The authors note that a group which has become small may hold a more extreme position, and that this alone could widen a gap.", [("S1", "Discussion, limitations")])
p.claim("C17", "position", "Mackenbach and colleagues hold that a falling difference is valuable even if the ratio rises, because the absolute excess of deaths affects people's lives, and not the relative excess of an event that becomes ever rarer.", [("S1", "Introduction, list of possible outcomes")])
p.claim("C18", "position", "Moonesinghe and Beckles hold that absolute measures may be most useful for progress in reducing a gap, and relative ones for the question whether it is being eliminated. When an outcome declines in both groups, the gap can only disappear if the relative gap declines as well.", [("S5", "Results and Discussion, last paragraphs, and Conclusion")])
p.claim("C19", "fact", "The reporting guidelines CONSORT for trials and STROBE for observational studies recommend to report absolute and relative measures whenever possible. The WHO handbook says that both should be calculated and considered together.", [("S7", "Introduction, first paragraph"), ("S2", "Chapter 19, section Absolute versus relative summary measures")])
p.claim("C20", "fact", "For the difference of two estimates that are independent, the squared standard errors are added up. The 95 per cent interval reaches 1.96 standard errors to each side.", [("S8", "p. 219, first paragraphs")])
p.claim("C21", "fact", "The study used data of eleven European populations, in which deaths could be related to the education reported in a census. It compared people with low and with high education in about 1990 to 1994 and 2005 to 2009.", [("S1", "Abstract, setting, and Methods, sections Data and Analysis")])
p.claim("C22", "fact", "The analyses by education cover the ages 35 to 79 years, with some exceptions. All rates are standardised for age with the European Standard Population.", [("S1", "Methods, section Analysis")])
p.claim("C23", "fact", "Reports since the targets of the 1980s and 1990s had suggested that inequalities in mortality widened, both in countries with targets and in many others.", [("S1", "Introduction, second paragraph")])
p.claim("C24", "number", "Men, low minus high education, deaths per 100,000 person-years with 95 per cent intervals, 1990-94 and 2005-09. Finland 658 (631 to 683) and 667 (647 to 686), Switzerland 688 (663 to 712) and 557 (531 to 585), Scotland 681 (542 to 821) and 502 (419 to 580), Lithuania 569 (521 to 618) and 1722 (1667 to 1776).", [("S1", "Table 1")])
p.claim("C39", "number", "Men, ratio of the death rates with low and with high education, with 95 per cent intervals, 1990-94 and 2005-09. Finland 1.66 (1.62 to 1.70) and 2.06 (2.02 to 2.11), Switzerland 1.86 (1.82 to 1.90) and 2.10 (2.03 to 2.17), Scotland 1.81 (1.56 to 2.15) and 1.83 (1.64 to 2.04), Lithuania 1.56 (1.49 to 1.63) and 2.89 (2.79 to 3.00).", [("S1", "Table 1")])
p.claim("C25", "number", "Difference and ratio of the same two rates contain both of them: the rate of the group with high education is the difference divided by the ratio minus 1. For men in Switzerland, this gives about 800 and 1,488 deaths in 1990-94, and 506 and 1,063 in 2005-09.", [("S1", "Table 1")], "computed", "688 / 0.86 = 800, 800 + 688 = 1488; 557 / 1.10 = 506.4, 506.4 + 557 = 1063.4. The published ratios have two decimals, so the rates are exact to about 1 per cent.")
p.claim("C26", "interpretation", "The authors conclude that trends have been more favourable in most countries than is commonly assumed. They see the smaller absolute gaps more as a side effect of changes in the whole population, in behaviour, prevention and treatment, and less as a success of policies aimed at inequality.", [("S1", "Abstract, conclusions")])
p.claim("C27", "fact", "The authors also calculated the relative and the slope index of inequality, which take the sizes of the groups into account. The patterns were similar, but the changes of both indices were often more favourable, because the group with low education had become smaller.", [("S1", "Results, first paragraphs, and Discussion, limitations")])
p.claim("C28", "fact", "In England and Wales, low and medium education had to be combined. The data for Spain and Italy come from Barcelona and Turin. For Lithuania, the authors lowered the first values, because its older data were known to overestimate inequality, and deaths between 70 and 79 years are missing.", [("S1", "Methods, section Data, and Discussion, limitations")])
p.claim("C29", "fact", "The National Health Survey 2011/12 and the Health Survey of Spain 2023 are run by the National Statistics Institute and the Ministry of Health. Interviews took place from July 2011 to June 2012, and from September 2023 to August 2024.", [("S11", "p. 3"), ("S12", "pp. 4-8")])
p.claim("C30", "definition", "The data file groups the levels of the Spanish classification of education. Low is lower secondary school or less, medium is upper secondary school or intermediate vocational training, high is higher vocational training or university.", [("S12", "pp. 28-29"), ("S13", "code lists of the adult files, 2012 and 2023")], "computed", "Grouping by the author of the data file. The levels stand in the documentation and the code lists.")
p.claim("C31", "fact", "Each person has a weight. It starts from the inverse of the probability to be drawn, corrects for households that did not answer, and is adjusted to the known population by age, sex and region.", [("S11", "pp. 8-10"), ("S12", "pp. 11-14")])
p.claim("C32", "fact", "The content of the site of the Ministry of Health may be reused, copied, changed and passed on, also for commercial purposes. The source and the date of the last update have to be named, and the content must not be distorted.", [("S15", "legal notice, section on reuse")])
p.claim("C33", "fact", "Both surveys draw their sample in three stages: small census areas, then dwellings in these areas, then one adult per household.", [("S11", "pp. 5-7"), ("S12", "pp. 9-11")])
p.claim("C34", "interpretation", "In the view of Houweling and colleagues, difference and ratio only help to monitor inequality together with the overall level of the outcome.", [("S4", "section Implications for monitoring health inequalities")])
p.claim("C35", "fact", "Across 43 low and middle income countries, the ratio tended to be larger where child mortality was lower, and the difference tended to be small where an outcome was very rare or very frequent. This is no law: Kazakhstan and Uzbekistan had low mortality and small ratios.", [("S4", "Results, General tendencies, and Summary")])
p.claim("C36", "number", "Changes among men, p values. Difference: Finland 0.562, Switzerland below 0.001, Scotland 0.030, Lithuania below 0.001. Ratio: below 0.001 in Finland, Switzerland and Lithuania, 0.902 in Scotland. Intervals of the ratio in Scotland: 1.56 to 2.15 and 1.64 to 2.04.", [("S1", "Table 1")])
p.claim("C37", "number", "Women in Norway, low against high education: the difference rose from 328 to 392 deaths per 100,000 person-years, and the ratio from 1.65 to 2.05.", [("S1", "Table 2")])
p.claim("C38", "fact", "In 2011/12, interviewers visited the households with a portable device. In 2023, households were first invited to answer on the internet, and interviewers visited those that had not answered.", [("S11", "p. 13"), ("S12", "pp. 19-20")])

# ---- quiz ----------------------------------------------------------------------------------------
p.choice("Q1", "core", "G1", "In a survey, 30 per cent of the tenants and 12 per cent of the owners live in a damp home. Which sentence is right?",
  [("The share is 18 per cent higher among tenants than among owners.", False, "18 is the difference in percentage points. In per cent of the owners' share, it is 150 per cent more."),
   ("The share is 18 percentage points higher among tenants.", True, "Yes. 30 − 12 = 18 points, and 30 ÷ 12 = 2.5."),
   ("The share is 250 per cent higher among tenants than among owners.", False, "2.5 times as frequent means 150 per cent more. The first 100 per cent are the share of the owners."),
   ("The share is 2.5 percentage points higher among tenants.", False, "2.5 is the ratio. It has no unit.")],
  ["Which of the two measures keeps the unit of the outcome?", "\"Twice as frequent\" means 100 per cent more. What does 2.5 times mean?"],
  "The difference is 18 percentage points: of 100 tenants, 18 more live in a damp home than of 100 owners. The ratio is 2.5, which is 150 per cent more. A sentence with \"per cent\" alone leaves open which of the two is meant, so name points or times.",
  "explainer#measures", ["C5", "C6"])
p.number("Q2", "core", "G1", "A report on men aged 40 to 64 gives two numbers for deaths from heart disease, both from the same rates: 240 more deaths per 100,000 and year among manual workers than among other employees, and 1.6 times as many. How many deaths per 100,000 are there among the other employees?", 400, 2, 0,
  [(150, "You divided the difference by the ratio. The difference is only the part above the lower rate, so it belongs to the ratio minus 1."),
   (640, "This is the rate of the manual workers. The other employees have 240 deaths fewer."),
   (384, "You multiplied the difference by the ratio. The question is which rate, multiplied by 0.6, gives 240.")],
  ["If the lower rate is h, how do you write the higher one with the ratio?", "The difference is h × 1.6 − h."],
  "If the lower rate is h, the higher one is 1.6 × h, and the difference is 0.6 × h = 240. So h is 240 ÷ 0.6 = 400, and the manual workers have 640. Difference and ratio of the same two rates always contain both of them. You can use this if a report leaves out the level.",
  "case#reading", ["C25"], unit="deaths")
p.choice("Q3", "core", "G2", "Deaths of babies fall by a third in both groups of a country: from 9 to 6 per 1,000 births among mothers with low education, and from 6 to 4 among mothers with high education. What happens to the two measures?",
  [("Both stay, because both groups have made the same progress.", False, "The progress is equal in per cent. In points, the first group gained 3 and the second 2, so the difference has changed."),
   ("The difference falls, and the ratio stays.", True, "Yes. The difference falls from 3 to 2 deaths per 1,000 births, and the ratio is 1.5 both times."),
   ("The difference stays, and the ratio rises.", False, "This happens if both groups fall by the same number of points. Here, they fall by 3 and by 2."),
   ("Both fall, because fewer babies die.", False, "The ratio compares both groups with each other. If both fall by the same percentage, it does not notice.")],
  ["Calculate both measures for the beginning and for the end.", "What does a ratio do if numerator and denominator are multiplied by the same number?"],
  "If both groups fall by the same percentage, numerator and denominator shrink by the same factor, and the ratio stays at 1.5. The difference shrinks by a third like everything else, from 3 to 2. Both numbers are right: the chances have remained as unequal as before, and fewer additional babies die.",
  "explainer#level", ["C8"])
p.number("Q4", "core", "G2", "In a screening programme, 92 per cent of the women from rich areas and 84 per cent of the women from poor areas take part. How many times as frequent is it among women from poor areas not to take part? Give one decimal.", 2.0, 0.04, 1,
  [(0.9, "This is the ratio of the shares that take part, 84 ÷ 92. The question counts those who do not."),
   (1.1, "This is 92 ÷ 84, the ratio of the shares that take part. The question counts those who do not."),
   (0.5, "You divided the rich by the poor areas. The question asks for the poor compared with the rich areas."),
   (8, "This is the difference in percentage points. The question asks how many times as frequent it is.")],
  ["Which share of the women does not take part, in each group?", "Which group stands in the numerator?"],
  "Not taking part: 100 − 84 = 16 per cent in poor and 100 − 92 = 8 per cent in rich areas, and 16 ÷ 8 = 2. For the women who take part, the ratio is 84 ÷ 92 = 0.91, which looks almost equal. The same 8 points are small compared with 92 and large compared with 8. A report should say which side it counts, and why.",
  "explainer#side", ["C11", "C12"])
p.choice("Q5", "core", "G3", "In a city, many people wait more than half a year for a flat. In 2015, it was 30 per cent of those with low and 12 per cent of those with high income. In 2025, it is 18 and 6 per cent. Which sentence belongs in the report?",
  [("The gap has grown: the ratio rose from 2.5 to 3.0, so people with low income fell further behind.", False, "The ratio is right, and this is half of the picture. The difference fell from 18 to 12 points, and long waiting became rarer in both groups."),
   ("The gap has shrunk: the difference fell from 18 to 12 points, so the city has become more equal.", False, "The difference is right, and this is half of the picture. Relative to the level, people with low income fell back."),
   ("Waiting fell to 18 and 6 per cent. The difference fell to 12 points, and the ratio rose to 3.0.", True, "Yes. The sentence gives the level and both measures, and leaves the judgement to the readers."),
   ("The gap is unchanged: one measure rose and the other one fell, so that they cancel each other out.", False, "The two measures do not cancel each other out. They answer different questions.")],
  ["Calculate both measures for both years.", "What would a reader of each sentence believe about the measure that is missing?"],
  "The group with low income fell by 12 points or 40 per cent, the group with high income by 6 points or 50 per cent. So the difference shrank and the ratio grew. A sentence with only one of them is true and misleading at the same time. With the shares, readers can check both.",
  "explainer#summary", ["C8", "C19"])
p.number("Q6", "core", "G1", "In a sample, 36 per cent of 400 boys and 20 per cent of 400 girls play video games every day. Calculate the 95 per cent interval of the difference. What is its lower limit, in percentage points? Give one decimal.", 9.9, 0.15, 1,
  [(12.9, "You went down by one standard error. A 95 per cent interval needs 1.96 of them."),
   (7.4, "You added the two standard errors. The squared ones add up: the root of 2.40² + 2.00² is 3.12."),
   (22.1, "This is the upper limit."),
   (15.8, "You used the variances in place of the standard errors. Take the root of their sum: it is 0.0312, or 3.12 points.")],
  ["What is the standard error of each share?", "The squared standard errors add up. Then go down from the difference by 1.96 standard errors."],
  "The standard errors are √(0.36 × 0.64 ÷ 400) = 0.024 and √(0.20 × 0.80 ÷ 400) = 0.020. Together: √(0.024² + 0.020²) = 0.0312, or 3.12 points. The interval is 16 ± 1.96 × 3.12, from 9.9 to 22.1 points.",
  "explainer#intervals", ["C20"], unit="points")
p.text("Q7", "core", "G2", "The share of young people who finish school rose from 64 to 92 per cent in poor districts and from 80 to 96 per cent in rich ones. A minister says: \"Relative inequality has almost disappeared, the ratio went from 0.80 to 0.96.\" Count the young people who do not finish school. What happens to their ratio, and why do both ratios tell another story?",
  [(2, "Calculates the ratio of those who do not finish, poor divided by rich: 36 ÷ 20 = 1.8 and 8 ÷ 4 = 2.0 (or the reverse, 0.56 and 0.50), and says that this inequality grew."),
   (2, "Explains that the same difference is compared with another level: small next to a share near 100 per cent, large next to a share near 0."),
   (1, "Says that both ratios are correct and that a report should name the side it counts, or show both sides or the difference (16 and 4 points).")],
  "Not finishing: 36 against 20 per cent before and 8 against 4 per cent now, so the ratio rose from 1.8 to 2.0. Among those who finish, both shares are close to 100 per cent, and 4 points are little beside 96. Among the others, the same 4 points stand beside 4. Both ratios are right. The minister should say which side is counted, and add that the difference fell from 16 to 4 points.",
  ["Subtract each share from 100 and divide again.", "Compare the 4 points of today with 96 and with 4."],
  "The difference is the same on both sides, 16 points before and 4 points now. A ratio sets it in relation to a level, and the level differs: 96 per cent finish, 4 per cent do not. At a very high level, a ratio near 1 is unavoidable. It is therefore no proof of equal chances.",
  "explainer#side", ["C11", "C12", "C13"])
p.choice("Q8", "core", "G3", "A study reports a ratio of 1.5 (95 per cent interval 1.2 to 1.9) for 2005 and of 2.1 (1.7 to 2.6) for 2020. The authors want to know whether relative inequality has grown. What do they need?",
  [("Nothing more. The intervals overlap, so there is no change.", False, "Two intervals can overlap although the change is larger than chance. The change needs an interval of its own."),
   ("Nothing more. 2.1 lies outside the interval of 2005, so the gap has grown.", False, "This ignores the uncertainty of 2020. The change needs an interval that contains both."),
   ("The ratio of the two ratios, with its own interval.", True, "Yes. 2.1 ÷ 1.5 = 1.4, and its interval says whether 1, no change, is possible."),
   ("The difference of the two differences, because a ratio cannot be tested.", False, "Ratios can be tested on the logarithmic scale. The difference of the differences answers another question, the one on the absolute gap.")],
  ["Which number describes the change of a ratio?", "Which value of this number means \"no change\"?"],
  "The question is about the change, so the change needs an estimate and an interval. For ratios, it is the ratio of both ratios, 2.1 ÷ 1.5 = 1.4, calculated on the logarithmic scale. A published interval gives the standard error: (ln 1.9 − ln 1.2) ÷ 3.92 = 0.117 for 2005 and (ln 2.6 − ln 1.7) ÷ 3.92 = 0.108 for 2020. The interval of 1.4 then runs from about 1.02 to 1.91. It does not contain 1, so the data fit badly with an unchanged ratio, although the two intervals overlap.",
  "explainer#intervals", ["C15", "C14", "C20"])
p.choice("Q9", "core", "G4", "In region A and in region B, the share of people without a bank account is 10 points higher in the lowest than in the highest group of education. Both regions have the same number of adults. The lowest group holds 40 per cent of them in A and 4 per cent in B. What follows?",
  [("Inequality is the same in both regions, and so is the number of people behind it.", False, "The gap between the two groups is the same. The group behind the 10 points is ten times as large in A."),
   ("The gap is the same, but it concerns ten times as many people in A.", True, "Yes. Difference and ratio do not contain the sizes of the groups, so a report has to add them."),
   ("The two regions cannot be compared, because their groups differ in size.", False, "The 10 points can be compared. What is missing is the information on the sizes, and on the groups in between."),
   ("Inequality is larger in B, because small groups are always further behind.", False, "The 10 points are the same. A small group can be an extreme one, but this does not make the gap larger.")],
  ["Which information does the difference use, and which one does it leave out?", "What does it mean for a group if only 4 of 100 adults belong to it?"],
  "Difference and ratio treat every group alike, whatever its size. In A, the higher share concerns 40 per cent of the adults, in B only 4 per cent. The lowest group in B may also stand for a more extreme position, because almost everybody has reached a higher level. Therefore, show sizes and values of all groups, or use an index that includes the sizes.",
  "explainer#groups", ["C16", "C7"])
p.text("Q10", "core", "G3", "A public health office asks who has not seen a dentist for three years. In 2008, it was 50 per cent of the adults with low and 20 per cent of those with high income. In 2020, it was 35 and 10 per cent. Write three to four sentences for its report. Take care that nobody can draw a one-sided headline from them.",
  [(1, "Gives the level: the shares of both groups in both years, or says that they fell in both groups with numbers."),
   (2, "Gives both measures with the right values and units: the difference fell from 30 to 25 percentage points, and the ratio rose from 2.5 to 3.5."),
   (1, "Says which side is counted (not having seen a dentist) and who is compared with whom."),
   (1, "Claims no cause and makes no one-sided judgement such as \"inequality has fallen\" without naming the measure.")],
  "In 2008, 50 per cent of the adults with low and 20 per cent of those with high income had not seen a dentist for three years. By 2020, the shares fell to 35 and 10 per cent. The difference between both groups became smaller, from 30 to 25 percentage points. Relative to the level, the gap grew: missing visits were 2.5 times as frequent with low as with high income in 2008, and 3.5 times in 2020.",
  ["Start with what happened in each group.", "Name both measures with their units, and say in which direction each has moved."],
  "The group with low income fell by more points, 15 against 10, but by a smaller percentage, 30 against 50. So the difference shrank and the ratio grew. The order level, difference, ratio lets readers understand why both statements hold.",
  "explainer#summary", ["C8", "C19", "C34"])
p.text("Q11", "core", "G4", "A student looks at all pairs of eight levels of education and finds the largest gap in back pain between \"no certificate\" (3 per cent of the adults) and \"doctorate\" (1 per cent). He wants to report this ratio alone, as \"the social gap in back pain\". Name two problems and suggest a better plan.",
  [(2, "Names two problems, for example: the pair was chosen because of the result, so the gap is exaggerated by chance; both groups are tiny, so the interval is wide and the groups are extreme; 96 per cent of the adults are left out; a ratio alone hides the level."),
   (2, "Suggests a plan that fixes the groups before looking at the result (for example broad low against high education), with difference and ratio and their intervals."),
   (1, "Suggests to show values and sizes of all groups, or to use an index for all groups such as the slope or the relative index of inequality.")],
  "First, he chose the pair after seeing the result, so chance makes the gap larger than it is. Second, both groups are tiny: the interval will be wide, and 96 per cent of the adults do not appear. Better: decide before the analysis to compare broad groups, such as low with high education, give the difference and the ratio with intervals, and show the values and sizes of all groups in a table. With eight ordered levels, an index for all groups suits as well.",
  ["What would he have reported if another pair had shown the largest gap?", "How many adults does his comparison leave out?"],
  "With eight levels, there are 28 pairs, and the largest of 28 gaps is large partly by chance. Small outer groups make it worse, because their shares vary more. Groups and measures belong in the protocol. The comparison of two broad groups is easy to understand, and a table of all groups shows what it leaves out.",
  "explainer#groups", ["C7", "C16"])
p.choice("Q12", "refresh", "G2", "Two groups have different shares of an outcome, and both fall by the same number of percentage points. What is always true?",
  [("The difference stays, and the ratio moves away from 1.", True, "Yes. The same distance now stands beside smaller values."),
   ("The difference falls, and the ratio stays.", False, "This is the rule for the same decline in per cent."),
   ("Both stay, because both groups have changed alike.", False, "They have changed alike in points. For the lower value, the same points are a larger percentage."),
   ("It depends on the sizes of the groups.", False, "Difference and ratio do not contain the sizes.")],
  ["Try 30 and 20 per cent, and take 10 points from each.", "What is 30 ÷ 20, and what is 20 ÷ 10?"],
  "From 30 and 20 to 20 and 10 per cent, the difference stays at 10 points. The ratio rises from 1.5 to 2.0. The group with the lower value loses the larger percentage.",
  "explainer#level", ["C8"])
p.number("Q13", "refresh", "G1", "A study finds a ratio of 2.0. The standard error of its logarithm is 0.15. What is the upper limit of the 95 per cent interval of the ratio? Give two decimals.", 2.68, 0.012, 2,
  [(2.29, "You added 1.96 standard errors to the ratio itself. Add them to its logarithm, and return with the exponential function at the end."),
   (2.32, "You used one standard error. A 95 per cent interval needs 1.96 of them."),
   (1.49, "This is the lower limit."),
   (1.34, "This is the factor exp(0.294). Multiply the ratio by it.")],
  ["On which scale is the standard error given?", "The logarithm of 2 is 0.693."],
  "On the logarithmic scale, the upper limit is 0.693 + 1.96 × 0.15 = 0.987, and exp(0.987) = 2.68. The lower limit is exp(0.399) = 1.49. The interval reaches further upwards than downwards, because a ratio multiplies.",
  "explainer#intervals", ["C14", "C20"])
p.choice("Q14", "refresh", "G3", "A headline says: \"People in poor areas have twice the risk of a rare disease.\" Which information do you need first to judge how much this matters?",
  [("The size of the risk in one of the two groups", True, "Yes. Twice as many can mean 2 and 1 in a million, or 20 and 10 per cent."),
   ("The p value of the comparison of both groups", False, "It says whether chance could explain the ratio, and nothing about the number of people who are ill."),
   ("The odds ratio in place of the ratio of the risks", False, "This is one more relative measure. It leaves out the level as well."),
   ("The number of areas and of people in the study", False, "This helps to judge how certain the result is. How much it matters depends on the level.")],
  ["What does \"twice\" mean for 1 in a million, and what for 1 in 10?"],
  "A ratio does not show the level. With the risk of one group, you get the other risk and the difference, and so the number of additional people who are ill.",
  "explainer#level", ["C34", "C4"])
p.number("Q15", "refresh", "G2", "In the better-off group, 80 per cent have an outcome. What is the largest ratio that the other group can reach, compared with the better-off one? Give two decimals.", 1.25, 0.004, 2,
  [(20, "This is the largest possible difference in points."),
   (0.8, "Turn it round: the other group stands in the numerator."),
   (5, "This is the ratio for a better-off group with 20 per cent. Use 80 per cent here.")],
  ["Which value can the other group reach at most?"],
  "No group can have more than 100 per cent, so the ratio ends at 100 ÷ 80 = 1.25. A ratio of 1.2 is therefore small as a number and close to the largest possible one. For a frequent outcome, count the other side as well.",
  "explainer#side", ["C13"])
p.choice("Q16", "refresh", "G4", "A report compares only the lowest and the highest fifth of income. Which question can it not answer?",
  [("How many times as frequent is the outcome in the lowest fifth?", False, "This is the ratio of the two groups. The report can answer it."),
   ("Does the outcome change evenly from fifth to fifth, or only at one end?", True, "Yes. The three fifths in the middle do not appear, so the shape of the gradient stays open."),
   ("How many more of 100 people have the outcome in the lowest fifth?", False, "This is the difference of the two groups. The report can answer it."),
   ("In which of the two fifths is the outcome more frequent?", False, "The two shares show it. The report can answer it.")],
  ["Which groups are missing?"],
  "The comparison of the outer groups leaves out 60 per cent of the people. Whether the middle lies near the top or near the bottom matters for policy. A table with all groups shows it, and indices such as the slope index use all groups.",
  "explainer#groups", ["C7"])

# ---- tasks ---------------------------------------------------------------------------------------
c = p.check
p.task("women", "The gap among women", "G1",
  ["Which of the two groups stands first in both measures, and what does a value above 1 mean?",
   "In a table with the columns low and high, the difference is low - high, and the ratio is low / high. The model needs both variables and their product.",
   "The first model has the formula of the step \"Has the gap changed?\", the second one the same. For equal ages, the new weights are made separately for each group in each year, as in the step \"The same age\"."],
  [c("Difference among women in 2023", "gap_women[year == 2023, difference]", "a table `gap_women` with the columns `year` and `difference`", 0.0802725, 0.0005,
     [(-0.0802725, "The sign is turned round. Subtract the share with high from the share with low education."), (0.0707836, "This is the difference of 2012."), (0.1756206, "This is the difference for men. Use the table women.")]),
   c("Ratio among women in 2023", "gap_women[year == 2023, ratio]", "a table `gap_women` with the columns `year` and `ratio`", 1.6081708, 0.005,
     [(0.6218245, "This is high divided by low education. The group with low education belongs in the numerator."), (1.3336371, "This is the ratio of 2012."), (2.1084795, "This is the ratio for men. Use the table women.")]),
   c("Change of the ratio", "change_women[[1]]", "three numbers in `change_women`", 1.2058534, 0.005,
     [(1.1865215, "This is the change for men. Use the design of the women."), (0.187188, "This is still on the logarithmic scale. Apply exp().")]),
   c("Change of the difference with the same ages", "same_age_women[[1]]", "three numbers in `same_age_women`, in percentage points", -0.059659, 0.01, [(0.9494889, "This is the change without equal ages. Use the standardised design in the model."), (0.452, "This comes from a model with age groups as further variables. It assumes the same gap at every age. Use svystandardize()."), (-2.708873, "This comes from a model with age groups as further variables. It assumes the same gap at every age. Use svystandardize().")])],
  "Among women, daily smoking is rarer and the gap is smaller: 13.2 per cent with high and 21.2 per cent with low education in 2023, a difference of 8.0 points and a ratio of 1.61. In 2012, it was 7.1 points and 1.33, so both measures seem to point upwards. With the same ages, the small rise of the difference disappears: it is 8.6 points in both years, a change of −0.1 points (−4.2 to 4.1). In 2012, women with low education were 7 years older than those with high education. Among women from 55 to 64, 13 per cent smoked daily with low and 19 with high education, among those from 25 to 34 it was 41 and 20 per cent. So the many older women hid a part of the gap of 2012. A report should give the numbers with the same ages, and say that the data show no clear change of the difference.",
  ["C5", "C6", "C14"])
p.task("other-side", "The men who do not smoke daily", "G2",
  ["If 39 per cent smoke daily, how many do not?",
   "Take each share away from 1. The columns of the table gap are called low and high.",
   "All men together are 1. Subtract the share of the smokers from it, in both columns."],
  [c("Difference in 2023", "other_side[year == 2023, difference]", "a table `other_side` with the columns `year` and `difference`", -0.1756206, 0.0005,
     [(0.1756206, "The size is right. For the men who do not smoke daily, the share is smaller with low education, so the sign turns round.")]),
   c("Ratio in 2023", "other_side[year == 2023, ratio]", "a table `other_side` with the columns `year` and `ratio`", 0.7913169, 0.002,
     [(2.1084795, "This is the ratio of the daily smokers. Take each share away from 1 first."), (1.2637162, "This is high divided by low education. The group with low education belongs in the numerator."), (0.7840108, "This is the ratio of 2012.")])],
  "The difference has only changed its sign, −17.6 points in 2023. The ratio tells another story: from 0.78 in 2012 to 0.79 in 2023, it came a little closer to 1, while the ratio of the smokers moved away from 1. A report on \"men who do not smoke\" would find that relative inequality has hardly changed, and a report on smokers that it has grown.",
  ["C11", "C12"])
p.task("exercise-gap", "Leisure time without exercise", "G3",
  ["Which steps did you use for smoking, and what changes if men and women stand in one table?",
   "For the table: keep low and high education, drop missing answers, and group with keyby = .(sex, year). For the change: svydesign(), subset() for women, and svyglm() with low * factor(year).",
   "The first task shows how to put the shares of both groups side by side. The change of a difference comes from the linear model, without exp()."],
  [c("Ratio among men in 2023", "exercise[sex == \"male\" & year == 2023, ratio]", "a table `exercise` with the columns `sex`, `year` and `ratio`", 2.680218, 0.01,
     [(0.3731040, "This is high divided by low education."), (1.6898314, "This is the ratio of 2012."), (2.7113, "These shares do not use the weights.")]),
   c("Difference among women in 2023", "exercise[sex == \"female\" & year == 2023, difference]", "a table `exercise` with the columns `sex`, `year` and `difference`", 0.2580505, 0.0008,
     [(-0.2580505, "The sign is turned round. Subtract the share with high from the share with low education."), (0.1354811, "This is the difference of 2012."), (0.2527653, "These shares do not use the weights.")]),
   c("Change of the difference among women", "change_exercise[[1]]", "three numbers in `change_exercise`", 0.1225695, 0.0008,
     [(0.0517782, "This is the change for men. Use subset() with sex == \"female\"."), (0.5732325, "This is the logarithm of the ratio of both ratios. The difference needs the linear model, without a family."), (12.25695, "This is right in percentage points. The task asks for shares, so divide by 100.")]),
   c("Upper limit of its interval", "change_exercise[[3]]", "three numbers in `change_exercise`", 0.1696637, 0.0008, [(16.96637, "This is right in percentage points. The task asks for shares, so divide by 100.")])],
  "Here, both measures agree. Among women, the difference grew from 13.5 to 25.8 points, by 12.3 points (95 per cent interval 7.5 to 17.0), and the ratio from 1.34 to 2.38. Among men, it grew from 19.7 to 24.9 points and from 1.69 to 2.68. Exercise became more common in both groups, and by far more among people with high education. If you compare this with smoking, you see why both measures belong in every report: sometimes they part, and sometimes they do not.",
  ["C8", "C19"])
p.write(["data.table", "survey"])
