## The question {#question}

[Diabetes, mostly of type 2, is more frequent among men and among people with low socioeconomic status.]{C26} Does it hit some combinations harder than others? If so, prevention should look for exactly these groups. Francesca Färber and colleagues (2024) asked this for Germany, and they used the approach of this primer.

## What they did {#design}

[The data come from a telephone survey of the year 2017. The analysis holds 2,253 adults who had no known diabetes.]{C13} The outcome is the German Diabetes Risk Score. [It has 0 to 122 points and predicts the risk of getting type 2 diabetes within five years. Below 46 points, this risk is lower than 2 per cent. Above 63 points, it is higher than 10 per cent. Among other things, the score uses age, waist, smoking, exercise and coffee.]{C14}

Three positions were crossed: sex, education (low, middle, high) and a history of migration (at least one parent born abroad). This gives 2 × 3 × 2 = 12 strata. [The smallest holds 23 people: men with low education and a history of migration. The largest holds 494.]{C15}

## What they found {#results}

[The estimates of the first model range from 30 points (women with high education and a history of migration) to 53 points (men with low education and no history of migration).]{C16}

| | Model 1 | Model 2 |
| :-- | --: | --: |
| Variance between strata | 43.79 | 8.57 |
| Variance within strata | 269.00 | 269.09 |

[From these numbers follow a VPC of 14 per cent and a PCV of about 80 per cent.]{C17} (The article gives 78 per cent. The check below shows why.) In the second model, [men had 4 points more than women, and people with low education 11 points more than those with high education. People with a history of migration had 6 points less than others.]{C18} The distances of the twelve strata from their sums all have intervals that contain zero.

From all this, the authors conclude that social position goes along with diabetes risk, that the positions mostly add up, and that prevention should address large groups such as men and people with little education.

::: check
Calculate the VPC and the PCV from the table.
+++
VPC: 43.79 ÷ (43.79 + 269.00) = 0.14, or 14 per cent. PCV: (43.79 − 8.57) ÷ 43.79 = 0.804, or 80 per cent. The published value is 77.95. [You get it if you compare the two shares in place of the two variances: the VPC falls from 14.00 to 3.09 per cent, and this is a fall by 78 per cent.]{C17} The formula of the article names the variances. For the conclusion, the difference does not matter.
:::

## Three points to look at twice {#critique}

**Age.** Why do people with a history of migration have a lower risk? [On average, they are younger, and age is a part of the score. With age in the model, their difference was no longer distinguishable from zero.]{C19} Age was not among the crossed positions. So a part of what looks like a social pattern is the age of the groups. In your own study, cross age as well, or [standardise](primer:age-standardisation).

**Few and small strata.** Is there really nothing beyond the sum? With 12 strata, the model has little to learn from. [The interval of the second variance goes from 0.25 to 28.6.]{C20} At the lower end, nearly everything is additive. At the upper end, more than half of the differences would not be. The authors name the small strata as a possible reason why no exception was found.

**Odd intervals.** [The published interval of the smallest stratum (23 people) reaches 12.5 points to each side, the one of a large stratum (401 people) 13.1.]{C21} An interval for an average should become narrower with more people. With 401 people and a variance of 269, the standard error is √(269 ÷ 401) = 0.8, so the interval should reach about 1.6 points. All twelve are about 13 points wide on each side. This is 1.96 times the square root of the variance between strata, √43.79 = 6.6. They seem to describe where a further stratum could lie, and not how well the averages are known.

::: check
Which of the three points speaks against the main conclusion, that the positions mostly add up?
+++
None of them refutes it. The second one limits it: with 12 small strata, a true exception could have been missed, so "we found none" is the honest wording. The first point concerns what the sums mean, and the third one how to read a table.
:::

## What to take from it {#lessons}

- Calculate VPC and PCV again if both variances are published. It takes a minute.
- Ask whether age is among the positions. Groups that differ in age differ in nearly every disease.
- Look at the width of the intervals. If it does not depend on the number of people, find out what the interval describes.
- "Mostly additive" is a result for policy, too. Here, it speaks for programmes that reach many people with little education, and against a search for one special group.
