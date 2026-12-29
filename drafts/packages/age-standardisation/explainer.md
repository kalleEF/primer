## Two towns and a contradiction {#question}

A country compares deaths in two towns. The numbers are invented.

| Deaths per 1,000 residents and year | University town | Seaside town |
| :-- | --: | --: |
| All residents | 6.8 | 14.2 |
| Residents under 65 | 2 | 1 |
| Residents aged 65 or older | 50 | 45 |

The first row makes the seaside town look like a dangerous place: more than twice as many of its residents die each year. The other two rows say that it is the safer one, for the young and for the old.

:::check
All numbers are correct. How can the total point one way and both of its parts the other? Think of who moves to a university town and who moves to the sea.
+++
At the seaside, 30 of 100 residents are 65 or older, in the university town only 10 of 100. Old people die more often everywhere. The first row mixes two things: how dangerous a town is at each age, and how old its residents are.
:::

## Why comparisons need the same ages {#motivation}

Most diseases become more frequent with age, and so does death. Whoever compares two countries, two years or two social groups therefore compares their ages as well, often without noticing. In social epidemiology, this happens all the time: districts with much poverty can be young or old, and in many countries older people have spent fewer years at school.

A forecast for Germany shows how far two correct numbers can part. [The Global Burden of Disease study expects the number of people with dementia in Germany to rise from 1.7 million in 2019 to 2.8 million in 2050, by 65 per cent. The age-standardised share of people with dementia hardly changes, by 1.8 per cent.]{C1} The first number belongs to those who plan care: they need places for people, however old the country is. The second belongs to those who ask whether the risk has changed: at the same age, people in 2050 would have dementia about as often as today.

Age standardisation produces the second kind of number. The idea is simple. [Two populations keep their own rates at each age, and both are given the same ages.]{C2} What still differs cannot come from age.

You will learn to do this in two ways, with and without a rate for each age. You will also choose the ages that both populations receive, and say what the result means and what it hides. The [difference and the ratio](primer:absolute-and-relative-inequality) of two standardised rates then describe a gap that is free of age. Decomposition methods begin at the same point and ask how much of a gap the ages make up.

## A crude rate is an average {#crude}

:::skip
Skip this section if you can calculate a crude rate from the rates at each age and the shares of the age groups.
:::

How does a town arrive at 6.8 deaths per 1,000 residents? The rate of all residents, called the crude rate, is the average of the rates at each age. Each age counts as much as it has residents:

$$\text{university town: } 0.90 \times 2 + 0.10 \times 50 = 6.8 \qquad \text{seaside: } 0.70 \times 1 + 0.30 \times 45 = 14.2$$

In the picture, each age group is a rectangle. Its width is the share of residents, its height the death rate. The area of both rectangles together is the crude rate.

![Two pairs of rectangles. University town: a wide low one for the 90 per cent of residents under 65, with 2 deaths per 1,000. A narrow high one stands for the 10 per cent aged 65 or older, with 50 deaths. Seaside town: 70 per cent with 1 death, and a much wider high one for the 30 per cent aged 65 or older with 45 deaths. The dashed line shows the crude rate, 6.8 and 14.2.](figures/towns.svg)

The second rectangle at the seaside is a little lower than in the university town, and three times as wide. This width makes the crude rate so high. It happens in real data as well: [in early 2020, fewer of the people with confirmed COVID-19 died in Italy than in China in every age group, and more in total, because the cases in Italy were much older.]{C20}

The same thing can create a social gap out of nothing.

:::example A gap that is only age
A disease affects 10 per cent of younger and 40 per cent of older adults, whatever their education. Both age groups have the same size. Low education is rarer among the younger ones: 10 per cent of them have it, and 40 per cent of the older ones.

Of 1,000 younger and 1,000 older adults, 100 and 400 have a low education. Among them, 10 + 160 = 170 of 500 are ill, or 34 per cent. Of the 900 and 600 with a high education, 90 + 240 = 330 of 1,500 are ill, or 22 per cent.

A report would find a gap of 12 points between the groups, although education makes no difference at any age.
:::

## The same ages for both {#direct}

:::skip
Skip this section if you can standardise two rates directly and say in one sentence what the result means.
:::

The remedy follows from the picture: make the rectangles equally wide. [In **direct standardisation**, you take the shares of one population for all, the standard population. Each town keeps its own rates.]{C2}

Suppose that 20 of 100 people in the country are 65 or older. With these ages, the towns have

$$\text{university town: } 0.80 \times 2 + 0.20 \times 50 = 11.6 \qquad \text{seaside: } 0.80 \times 1 + 0.20 \times 45 = 9.8$$

The order has turned round. Per 1,000 residents, 1.8 more people would die each year in the university town if both towns had the ages of the country. The ratio is 11.6 ÷ 9.8 = 1.18.

The word "would" matters. [A standardised rate is no rate that anybody could count in the town. It is a number for comparison]{C3}, and alone it says little. In the university town, 6.8 of 1,000 residents die each year, and 11.6 is what would happen with other residents.

:::formal In general
For age groups $i = 1, \dots, k$, let $d_i$ be the deaths and $n_i$ the people (or person-years) in the population, and $w_i$ the share of the standard population, with $\sum w_i = 1$:

$$\text{crude rate} = \frac{\sum d_i}{\sum n_i} = \sum \frac{n_i}{n}\,\frac{d_i}{n_i} \qquad \text{standardised rate} = \sum w_i\,\frac{d_i}{n_i}$$

Both are weighted averages of the same rates. They differ in the weights alone.
:::

:::check
A colleague takes a standard in which half of the people are 65 or older. Calculate both rates and their ratio. What has changed, and what has not?
+++
University town: 0.5 × 2 + 0.5 × 50 = 26.0. Seaside: 0.5 × 1 + 0.5 × 45 = 23.0. The ratio is 1.13. The rates are more than twice as high as before, because this standard is much older. The university town still has the higher one, because it has the higher rate at both ages.
:::

## Which standard? {#standard}

:::skip
Skip this section if you can say what an older standard does to the level, the ratio and the order of standardised rates, and which rule follows for a comparison of two reports.
:::

The standard is a choice, and it decides about the level of the result.

- **The level.** [In 2013, Eurostat replaced the European standard population of 1976 by an older one. Rates of the years 2000 to 2009 were on average 79 per cent higher with the new standard]{C4}, although nobody had died in addition. [Therefore, only rates with the same standard may be compared.]{C5}
- **The ratio.** If one population has twice the rate at every age, the ratio is 2 with every standard. If the ratio differs by age, the result is a mixture, and an old standard gives more weight to the old.
- **The order.** If the rates cross, with one population better among the young and the other among the old, the standard decides which one looks better. Then no single number is fair, and the rates at each age belong in the report.

There is no true standard. Use one that is usual in your field, so that others can compare: for Europe, the standard of 2013, and for the world, the one of the WHO. [In September 2026, the WHO published a new one for the years 2026 to 2050. It replaces the standard for 2000 to 2025 and is much older, so older results cannot be continued without a new calculation.]{C6} If your question is about two groups alone, the ages of both together or those of the group in question are reasonable as well. State the choice and make it before you see the results.

:::pitfall The ages of the age groups
Within a wide age group such as "65 or older", people at the seaside may still be older than elsewhere. Standardisation cannot remove what the groups hide. Five-year groups are usual, and the last one should not begin too early.
:::

## How sure is the rate? {#intervals}

:::skip
Skip this section if you can calculate the standard error of a standardised rate and know when the simple interval does not suit.
:::

Each rate rests on a number of deaths, and small numbers vary by chance. If the deaths $d_i$ follow a Poisson distribution, the standard error of the standardised rate is

$$\text{SE} = \sqrt{\sum w_i^2\,\frac{d_i}{n_i^2}}$$

An age group with few people and a large weight in the standard can dominate this sum. That is the price of direct standardisation: an unusual population makes the rate uncertain.

[With 100 deaths or more in all, the interval of 1.96 standard errors to each side is good enough. With fewer, the method of Dobson works well. Below 10 deaths, no standardised rate should be reported.]{C7} The ratio of two standardised rates needs the logarithmic scale, with the relative standard errors SE ÷ rate in place of those of the shares. The primer on [absolute and relative inequality](primer:absolute-and-relative-inequality#intervals) shows the steps.

## When rates at each age are missing {#indirect}

:::skip
Skip this section if you can calculate a standardised mortality ratio and explain why two of them cannot be compared.
:::

A village has 15 deaths in a year. A rate for each age would rest on one or two deaths, or the ages of the dead are unknown. The indirect way turns the question round: how many deaths would you expect if the village had the rates of the country at each age?

[Multiply the rates of the country by the number of villagers at each age, and add up. Then divide the deaths that were observed by the expected ones. The result is the **standardised mortality ratio**, SMR.]{C8} It needs only the ages of the villagers and the total number of their deaths.

:::example One village
The village has 800 residents under 65 and 200 aged 65 or older. The country has 2 and 50 deaths per 1,000.

Expected: 0.8 × 2 + 0.2 × 50 = 11.6 deaths. Observed: 15. The SMR is 15 ÷ 11.6 = 1.29. The village has 29 per cent more deaths than expected from its ages. With only 15 deaths, the interval is wide: [the limits of the observed number, 8.4 and 24.7, divided by the expected one]{C9} give 0.72 to 2.13.
:::

The SMR has a trap. [It compares each population with the standard. Two SMRs cannot simply be compared with each other]{C10}, because each one uses the ages of its own population as weights.

:::check
Town A has 12 deaths per 1,000 residents under 65 and 50 per 1,000 older ones. Town B has 6 and 25, exactly half. The country has 2 and 50. In A, half of the residents are 65 or older, in B 5 of 100. Calculate both SMRs.
+++
Town A: observed 0.5 × 12 + 0.5 × 50 = 31, expected 0.5 × 2 + 0.5 × 50 = 26 per 1,000. SMR = 1.19. Town B: observed 0.95 × 6 + 0.05 × 25 = 6.95, expected 0.95 × 2 + 0.05 × 50 = 4.4. SMR = 1.58. The town with twice the death rate at every age has the lower SMR.
:::

Two SMRs only agree with the direct way if each population differs from the standard by the same factor at every age, or if both have similar ages. If rates at each age exist, the direct way is safer for comparisons.

## What one number hides {#hides}

:::skip
Skip this section if you can name three questions for which a standardised rate is the wrong answer.
:::

- **The pattern by age.** The seaside town has half of the death rate under 65 and 90 per cent of it above. The standardised ratio of 9.8 ÷ 11.6 = 0.84 lies between both and tells neither. [A standardised rate should therefore stand next to the rates at each age.]{C11}
- **The size of the problem.** If you plan beds, doctors or budgets, you need the number of ill people, and with it the crude rate.
- **All other differences.** Two populations with the same ages can still differ in sex, income or habits. The same method can standardise for sex as well. It describes a difference and does not say what causes it.

## In short {#summary}

A crude rate mixes the risk at each age with the ages of the people. Standardisation gives all populations the same ages.

| | Direct | Indirect |
| :-- | :-- | :-- |
| You need | deaths and people at each age, and a standard population | people at each age, the total number of deaths, and standard rates |
| Result | a rate with the ages of the standard | observed ÷ expected deaths (SMR) |
| Suits | comparisons of several populations | small populations against one standard |
| Take care | the standard decides about the level | two SMRs cannot simply be compared |

A sentence for a report on the towns: "The crude death rate was higher at the seaside (14.2 against 6.8 per 1,000 residents and year), because more of its residents are 65 or older. With the ages of the country as the standard, it was lower (9.8 against 11.6), and it was lower in both age groups."
