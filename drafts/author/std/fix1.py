import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/age-standardisation/"; P = "/home/claude/work/v16/p/std/"
edit(D + "explainer.md", [
 ("The first row makes the seaside town look like a dangerous place: more than twice as many of its residents die each year. The other two rows say that it is the safer one, for the young and for the old.",
  "The first row makes the seaside town look bad: more than twice as many of its residents die each year. The other two rows point the other way. In both age groups, its death rate is the lower one."),
 ("Old people die more often everywhere. The first row mixes two things: how dangerous a town is at each age, and how old its residents are.", "Older people die more often everywhere. The first row mixes two things: how high the death rate is at each age, and how old the residents are."),
 ("A forecast for Germany shows how far two correct numbers can part. [The Global Burden of Disease study expects the number of people with dementia in Germany to rise from 1.7 million in 2019 to 2.8 million in 2050, by 65 per cent. The age-standardised share of people with dementia hardly changes, by 1.8 per cent.]{C1} The first number belongs to those who plan care: they need places for people, however old the country is. The second belongs to those who ask whether the risk has changed: at the same age, people in 2050 would have dementia about as often as today.",
  "A forecast for Germany shows how far two numbers from one study can part. The team of the Global Burden of Disease study (2022) looked at dementia. [It expects 2.8 million people with dementia in Germany in 2050, after 1.7 million in 2019. This is a rise by 65 per cent, with an uncertainty from 35 to 101. For the age-standardised share of people with dementia, it expects little change: 1.8 per cent, with an uncertainty from −6.5 to 13.5.]{C1} The first number belongs to those who plan care: they need places for people, however old the country is. The second belongs to those who ask whether the risk changes: at the same age, people in 2050 would have dementia about as often as today."),
 ("What still differs cannot come from age.\n", "What still differs cannot come from the shares of the age groups.\n"),
 ("of two standardised rates then describe a gap that is free of age. Decomposition methods begin at the same point and ask how much of a gap the ages make up.", "of two standardised rates then describe a gap between populations with the same ages. A [decomposition](primer:kitagawa-decomposition) begins at the same point and asks how much of a gap goes along with the ages."),
 ("The second rectangle at the seaside is a little lower than in the university town, and three times as wide. This width makes the crude rate so high. It happens in real data as well: [in early 2020, fewer of the people with confirmed COVID-19 died in Italy than in China in every age group, and more in total, because the cases in Italy were much older.]{C20}\n\nThe same thing can create a social gap out of nothing.",
  "The second rectangle at the seaside is a little lower than in the university town, and three times as wide. This width makes the crude rate so high. Julius von Kügelgen and colleagues (2021) found the same in real data. [In the reports up to 9 March 2020, the share of deaths among people with confirmed COVID-19 was lower in Italy than in China in every age group. In total, it was higher, because the cases in Italy were much older.]{C20}\n\nThe same thing can create a social gap out of nothing."),
 ("""A disease affects 10 per cent of younger and 40 per cent of older adults, whatever their education. Both age groups have the same size. Low education is rarer among the younger ones: 10 per cent of them have it, and 40 per cent of the older ones.

Of 1,000 younger and 1,000 older adults, 100 and 400 have a low education. Among them, 10 + 160 = 170 of 500 are ill, or 34 per cent. Of the 900 and 600 with a high education, 90 + 240 = 330 of 1,500 are ill, or 22 per cent.

A report would find a gap of 12 points between the groups, although education makes no difference at any age.""",
  """A disease affects 10 per cent of the younger and 40 per cent of the older adults, whatever their education. Of the younger ones, 15 per cent went to school for a short time only, and 45 per cent of the older ones.

| | 1,000 younger adults | 1,000 older adults | Together |
| :-- | --: | --: | --: |
| Low education, people | 150 | 450 | 600 |
| of them ill | 15 | 180 | 195, or 32.5% |
| High education, people | 850 | 550 | 1,400 |
| of them ill | 85 | 220 | 305, or 21.8% |

A report would find a gap of 10.7 points between the two groups, although their members are ill equally often at the same age."""),
 ("The remedy follows from the picture: make the rectangles equally wide. [In **direct standardisation**", "Think of each age group as a rectangle, as wide as its share of the residents and as high as its death rate. Two towns become comparable if their rectangles are made equally wide. [In **direct standardisation**"),
 ("$$\\text{crude rate} = \\frac{\\sum d_i}{\\sum n_i} = \\sum \\frac{n_i}{n}\\,\\frac{d_i}{n_i} \\qquad \\text{standardised rate} = \\sum w_i\\,\\frac{d_i}{n_i}$$\n\nBoth are weighted averages of the same rates. They differ in the weights alone.",
  "$$\\text{crude rate} = \\frac{\\sum d_i}{n} = \\sum \\frac{n_i}{n}\\,\\frac{d_i}{n_i} \\qquad \\text{standardised rate} = \\sum w_i\\,\\frac{d_i}{n_i}$$\n\nHere, $n = \\sum n_i$ is the number of all people. Both are weighted averages of the same rates and differ in the weights alone. The ratio of the section \"When rates at each age are missing\" uses rates $r_i$ from outside: $\\text{SMR} = \\sum d_i / \\sum n_i r_i$."),
 ("and an old standard gives more weight to the old.", "and an older standard gives more weight to older people."),
 ("with one population better among the young and the other among the old,", "with one population better at younger and the other at older ages,"),
 ("State the choice and make it before you see the results.\n", """State the choice and make it before you see the results.

:::check
You compare the deaths of people without a home in Hamburg, Munich and Berlin. Most of them are between 30 and 60 years old. Which standard do you take, and which sentence names it in the report?
+++
Two answers have a good reason. The ages of all homeless people in the three cities together describe the people of the report, and no rate gets a large weight from ages that hardly occur among them. "Rates were directly standardised to the ages of all people without a home in the three cities." The European standard of 2013 allows a comparison with other German reports, but it gives much weight to ages with very few homeless people, so these rates would be uncertain. Whatever you choose, all three cities get the same standard, and the crude rates stand beside it.
:::
"""),
 ("Five-year groups are usual, and the last one should not begin too early.", "Many reports use groups of five years. The last one should not begin too early."),
 ("An age group with few people and a large weight in the standard can dominate this sum. That is the price of direct standardisation: an unusual population makes the rate uncertain.\n\n[With 100 deaths or more in all, the interval of 1.96 standard errors to each side is good enough. With fewer, the method of Dobson works well. Below 10 deaths, no standardised rate should be reported.]{C7} The ratio of two standardised rates needs the logarithmic scale, with the relative standard errors SE ÷ rate in place of those of the shares. The primer on [absolute and relative inequality](primer:absolute-and-relative-inequality#intervals) shows the steps.",
  """An age group with few people and a large weight in the standard can dominate this sum. That is the price of direct standardisation: an unusual population makes the rate uncertain.

:::example The two towns with 10,000 residents each
In the university town, 18 of 9,000 younger and 50 of 1,000 older residents die, at the seaside 7 of 7,000 and 135 of 3,000. With the standard of 80 and 20 per cent:

- University town: SE = $\\sqrt{0.8^2 \\times 18/9000^2 + 0.2^2 \\times 50/1000^2}$ = 0.00146, or 1.46 deaths per 1,000. Seaside: 0.83.
- Difference: 11.6 − 9.8 = 1.8. The squared standard errors add up, $\\sqrt{1.46^2 + 0.83^2}$ = 1.68, so the 95 per cent interval is 1.8 ± 1.96 × 1.68, from −1.5 to 5.1.
- Ratio: 1.18. On the logarithmic scale, the squared *relative* errors add up: $\\sqrt{(1.46/11.6)^2 + (0.83/9.8)^2}$ = 0.152. The limits are 1.18 divided by and multiplied with exp(1.96 × 0.152) = 1.35, from 0.88 to 1.60.

After one year, chance could explain the difference between the towns.
:::

Two conditions belong to these intervals. The populations must not overlap: compare a district with the rest of the country, and not with a country that contains it. And there have to be enough deaths. [Morris and colleagues (2018) tested this with simulations. With 100 deaths or more in all, the simple interval is good enough. With fewer, they recommend the method of Dobson, which starts from the exact limits of the number of deaths. Below 10 deaths, they advise against any standardised rate.]{C7} The last script of the practice contains this method. The primer on [absolute and relative inequality](primer:absolute-and-relative-inequality#intervals) explains why a ratio needs the logarithmic scale."""),
 ("With only 15 deaths, the interval is wide: [the limits of the observed number, 8.4 and 24.7, divided by the expected one]{C9} give 0.72 to 2.13.", "With only 15 deaths, the interval is wide. [It takes the exact limits of the observed number and divides them by the expected one.]{C9} The limits of 15 are 8.4 and 24.7 (in R with `qchisq()`, as in the practice). Divided by 11.6, they give 0.72 to 2.13."),
 ("Two SMRs only agree with the direct way if each population differs from the standard by the same factor at every age, or if both have similar ages. If rates at each age exist, the direct way is safer for comparisons.",
  "Two SMRs only agree with the direct way if each population differs from the standard by the same factor at every age, or if both have similar ages. How much this matters in practice is disputed. [Ikhan Kim and colleagues (2020) report both sides: some authors hold that comparisons of SMRs are robust enough, others ask for the direct way.]{C22} If rates at each age exist, the direct way is safer."),
 ("- **The pattern by age.** The seaside town has half of the death rate under 65 and 90 per cent of it above. The standardised ratio of 9.8 ÷ 11.6 = 0.84 lies between both and tells neither. [A standardised rate should therefore stand next to the rates at each age.]{C11}",
  "Both ways end in a single number. Three questions show what it cannot tell.\n\n- **The pattern by age.** The seaside town has half of the death rate under 65 and 90 per cent of it above. The standardised ratio of 9.8 ÷ 11.6 = 0.84 lies between both and tells neither. [If a standardised rate does not reflect the rates at each age, both should stand side by side.]{C11}"),
 ("It describes a difference and does not say what causes it.\n", """It describes a difference and does not say what causes it.

:::check
Two counties have the same standardised rate of heart attacks. A table shows: under 65, county X has 3 and county Y 5 per 1,000. From 65 on, X has 40 and Y 32. What would you tell a reader who concludes that both counties have the same problem?
+++
The rates cross. County Y has more heart attacks among younger people, county X among older ones, and with this standard both balance out. With an older standard, X would look worse, with a younger one Y. Each county needs another programme. This can only be seen in the rates by age, so they belong in the report.
:::
"""),
 ("A crude rate mixes the risk at each age with the ages of the people.", "A crude rate mixes the rates at each age with the ages of the people."),
])
edit(D + "case.md", [
 ("The government has set targets, and its reports use age-standardised numbers. [Katherine Thurber and colleagues asked in 2022 what this method does to the answer. They used", "The government has set targets, and its reports use age-standardised numbers. Katherine Thurber and colleagues (2022) asked what this method does to the answer. [They used"),
 ("Deaths per 100,000 people in 2016 (Table 1 of the article):", "Deaths per 100,000 people in 2016, the ratios with their 95 per cent intervals (Table 1 of the article):"),
 ("| [0.62]{C14} |", "| [0.62 (0.60 to 0.65)]{C14} |"), ("| [1.61]{C14} |", "| [1.61 (1.56 to 1.65)]{C14} |"), ("| [2.05]{C14} |", "| [2.05 (2.01 to 2.09)]{C14} |"),
 ("Does this mean that they live more safely?", "Does this mean that fewer of them die than of other Australians of the same age?"),
 ("The Australian standard has many old people, so the last row weighs most.", "The Australian standard has many people of 75 and older, so the last row weighs most."),
 ("[The authors therefore recommend this standard, because it describes the population that the report is about.]{C16}", "[If a standard is required, the authors therefore recommend this one, because it describes the population that the report is about.]{C16}"),
 ("The ratio changed little, from 1.68 to 1.61 and from 2.12 to 2.05.]{C17} The absolute gap has shrunk, and the relative one has nearly stayed.", "The ratio changed little, from 1.68 to 1.61 and from 2.12 to 2.05.]{C17} With the Australian ages, the interval of the difference was 374 to 497 at first and 303 to 382 later. So the fall by 93 deaths has an interval from about 20 to 166, calculated with the steps of the explainer. The absolute gap has shrunk, and the relative one has nearly stayed."),
 ("The rates at each age show it most clearly. [The authors ask that these rates always stand next to a standardised one]{C11}, because a single number hides that the ratio falls from 3.8 to 1.1.", "The rates at each age show it most clearly. [Where one number does not reflect them, as here, the authors ask that both are presented together]{C11}: the ratio falls from 3.8 to 1.1."),
 ("- **The data have gaps.**", "- **Chance.** The Aboriginal and Torres Strait Islander population is small, so its rates by age are less certain than those of the others. At 75 and older, the interval of the ratio is 1.03 to 1.21.\n- **The data have gaps.**"),
])
edit(D + "practice/practice.Rmd", [
 ("Did 34 years of medicine and wealth change nothing?", "Did nothing change in 34 years?"),
 ("The rates at most ages must have fallen. A higher share of old people pushes the crude rate up, so something has to pull it down.", "The rates must have fallen at the ages at which many people die. A higher share of older people pushes the crude rate up, so something has to pull it down."),
 ("# Rates rise by a factor of 100 with age, so the axis is logarithmic\nmatplot(wide$age, wide[, .(`1969`, `2003`)], type = \"b\", pch = c(1, 19), lty = c(2, 1),\n  col = \"black\", log = \"y\", xlab = \"Age group (first year)\", ylab = \"Deaths per 100,000\")\n",
  "# From children to the oldest, the rates rise by a factor of several hundred. On a logarithmic\n# axis, equal steps are equal factors. axis() writes round values.\nmatplot(wide$age, wide[, .(`1969`, `2003`)], type = \"b\", pch = c(1, 19), lty = c(2, 1),\n  col = \"black\", log = \"y\", yaxt = \"n\", xlab = \"Age group (first year)\",\n  ylab = \"Deaths per 100,000\")\naxis(2, at = c(10, 100, 1000, 10000), labels = c(\"10\", \"100\", \"1,000\", \"10,000\"), las = 1)\n"),
 ("At every age, fewer people died in 2003. The ratios run from about 0.3 for the youngest to 0.8 for the oldest.", "At every age, the death rate was lower in 2003. The ratios lie between 0.2 and 0.6 up to the age of 84, and at 0.79 from 85 on. The number of deaths is another matter: from 80 on, more people died in 2003 than in 1969, because many more reached this age."),
 ("exp(log_ratio + c(estimate = 0, lower = -1.96, upper = 1.96) * log_se)\n```\n\nAt the same ages, mortality in 2003 was 0.64 times that of 1969, with an interval from 0.634 to 0.646.",
  "exp(log_ratio + c(estimate = 0, lower = -1.96, upper = 1.96) * log_se)\n\n# Difference between both years. On this scale, the squared standard errors themselves add up.\ndifference <- old$standardised - new$standardised\ndifference_se <- sqrt(old$se^2 + new$se^2)\ndifference + c(estimate = 0, lower = -1.96, upper = 1.96) * difference_se\n```\n\nAt the same ages, mortality in 2003 was 0.64 times that of 1969, with an interval from 0.634 to 0.646. This is a decline by 483 deaths per 100,000 (471 to 494)."),
 ("It is close to the direct ratio of 0.64, because the rates fell at every age. The SMR uses the ages of 2003 as weights, and the direct ratio those of the world standard.",
  "The SMR uses the ages of 2003 as weights, and the direct ratio those of the world standard. Still, the SMR is close to the direct ratio of 0.64. Look at the ratios by age for the reason: from 45 to 84, where about half of the deaths happen, they are nearly the same, between 0.56 and 0.62."),
 ("In 2019, the crude death rate of women in Sweden was higher than that of men. Compare both with the ages of the world standard.", "In 2019, the crude death rate of women in Sweden was higher than that of men. Compare both with the ages of the world standard, and give the interval of the ratio."),
 ("by_sex <- last[, .(\n  crude = 100000 * ____,\n  standardised = 100000 * ____\n), keyby = sex]\nby_sex\n\n# Ratio of men to women with the same ages\nratio_men_women <- by_sex[sex == \"men\", standardised] / by_sex[sex == \"women\", standardised]\nratio_men_women\n```",
  "by_sex <- last[, .(\n  crude = 100000 * ____,\n  standardised = 100000 * ____,\n  se = 100000 * sqrt(sum(share^2 * deaths / population^2))\n), keyby = sex]\nby_sex\n\n# Ratio of men to women with the same ages\nratio_men_women <- by_sex[sex == \"men\", standardised] / by_sex[sex == \"women\", standardised]\nratio_men_women\n\n# Its lower and upper limit, on the log scale and back\nratio_limits <- NULL\n____\n```"),
])
edit(D + "practice/solutions.R", [
 ("by_sex <- last[, .(\n  crude = 100000 * sum(deaths) / sum(population),\n  standardised = 100000 * sum(share * deaths / population)\n), keyby = sex]\nby_sex\n\n# Ratio of men to women with the same ages\nratio_men_women <- by_sex[sex == \"men\", standardised] / by_sex[sex == \"women\", standardised]\nratio_men_women\n",
  "by_sex <- last[, .(\n  crude = 100000 * sum(deaths) / sum(population),\n  standardised = 100000 * sum(share * deaths / population),\n  se = 100000 * sqrt(sum(share^2 * deaths / population^2))\n), keyby = sex]\nby_sex\n\n# Ratio of men to women with the same ages\nratio_men_women <- by_sex[sex == \"men\", standardised] / by_sex[sex == \"women\", standardised]\nratio_men_women\n\n# Its lower and upper limit, on the log scale and back\nrelative_se <- by_sex[, sqrt(sum((se / standardised)^2))]\nratio_limits <- ratio_men_women * exp(c(-1.96, 1.96) * relative_se)\nratio_limits\n"),
])
