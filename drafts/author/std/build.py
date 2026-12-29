import sys
sys.path.insert(0, "/home/claude/work")
import pack
pack.DAY = "2026-12-29"
p = pack.Pack(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/work/v16/draft/age-standardisation")
X = "Crossref"
p.source("S1", "application", True, ["Thurber KA", "Thandrayen J", "Maddox R", "Barrett EM", "Walker J", "Priest N", "Korda RJ", "Banks E", "Williams DR", "Lovett R"], 2022, "Reflection on modern methods: statistical, policy and ethical implications of using age-standardized health indicators to quantify inequities", "International Journal of Epidemiology", 51, 1, "324-333", "10.1093/ije/dyab132", "https://doi.org/10.1093/ije/dyab132", used_for="The real-world example, and what a standardised rate hides.", registry=X)
p.source("S2", "application", True, ["GBD 2019 Dementia Forecasting Collaborators"], 2022, "Estimation of the global prevalence of dementia in 2019 and forecasted prevalence in 2050: an analysis for the Global Burden of Disease Study 2019", "The Lancet Public Health", 7, 2, "e105-e125", "10.1016/S2468-2667(21)00249-8", "https://doi.org/10.1016/S2468-2667(21)00249-8", used_for="The opening: numbers of people with dementia and the age-standardised share in Germany.", registry=X)
p.source("S3", "handbook", True, ["Eayres D"], 2008, "Technical Briefing 3: Commonly used public health statistics and their confidence intervals", "Association of Public Health Observatories", url="https://secure.haringey.gov.uk/sites/haringeygovuk/files/commonly_used_public_health_statistics_1mb.pdf", read="part", used_for="Definitions of both methods, the interval of the SMR, and the warning against comparing SMRs.", registry="Publisher page")
p.source("S4", "policy", True, ["Eurostat"], 2013, "Revision of the European Standard Population: Report of Eurostat's task force", "Publications Office of the European Union", None, None, None, "10.2785/11470", "https://ec.europa.eu/eurostat/documents/3859598/5926869/KS-RA-13-028-EN.PDF", read="part", used_for="The European standard population of 2013 and what its introduction did to the rates.", registry="Crossref")
p.source("S5", "data", True, ["World Health Organization"], 2026, "Revised WHO standard population for calculating age-standardized rates", "World Health Organization", url="https://cdn.who.int/media/docs/default-source/gho-documents/global-health-estimates/ghe2023_who_standard_population.pdf", read="part", used_for="The world standard population for 2026 to 2050 and its weights.", registry="Publisher page")
p.source("S6", "methods", True, ["Morris JK", "Tan J", "Fryers P", "Bestwick J"], 2018, "Evaluation of stability of directly standardized rates for sparse data using simulation methods", "Population Health Metrics", 16, 1, "19", "10.1186/s12963-018-0177-1", "https://doi.org/10.1186/s12963-018-0177-1", used_for="Which interval suits how many events.", registry=X)
p.source("S7", "methods", True, ["Kim I", "Lim HK", "Kang HY", "Khang YH"], 2020, "Comparison of three small-area mortality metrics according to urbanity in Korea: the standardized mortality ratio, comparative mortality figure, and life expectancy", "Population Health Metrics", 18, None, "3", "10.1186/s12963-020-00210-7", "https://doi.org/10.1186/s12963-020-00210-7", used_for="How the order of areas by SMR differs from the order by directly standardised rates.", registry=X)
p.source("S8", "teaching", False, ["von Kügelgen J", "Gresele L", "Schölkopf B"], 2021, "Simpson's Paradox in COVID-19 Case Fatality Rates: A Mediation Analysis of Age-Related Causal Effects", "IEEE Transactions on Artificial Intelligence", 2, 1, "18-27", "10.1109/TAI.2021.3073088", "https://doi.org/10.1109/TAI.2021.3073088", used_for="A further case in which the total contradicts every age group.", registry=X)
p.source("S9", "data", True, ["Statistics Sweden"], 2021, "Deaths and population by age, sex and year, 1969 to 2020", "Statistics Sweden", url="https://www.scb.se", read="part", used_for="Data of the practice, read as the tables swedeaths and swepop of the R package eha with their help pages.", registry="Publisher page")
p.source("S10", "software", False, ["Broström G"], 2003, "eha: Event History Analysis", "CRAN", None, None, None, "10.32614/CRAN.package.eha", "https://cran.r-project.org/package=eha", read="part", used_for="R package that contains the Swedish tables. The help pages of version 2.12.0 were read.", registry=X)
p.source("S11", "software", False, ["Anderson G"], 2018, "PHEindicatormethods: Common Public Health Statistics and their Confidence Intervals", "CRAN", None, None, None, "10.32614/CRAN.package.PHEindicatormethods", "https://cran.r-project.org/package=PHEindicatormethods", read="part", used_for="R package of English health authorities for standardised rates with the interval of Dobson. Its manual was read in excerpts.", registry=X)
p.source("S12", "methods", False, ["Dobson AJ", "Kuulasmaa K", "Eberle E", "Scherer J"], 1991, "Confidence intervals for weighted sums of Poisson parameters", "Statistics in Medicine", 10, 3, "457-462", "10.1002/sim.4780100317", "https://doi.org/10.1002/sim.4780100317", open=False, read="not_read", used_for="The original paper of the interval in the script for own data. Further reading, it supports no statement.", registry=X)

p.claim("C1", "number", "In Germany, the number of people with dementia is forecast to rise from 1.69 million in 2019 to 2.80 million in 2050, by 65 per cent (interval 35 to 101). The age-standardised prevalence changes by 1.8 per cent (−6.5 to 13.5).", [("S2", "Table with countries, row Germany")])
p.claim("C2", "definition", "Direct standardisation applies the rates that a population has at each age to the ages of a standard population. The result is the rate that the standard population would have with the rates of the observed one.", [("S3", "p. 9"), ("S5", "section Background")])
p.claim("C3", "interpretation", "Age-standardised rates are hypothetical values. They suit comparisons, and they do not show the rate that a population really has.", [("S1", "section on limitations of age-standardised rates")])
p.claim("C4", "number", "In 2013, Eurostat replaced the European standard population of 1976 by one with more older people. For 2000 to 2009, standardised death rates in Europe were on average about 79 per cent higher with the new standard than with the old one.", [("S4", "pp. 16-17 and Annex F, p. 121")])
p.claim("C5", "fact", "Age-standardised rates can only be compared if they were calculated with the same standard population. After a change of the standard, older rates have to be calculated again.", [("S4", "pp. 13 and 26"), ("S5", "section Proposing a new WHO Standard Population")])
p.claim("C6", "fact", "In September 2026, the World Health Organization published a standard population for 2026 to 2050, based on the population projections of the United Nations. It replaces the one for 2000 to 2025. Rates with both standards are not comparable, and the new one gives clearly higher death rates worldwide.", [("S5", "Table 1, and sections on the new standard and on comparisons")])
p.claim("C7", "fact", "In simulations, the simple interval of a directly standardised rate was not suitable below 100 events. The method of Dobson suited from 10 events on. The authors advise against standardised rates from fewer than 10 events. In their conclusion, they rule the simple interval out only below 25 events.", [("S6", "Abstract, results and conclusions")])
p.claim("C8", "definition", "Indirect standardisation divides the observed events by the expected ones. The expected number applies the standard rates at each age to the people of the population. For deaths, the result is the standardised mortality ratio, SMR, often multiplied by 100.", [("S3", "pp. 3 and 8")])
p.claim("C9", "fact", "The interval of an SMR takes the limits of the observed number of events and divides them by the expected number, which is treated as known.", [("S3", "p. 8")])
p.claim("C10", "fact", "SMRs can be compared with the standard. They should only be compared with each other if the populations have similar ages, or if the ratio to the standard rates is the same at every age. A population with twice the rates of another one at every age can have the lower SMR.", [("S3", "pp. 3-4, and Figure 1"), ("S7", "Abstract, conclusions")])
p.claim("C11", "fact", "If an age-standardised rate does not reflect the rates at each age, these rates have to be presented together with it, according to Thurber and colleagues. In their study, the ratio between both groups ran from 1.1 to almost 4.", [("S1", "Results, last paragraph, and Discussion")])
p.claim("C12", "fact", "The study used deaths and population estimates for 2001, 2006, 2011 and 2016 from five of the eight Australian states and territories, in which the origin of the dead is recorded well enough.", [("S1", "Methods, data")])
p.claim("C13", "fact", "The Aboriginal and Torres Strait Islander population is markedly younger than the Australian standard population.", [("S1", "Methods, and Figure 1")])
p.claim("C14", "number", "2016, deaths per 100,000, Aboriginal and Torres Strait Islander people and other Australians, with the ratio: crude 414 and 665 (0.62), Australian standard 908 and 565 (1.61), Indigenous standard 418 and 204 (2.05). Intervals of the ratios: 0.60 to 0.65, 1.56 to 1.65, 2.01 to 2.09.", [("S1", "Table 1")])
p.claim("C15", "number", "2016, deaths per 100,000 at some ages, Aboriginal and Torres Strait Islander people and other Australians, with the ratio: 25-34 years 197 and 52 (3.77), 45-54 years 644 and 210 (3.07), 65-74 years 2,536 and 1,178 (2.15), 75 and over 7,356 and 6,576 (1.12).", [("S1", "Table 1")])
p.claim("C16", "position", "If standardisation is required, Thurber and colleagues recommend the ages of the population that a report is about, here the Indigenous one, because the results then lie close to the real rates of this population.", [("S1", "Discussion")])
p.claim("C17", "number", "From 2001 to 2016, the difference between both groups fell from 436 to 343 deaths per 100,000 with the Australian standard, and from 280 to 214 with the Indigenous one. The ratio went from 1.68 to 1.61 and from 2.12 to 2.05. Intervals of the first difference: 374 to 497 and 303 to 382.", [("S1", "Table 1")])
p.claim("C18", "position", "Eurostat and the World Health Organization keep one standard for all their member states, so that results of different countries and years can be compared.", [("S4", "Introduction, and p. 26"), ("S5", "section Proposing a new WHO Standard Population")])
p.claim("C19", "fact", "The tables swedeaths and swepop of the R package eha hold the deaths and the average population of Sweden by single year of age, sex and calendar year, 1969 to 2020. Their source is Statistics Sweden.", [("S10", "help pages of swedeaths and swepop"), ("S9", "tables of deaths and population")])
p.claim("C20", "fact", "In the reports up to 9 March 2020, the share of deaths among confirmed cases of COVID-19 was lower in Italy than in China in every age group, and higher in total. The cases in Italy were much older.", [("S8", "section II, and Figure 1")])
p.claim("C22", "position", "It is disputed how much the different ages disturb a comparison of SMRs. As Kim and colleagues report, Gustafson saw no serious problem in practice, on the presumption that the ages of the populations are not very different. Court and Cheng call the results robust. Others ask for directly standardised figures.", [("S7", "Discussion, first paragraphs, and Introduction")])
p.claim("C21", "fact", "Most government reports on the gap between Aboriginal and Torres Strait Islander people and other Australians use the ratio of rates with the Australian standard. In the study, it was between 1.61 and 1.68.", [("S1", "Results, Age-standardized rates")])

p.choice("Q1", "core", "G1", "Country X has a higher crude death rate from cancer than country Y. At every age, however, its cancer death rate is lower. Which explanation fits?",
  [("Country X has a larger share of older people.", True, "Yes. Cancer deaths are more frequent at higher ages, so a country in which more of 100 people are older has a higher average."),
   ("Country X has a larger number of residents, so more of them die.", False, "The number of residents does not matter, because both rates are per person."),
   ("Country X treats cancer worse.", False, "Then its rate would be higher at some ages at least. It is lower at every age."),
   ("One of the rates must be wrong.", False, "Both can be right. A crude rate is an average, and the weights differ.")],
  ["How does a crude rate come about from the rates at each age?", "What differs between the countries if it is not the rates at each age?"],
  "A crude rate is the average of the rates at each age, weighted with the shares of the ages. If all rates are lower and the average is higher, the weights must differ: a larger share of the people of country X is at the ages with high rates.",
  "explainer#crude", ["C2"])
p.number("Q2", "core", "G2", "The death rates of a region are 1 per 1,000 among people under 40, 6 per 1,000 from 40 to 69, and 40 per 1,000 from 70 on. In the region, the shares of these age groups are 70, 20 and 10 per cent. In the standard population, they are 50, 30 and 20 per cent. What is the directly standardised rate per 1,000? Give one decimal.", 10.3, 0.05, 1,
  [(5.9, "This is the crude rate. You used the shares of the region in place of the standard."),
   (15.7, "This is the simple mean of the three rates. Each rate counts with the share of its age in the standard."),
   (47, "You added the rates. Each one has to be multiplied by its share first.")],
  ["Whose rates and whose ages does the direct method take?", "Multiply each rate by the share of its age group in the standard, and add up."],
  "0.5 × 1 + 0.3 × 6 + 0.2 × 40 = 0.5 + 1.8 + 8.0 = 10.3 deaths per 1,000. The crude rate is 0.7 + 1.2 + 4.0 = 5.9. The standard has twice as many older people as the region, so the standardised rate is higher. No region has this rate. It is a number for comparisons.",
  "explainer#direct", ["C2", "C3"])
p.choice("Q3", "core", "G4", "An old report gives a standardised death rate of 620 per 100,000 for the year 2008, with the European standard of 1976. A new one gives 1,010 for 2020, with the standard of 2013. What can you say about the change of mortality?",
  [("Mortality has risen by about 60 per cent.", False, "The standard of 2013 is older and gives higher rates, even if nothing else changes."),
   ("Mortality has risen, but the size of the change is unknown.", False, "Even the direction is open. The change of the standard alone can explain such a difference."),
   ("Nothing, until both rates are calculated with the same standard.", True, "Yes. Only rates with the same standard can be compared."),
   ("Mortality has not changed, because both rates are standardised.", False, "Being standardised is not enough. The standards differ.")],
  ["What does an older standard do to the level of a rate?", "What do two standardised rates need in common?"],
  "The two standards differ in their ages. The newer one has more older people, which raised the rates of earlier years by about 79 per cent on average. A comparison needs the rates at each age for one of the two years, so that it can be calculated again with the other standard.",
  "explainer#standard", ["C4", "C5"])
p.number("Q4", "core", "G3", "A small town has 800 residents under 65 and 200 aged 65 or older. In one year, 9 of them die. The national death rates are 1.5 per 1,000 under 65 and 55 per 1,000 from 65 on. What is the standardised mortality ratio? Give two decimals.", 0.74, 0.006, 2,
  [(1.36, "You divided the expected by the observed deaths. The observed ones stand on top."),
   (12.2, "This is the expected number of deaths. Divide the observed number by it."),
   (0.16, "You added the two rates and took 56.5 as the expected number. Multiply each rate by the residents of its age group first.")],
  ["How many deaths would you expect with the national rates?", "800 people with 1.5 per 1,000 give 1.2 deaths. How many do the older residents add?"],
  "Expected: 0.8 × 1.5 + 0.2 × 55 = 1.2 + 11.0 = 12.2 deaths. Observed: 9. The SMR is 9 ÷ 12.2 = 0.74, so 26 per cent fewer deaths than expected. With 9 deaths, the interval is wide, from about 0.34 to 1.40, and chance can explain the difference.",
  "explainer#indirect", ["C8", "C9"])
p.choice("Q5", "core", "G4", "A state wants to know how many places in nursing homes it will need in 2040. Which number helps most?",
  [("The age-standardised prevalence of need for care", False, "It shows whether the risk changes at the same ages. The state needs places for the people it will have."),
   ("The expected number of people in need of care", True, "Yes. It contains the risk at each age and the ages of the future population."),
   ("The ratio of the standardised prevalence in 2040 to that of today", False, "This describes the change of the risk. It leaves out that there will be more older people."),
   ("The standardised ratio of observed to expected cases", False, "This compares a population with a standard. It does not count people.")],
  ["Who needs a place: a person of the standard population or a real one?"],
  "Planning needs real people. If the population ages, the number in need of care can rise strongly while the standardised prevalence stays the same, as in the forecast for dementia in Germany. The standardised number answers another question: does a person of a given age have a higher risk than today?",
  "explainer#hides", ["C1", "C3"])
p.text("Q6", "core", "G1", "In a company, 40 per cent of the employees with low and 28 per cent of those with high education have high blood pressure. The first group is 52 years old on average, the second 41. A newspaper writes: \"Low education raises blood pressure.\" Explain why the 12 points do not show this, and say what you would calculate and compare.",
  [(2, "Explains that high blood pressure becomes more frequent with age and that the groups differ in age, so a part of the gap or all of it can come from age."),
   (2, "Suggests to compare the shares at each age, or to standardise both groups to the same ages, and to compare the new difference with the 12 points (or with 0)."),
   (1, "Adds that even a gap at the same ages does not show a cause, because the groups can differ in other ways.")],
  "High blood pressure becomes more frequent with age, and the group with low education is eleven years older. A gap would appear even if education played no role. I would calculate the shares by education within age groups and standardise both to the same ages, for example those of all employees. If the gap then shrinks from 12 to 4 points, two thirds of it went along with age. What remains is a difference between the groups at the same age, and still no proof of a cause.",
  ["What else differs between the two groups?", "Which comparison would be free of this difference?"],
  "The crude shares mix age and education. Rates by age are the first step, and standardised shares sum them up. The remaining gap describes a difference at the same ages. Whether education causes it is another question, because income, work or origin can stand behind both.",
  "explainer#crude", ["C2", "C11"])
p.choice("Q7", "core", "G2", "After standardisation to the ages of the world, a region has a death rate of 720 per 100,000. Its crude rate is 1,150. Which sentence is right?",
  [("In the region, 720 of 100,000 people die each year.", False, "This is what the crude rate says, with 1,150."),
   ("The region has an older population than the world standard.", True, "Yes. Its own ages give the high rates at old ages more weight than the standard does."),
   ("Without age, 720 of 100,000 people would die.", False, "Nobody is without age. The rate belongs to the ages of the standard."),
   ("The death rate of the region is lower than that of the world.", False, "You need the standardised rate of the world for this comparison. The crude rate of the region is no substitute.")],
  ["Both numbers are averages of the same rates. What differs?", "Which ages have the high death rates?"],
  "Both rates average the same rates at each age. The crude one gives more weight to the ages with high death rates, so the region has more older people than the standard. The number 720 only becomes useful beside another rate with the same standard.",
  "explainer#direct", ["C3", "C5"])
p.choice("Q8", "core", "G3", "An atlas shows SMRs for districts, with the whole country as the standard. District A has 1.2 and district B has 1.4. What follows?",
  [("Mortality is higher in B than in A, at every age and in total.", False, "The SMR is one number per district. It does not show the ages, and it can even turn the order round."),
   ("B has 0.2 more deaths per person than A.", False, "An SMR is a ratio of observed to expected deaths and has no such unit."),
   ("Each has more deaths than expected, but the two cannot be ranked.", True, "Yes. Each SMR uses the ages of its own district as weights."),
   ("The SMRs are useless, because the districts have different ages.", False, "The comparison of each district with the country is meaningful. Only the comparison with each other is not.")],
  ["Whose ages stand behind the expected deaths of each district?"],
  "Each SMR compares a district with the country, with the ages of this district. If the districts have different ages, and the ratio to the country differs by age, the order of two SMRs can be the opposite of the order at every age. For a ranking, take directly standardised rates.",
  "explainer#indirect", ["C10"])
p.text("Q9", "core", "G3", "A health office wants to describe the deaths of 60 villages with about 500 residents each. A student suggests directly standardised rates. Which difficulty does this bring, what does the indirect method need instead, and which price does it have?",
  [(2, "Names the difficulty: with a few deaths per village, the rates at each age rest on none or one death and vary by chance (or the method should not be used below 10 events)."),
   (2, "Says what the indirect method needs: the residents of each village by age, the total number of deaths, and standard rates such as those of the state."),
   (1, "Names the price: SMRs cannot simply be compared or ranked with each other, or they hide the pattern by age.")],
  "With 500 residents, a village has about five deaths a year. Rates by age would rest on none or one death and jump by chance, so directly standardised rates are not reasonable. The indirect method needs only the residents of each village by age, the total number of deaths, and rates by age from the whole state. The price: each SMR compares its village with the state. A ranking of the 60 villages would mix mortality and ages, and with so few deaths the intervals are wide as well.",
  ["How many deaths does a village have in each age group?", "Which method gets along without rates at each age for the village?"],
  "Direct standardisation needs a rate at each age in every population. The indirect method borrows the rates from a large standard and needs only the total number of events. It answers whether a village has more deaths than expected. Joining several years helps against chance, and methods for small areas go further.",
  "explainer#indirect", ["C7", "C8", "C10"])
p.number("Q10", "core", "G2", "Two regions have directly standardised death rates of 620 and 500 per 100,000, with standard errors of 12 and 10. What is the lower limit of the 95 per cent interval of their ratio (620 ÷ 500)? Give two decimals.", 1.17, 0.006, 2,
  [(1.24, "This is the ratio itself. Go down by 1.96 standard errors on the log scale."),
   (1.31, "This is the upper limit."),
   (1.21, "You used one standard error. A 95 per cent interval needs 1.96 of them.")],
  ["What is the relative error of each rate, SE ÷ rate?", "The squared relative errors add up. The interval is calculated on the log scale."],
  "The relative errors are 12 ÷ 620 = 0.0194 and 10 ÷ 500 = 0.0200, together √(0.0194² + 0.0200²) = 0.0278. The factor is exp(1.96 × 0.0278) = 1.056. So the limits are 1.24 ÷ 1.056 = 1.17 and 1.24 × 1.056 = 1.31.",
  "explainer#intervals", ["C7"])
p.text("Q11", "core", "G4", "An invented report compares unemployed with employed people of the same age. The death rate of the unemployed is 3.0 times as high at 25 to 44, 2.0 times at 45 to 59 and 1.1 times at 60 to 64. With an old standard population, the standardised ratio is 1.3. A colleague wants to report only this number. What gets lost, and what do you suggest?",
  [(2, "Says that the ratio falls strongly with age and that 1.3 hides the large ratio among younger people (or gives most weight to the oldest group)."),
   (1, "Says that the standardised ratio depends on the standard here, because the ratio differs by age; a younger standard would give a larger one."),
   (2, "Suggests to show the rates or ratios at each age, with the standardised ratio and its standard beside them (or a separate number for younger and older people).")],
  "The ratio falls from 3.0 to 1.1 with age. The number 1.3 lies close to the oldest group, because most deaths happen there and the standard gives it much weight. Readers would believe that unemployed and employed people of 30 hardly differ, although the death rate of the first is three times as high. With a younger standard, the ratio would be larger, so the number says as much about the standard as about the people. I would show the rates at each age in a table or figure, and give the standardised ratio with its standard in the text.",
  ["At which ages do most deaths happen?", "What would a younger standard do to 1.3?"],
  "One number can stand for several only if they are similar. If the ratio changes with age, the standardised ratio is a mixture, and the standard decides about the mix. The rates at each age are the result, and the standardised number is a summary.",
  "explainer#hides", ["C11"])
p.choice("Q12", "refresh", "G1", "Which of these comparisons needs the ages of the groups least?",
  [("Heart attacks per 1,000 residents in a mountain village and in a new housing estate", False, "Heart attacks depend strongly on age, and the residents probably differ in age."),
   ("The share of smokers among 15-year-olds in two types of schools", True, "Yes. All pupils have the same age, so age cannot explain a difference."),
   ("The share of people with back pain among workers and pensioners", False, "The groups differ in age by their very definition."),
   ("Deaths per 1,000 residents in 1980 and in 2020", False, "The population has aged between the two years.")],
  ["In which case do the groups have the same ages by design?"],
  "Age matters for a comparison if it goes along with the outcome and differs between the groups. Among 15-year-olds, it does not differ. Restricting a study to one age is the simplest way to remove its influence.",
  "explainer#motivation", ["C2"])
p.number("Q13", "refresh", "G2", "A town has 3 deaths per 1,000 residents under 65 and 60 per 1,000 from 65 on. In the standard, 20 per cent of the people are 65 or older. What is the standardised death rate per 1,000? Give one decimal.", 14.4, 0.06, 1,
  [(31.5, "This is the simple mean of both rates. The older one counts with 20 per cent only."),
   (48.6, "You exchanged the weights. The younger group has 80 per cent."),
   (12, "This is the part of the older group. Add the part of the younger one.")],
  ["Which weight does each rate have in the standard?"],
  "0.80 × 3 + 0.20 × 60 = 2.4 + 12 = 14.4 deaths per 1,000. Most of it comes from the older group, although only a fifth of the people belong to it.",
  "explainer#direct", ["C2"])
p.choice("Q14", "refresh", "G3", "What does a standardised mortality ratio of 0.8 mean?",
  [("80 per cent of the residents survive the year", False, "The SMR compares numbers of deaths and says nothing about survivors."),
   ("20 per cent fewer deaths than expected", True, "Yes. Observed ÷ expected is 0.8."),
   ("0.8 deaths per 1,000 residents and year", False, "The SMR is a ratio and no rate."),
   ("20 per cent fewer deaths than in the neighbouring district", False, "The SMR compares with the standard. The neighbour has an SMR of its own.")],
  ["Which two numbers are divided?"],
  "The SMR divides the observed deaths by those that would be expected if the residents had the standard rates at each age. 0.8 means that 80 deaths happened for every 100 expected ones.",
  "explainer#indirect", ["C8"])
p.choice("Q15", "refresh", "G4", "You standardise the death rates of European countries from all causes together. Then you change from a younger to an older standard population. What happens for sure?",
  [("All of these rates rise.", True, "Yes. From childhood on, death rates rise with age, and the higher ages now count more."),
   ("The order of the populations turns round.", False, "This can only happen if their rates cross."),
   ("The ratio of two standardised rates rises.", False, "It can rise, fall or stay. This depends on how the ratio changes with age."),
   ("The crude rates rise as well.", False, "Crude rates do not use a standard.")],
  ["Which ages have the highest death rates?"],
  "From childhood on, death rates from all causes rise with age, so more weight for higher ages raises every average. For a cause that is most frequent among babies, it would be the other way round. The ratio of two populations stays the same only if it is the same at every age. This is why each standardised rate needs the name of its standard.",
  "explainer#standard", ["C4", "C5"])
p.text("Q16", "refresh", "G4", "A press release says: \"Fewer people die of strokes: the standardised rate fell by 30 per cent.\" The hospital association replies that it has never treated so many patients with strokes. Can both be right? Explain in two or three sentences.",
  [(2, "Says that both can be right: the risk at a given age has fallen (or is lower), while the number of older people has grown, so the number of patients can rise."),
   (1, "Says which number belongs to which question: standardised rate for the change of the risk, number of cases for hospitals and planning.")],
  "Yes. The standardised rate says that people of the same age die of strokes less often than before. The number of patients also depends on how many older people there are, and it grows when the population ages, or when more patients survive and need treatment. The first number suits the question of progress, the second one the planning of beds.",
  ["What does the standardised rate hold constant?", "What has happened to the number of older people?"],
  "A standardised rate removes the growth and the ageing of the population. Both are real for a hospital. A good report gives the number of cases, the crude rate and the standardised rate, and says which question each answers.",
  "explainer#hides", ["C1", "C3"])

c = p.check
p.task("women-men", "Women and men with the same ages", "G2",
  ["Which two sums make a crude rate, and which weights does the standardised one take?",
   "Crude: all deaths divided by all people. Standardised: the sum of share times deaths / population.",
   "The guided part has both expressions in the step \"The same ages for both years\", and the limits of a ratio in the step on the intervals."],
  [c("Crude rate of women", "by_sex[sex == \"women\", crude]", "a table `by_sex` with the columns `sex` and `crude`", 875.5791, 0.5, [(8.755791, "The multiplier 100000 is missing or too small."), (1329.0807, "This is the simple mean of the rates. Divide the sum of the deaths by the sum of the people.")]),
   c("Standardised rate of women", "by_sex[sex == \"women\", standardised]", "a table `by_sex` with the columns `sex` and `standardised`", 579.6996, 0.5, [(740.0884, "This is the rate with the European standard."), (776.7207, "This is the rate of men.")]),
   c("Ratio of men to women", "ratio_men_women", "a number `ratio_men_women`", 1.3398676, 0.002, [(0.9727399, "This is the ratio of the crude rates. Take the column standardised."), (0.7463424, "This is women divided by men.")]),
   c("Lower limit of the ratio", "ratio_limits[[1]]", "two numbers in `ratio_limits`", 1.322132, 0.002, [(1.3309, "This uses one standard error. A 95 per cent interval needs 1.96 of them."), (1.357842, "This is the upper limit.")])],
  "The crude rate is higher among women, 876 against 852 deaths per 100,000. With the same ages, it is 580 against 777, so men die 1.34 times as often. The interval of the ratio runs from 1.32 to 1.36. More women than men are of high age: 21 against 18 per cent are 65 or older. So their crude rate is the higher one, although their death rate is lower at almost every age.",
  ["C2", "C3"])
p.task("other-standard", "The European standard", "G4",
  ["What has to add up to 1 for each sex?",
   "The weights of the standard have to become shares, separately for men and women. Look at the first task.",
   "The first blank needs the column europe_2013 and by = sex. The second one is the expression of the first task."],
  [c("Standardised rate of men", "european[sex == \"men\", standardised]", "a table `european` with the columns `sex` and `standardised`", 987.2, 0.6, [(493.6, "The shares add up to 0.5. Calculate them separately for each sex: by = sex."), (776.7207, "This is the rate with the world standard."), (0.009872, "The multiplier 100000 is missing.")]),
   c("Ratio with the European standard", "ratio_european", "a number `ratio_european`", 1.3338946, 0.002, [(1.3398676, "This is the ratio with the world standard."), (0.7496844, "This is women divided by men.")])],
  "The rates rise by more than a quarter, from 777 to 987 for men and from 580 to 740 for women, because the European standard is older. The ratio hardly moves, from 1.340 to 1.334, because the ratio of men to women is similar at most of the ages at which people die. The level belongs to the standard, and the ratio is nearly the same here.",
  ["C4", "C5"])
p.task("smr-men", "Deaths of men with the rates of women", "G3",
  ["Whose rates and whose people make the expected deaths?",
   "Take the death rates of women at each age, join them to the table of men, multiply by the men, and add up. The SMR is the observed number divided by this.",
   "Put the observed number and its two limits into one vector with c(), and divide all three by the expected deaths."],
  [c("SMR of men", "smr_men[[1]]", "three numbers in `smr_men`", 1.3543058, 0.002, [(0.7383857, "This is expected divided by observed."), (0.7592564, "These are the deaths of women, expected with the rates of men."), (1.3398676, "This is the direct ratio with the world standard.")]),
   c("Lower limit", "smr_men[[2]]", "three numbers in `smr_men`", 1.3416844, 0.002),
   c("Upper limit", "smr_men[[3]]", "three numbers in `smr_men`", 1.3670164, 0.002)],
  "With the death rates of women, about 32,500 men would have died in 2019. In fact, 44,026 did, 35 per cent more (interval 34 to 37). The SMR of 1.35 lies close to the direct ratio of 1.34. This agreement is no law. From 45 to 84, men die 1.4 to 1.6 times as often as women, and from 85 on 1.18 times. Both ways give the oldest group a similar weight, so both mixtures end near the same value.",
  ["C8", "C9"])
p.write(["data.table"])
