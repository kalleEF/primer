## Ten points between two cities {#question}

In North, 30 per cent of the adults say that their health is poor. In South, it is 20 per cent. The mayor of North wants to know why, and an adviser gives her the numbers by education. They are invented.

| | North | South |
| :-- | --: | --: |
| Adults with low education | 60% | 25% |
| Poor health with low education | 40% | 38% |
| Poor health with high education | 15% | 14% |
| **Poor health, all adults** | **30%** | **20%** |

:::check
Two offices want the money for a programme. One says: "Our people are treated worse than those in South." The other says: "We have other people than South." Which of them has the stronger case? Compare the rows before you open the answer.
+++
The second one. At the same level of education, the cities differ by 2 points and by 1 point. North has many more adults with low education, and their health is worse in both cities. This primer shows how to put numbers on both statements: about 8.6 of the 10 points go along with education, and about 1.4 with health at the same level of education.
:::

## Why gaps have two parts {#motivation}

A gap between two populations can come from two sides. Their members can be different kinds of people, or the same kinds of people can fare differently. Both happen at once almost always, and the crude numbers do not tell them apart. Social epidemiologists meet the question in comparisons of countries, districts and social groups. They meet it even more often when they look at change over time, because societies change their composition: people grow older, more of them go to university, fewer work in factories.

The Nordic countries are an example. Linda Enroth and colleagues (2022) studied how long people live after their 65th birthday. [Between 2001–2005 and 2011–2015, life expectancy at the age of 65 rose in Denmark, Finland, Norway and Sweden, in all educational groups.]{C1} During the same years, people with little schooling became fewer among older people, and people with much schooling live longer. How much of the progress is a new mix of people? [In most groups, the change in education made up 10 to 20 per cent of the gain, and 30 per cent or more among women in Norway and Sweden.]{C2} The rest came from falling mortality within the educational groups. The authors split years of life, and for this they used a relative of the method of this primer that works on life tables.

The two answers lead to different actions. A gap that goes along with the composition asks for a look at schools, jobs or migration. A gap at the same composition asks what happens to people of the same kind.

You will learn to split a difference between two rates into these two parts by hand and in R, to choose the weights and the categories, and to word the result without claiming a cause. [The method carries the name of Evelyn Kitagawa, who published it in 1955.]{C3} It continues where [age standardisation](primer:age-standardisation) ends.

## The idea in one picture {#idea}

:::skip
Skip this section if you can explain with a figure why a difference between two rates has a part from the composition and a part from the rates.
:::

The rate of a city lies somewhere between the rates of its two groups. Where exactly depends on their sizes. The picture draws one line for each city. At the left end, nobody has a low education, and the city has the rate of the highly educated. At the right end, everybody has. The city itself is a point on its line.

![Two nearly parallel rising lines. The horizontal axis is the share of adults with low education, the vertical one the share in poor health. North runs from 15 to 40 per cent, South from 14 to 38. North is a point at 60 per cent low education and 30 per cent poor health, South at 25 and 20. A dashed line runs in the middle between both. From 25 to 60 per cent on the dashed line, poor health rises by 8.6 points: this is the composition part. The distance between the two lines at the average share is 1.4 points: this is the rate part.](figures/lines.svg)

The way from South to North has two pieces. One leads **along** the lines: North has more adults with low education. The other leads **from one line to the other**: at the same education, North has slightly more poor health. The first piece is the composition part, the second one the rate part.

The dashed line in the middle is the average of both lines. Follow it from the share of South (25 per cent) to the share of North (60): it rises by 8.6 points. The dotted line marks the height at which this way begins, and the thick bar shows the rise. The remaining 1.4 points are the distance between the two lines at the average share.

The lines are close to each other, and the points lie far apart. So the composition part must be the larger one.

## The calculation {#steps}

:::skip
Skip this section if you can calculate both parts for two groups by hand, with the averages of both populations as weights.
:::

[Kitagawa's formula gives each part a neutral weight: the average of both populations.]{C4}

- **Composition part:** for each group, multiply the difference between the shares by the average rate, and add up.
- **Rate part:** for each group, multiply the difference between the rates by the average share, and add up.

| Group | Share N − S | Average rate | Product | Rate N − S | Average share | Product |
| :-- | --: | --: | --: | --: | --: | --: |
| Low education | +0.35 | 39.0 | +13.65 | +2 | 0.425 | +0.85 |
| High education | −0.35 | 14.5 | −5.08 | +1 | 0.575 | +0.58 |
| Sum | | | **+8.6** | | | **+1.4** |

Together, they give 10.0 points, the whole difference. This always works out: nothing is lost, and nothing is left over.

You know the rate part already. Give both cities the same composition, 42.5 per cent with low and 57.5 per cent with high education, and compare: 25.6 against 24.2 per cent, a difference of 1.4 points. [The rate part is the difference between two directly standardised rates, with the average composition as the standard.]{C5}

:::formal In general
For groups $k = 1, \dots, K$ with shares $s$ and rates $r$ in the populations A and B, the rates of all people are $R_A = \sum_k s_{Ak} r_{Ak}$ and $R_B = \sum_k s_{Bk} r_{Bk}$. Then

$$R_A - R_B = \underbrace{\sum_k (s_{Ak} - s_{Bk})\,\frac{r_{Ak} + r_{Bk}}{2}}_{\text{composition}} + \underbrace{\sum_k (r_{Ak} - r_{Bk})\,\frac{s_{Ak} + s_{Bk}}{2}}_{\text{rates}}$$

Multiply out, and everything but $s_{Ak} r_{Ak} - s_{Bk} r_{Bk}$ cancels. The method needs only the shares and the rates of the groups, and no data on single people.
:::

:::check
In 2010, 50 per cent of the workers of a company had heavy jobs, in 2020 only 30 per cent. Back pain fell from 60 to 50 per cent in heavy jobs and from 20 to 15 per cent in light ones. By how many points did back pain fall in the company, and how many of them go along with the change of the jobs?
+++
2010: 0.5 × 60 + 0.5 × 20 = 40 per cent. 2020: 0.3 × 50 + 0.7 × 15 = 25.5 per cent, so 14.5 points less. Composition: −0.2 × 55 + 0.2 × 17.5 = −7.5 points. Rates: −10 × 0.4 − 5 × 0.6 = −7.0 points. About half of the decline goes along with fewer heavy jobs.
:::

## When the parts pull in opposite directions {#signs}

:::skip
Skip this section if you can interpret a composition part of 9.2 and a rate part of −1.8 points.
:::

The two parts can have different signs. The primer on [age standardisation](primer:age-standardisation) compares two towns. In the seaside town, 14.2 of 1,000 residents die each year, in the university town 6.8. Of the residents by the sea, 30 per cent are 65 or older, against 10 per cent in the university town. The death rates by the sea are lower at each age: 1 against 2 per 1,000 under 65, and 45 against 50 from 65 on. The difference of 7.4 deaths splits into

- composition: +9.2, which go along with the older residents (0.20 × 47.5 − 0.20 × 1.5),
- rates: −1.8, which remain at the same age (−5 × 0.20 − 1 × 0.80).

A statement such as "the ages make up 124 per cent of the difference" is correct and confuses everybody. If the signs differ, give the parts in points and leave out the percentages.

A difference close to zero can hide two large parts as well. One city may have more people from groups with much illness, and at the same time less illness within each group. Both can meet at the same rate. "There is no gap" is then the beginning of the analysis.

:::check
A report compares obesity in two districts: 24 per cent in the first and 20 per cent in the second. It says: "Education explains 150 per cent of the gap." Translate this into points, and write a sentence that readers understand.
+++
150 per cent of 4 points are 6, so the rate part has to be −2. "In the first district, obesity is 4 points more frequent. Its residents have less schooling, and this goes along with 6 points more. At the same level of education, obesity is 2 points less frequent there."
:::

## The choice of the weights {#weights}

:::skip
Skip this section if you can say why other weights give other parts, when the difference is small, and what a third part called interaction means.
:::

Why the average, and not the rates of one city? In the picture, you could walk along the line of North or along that of South. If the lines are parallel, both ways give the same. If one is steeper, they do not.

:::example Two regions with different gradients
In region A, 60 per cent have a low education, in region B 40 per cent. Poor health is at 50 and 10 per cent in A, and at 30 and 10 per cent in B, with low and high education. The regions have 34 and 18 per cent, a difference of 16 points.

- With the rates of A: composition 0.2 × (50 − 10) = 8, rates 0.4 × 20 = 8.
- With the rates of B: composition 0.2 × (30 − 10) = 4, rates 0.6 × 20 = 12.
- With the average: composition 6, rates 10.

The low group is the only one whose rates differ, by 20 points. In the first version, it counts with the share of B (0.4), in the second one with that of A (0.6). Whoever takes the rates of one side for the composition has to take the shares of the other side for the rates. Otherwise, the parts do not add up to 16.
:::

The 4 points between the versions belong to both sides at once: A has more people with low education, **and** low education goes along with more poor health there. [Kitagawa also describes a version with a third part for them, called interaction. Her version with averages divides them equally between both parts.]{C4}

No version is the true one. The average treats both populations alike, and this suits most comparisons. If your question has a direction, such as "What if A had the composition of B?", take the rates of A. If the versions lead to different conclusions, show both.

:::check
With the rates of B as weights, the composition part is 4 points, with the rates of A it is 8 points. Which question does each of the two numbers answer?
+++
The 4 points use the rates of B: by how much would poor health rise in region B if it had the composition of A? The 8 points use the rates of A: by how much would it fall in region A if it had the composition of B? In both questions, everybody keeps the rate of their own region. This is an assumption, and the calculation cannot test it.
:::

## The choice of the categories {#categories}

:::skip
Skip this section if you can say what finer groups do to the rate part, and why the row of a single group should not be read alone.
:::

The weights are one choice, the groups are the other. This one often weighs more, because it fixes what the word composition stands for.

- **The groups decide what composition means.** With education, the composition part covers education alone. Age, income and everything else end up in the rate part, as far as they do not go along with education. Another variable gives another split.
- **Fine groups are safer than coarse ones.** If "low education" joins people without any certificate and people with a vocational certificate, a different mix within the group is counted as a difference of rates.
- **Do not read the composition row of a single group.** In the table above, low education has +13.65 and high education −5.08. These numbers rise with the level of poor health in both cities. Subtract 10 points from all rates, and both rows change, but their sum stays at 8.6, because the differences of the shares add up to zero. So only the sum has a clear meaning.
- **Several variables at once** are possible with groups that combine them, such as age and education, as long as each group has enough people. With many variables, regression takes over: this is the [Oaxaca-Blinder decomposition](primer:oaxaca-blinder-decomposition). [For a yes/no outcome and groups as the only variables, both methods give the same result, if they use the same weights.]{C6}

## What the parts say, and what they do not {#meaning}

:::skip
Skip this section if you can word a composition part of 8.6 points without the words "because of" and "explained".
:::

A decomposition is arithmetic. It says what the difference would be if one side were equal and the other stayed as it is. It does not say that anybody could make this side equal, and that the other side would then really stay.

- "8.6 of the 10 points go along with the different education of the residents" is correct.
- "Low education causes 8.6 points" claims more than the numbers show. Education and health share causes, such as childhood and income.
- "If North had the schools of South, poor health would fall by 8.6 points" is a forecast. It assumes that people with more education would have the same rates as those who have it today.
- "The remaining 1.4 points come from worse care" gives a name to a remainder. The rate part collects everything that the categories leave out.

:::check
A newspaper writes: "The number of smokers fell by 10 points. 3 points are the success of our schools, 7 the success of the tobacco tax." The decomposition used education as the only variable. Correct both halves of the sentence.
+++
"Of the 10 points, 3 go along with the higher education of the population, and 7 remain among people with the same education." Whether the schools or the tax stand behind these numbers is open. In the 7 points are the tax, bans, new generations, prices and everything else that changed within the groups.
:::

:::pitfall The word "explained"
Many articles call the composition part "explained" and the rate part "unexplained". Readers take this for a cause. Write "goes along with the composition" and "at the same composition".
:::

## How sure are the parts? {#uncertainty}

:::skip
Skip this section if you know why both parts need an interval, and how a bootstrap gives it.
:::

In a survey, shares and rates come from a sample, so both parts vary by chance. With another sample of 1,000 adults in each city, the composition part might be 7.9 or 9.2 points. An interval belongs to each part and to the whole difference, as in the primer on [absolute and relative inequality](primer:absolute-and-relative-inequality#intervals). The usual way is a bootstrap: draw new samples from the people, repeat the whole calculation, and take the range of the middle 95 per cent of the results. The practice does this step by step. It can show that a difference is uncertain while both of its parts are clear.

## In short {#summary}

| | Composition part | Rate part |
| :-- | :-- | :-- |
| Question | What if only the mix of people differed? | What if only the rates within the groups differed? |
| Calculation | difference of shares × average rate | difference of rates × average share |
| In the picture | along the lines | from one line to the other |
| Take care | depends on the categories | contains everything that the categories leave out |

A sentence for the mayor: "Poor health is 10 points more frequent in North than in South. About 8.6 of these points go along with the lower education of its residents, and 1.4 remain between residents with the same education. The analysis describes the gap. It does not show what causes it."
