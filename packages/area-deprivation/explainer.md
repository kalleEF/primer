[To reduce inequalities in health care, NHS England starts with the most deprived fifth of the population, found with an index of small areas.]{C35} A team offers check-ups to everyone who lives there. What share of all people with low incomes in England does it reach: a quarter, two fifths or four fifths? Make a guess.

## Why ask about the place? {#motivation}

[A household survey shows that people with low incomes in Germany die several years earlier than people with high incomes.]{C43} Differences like this are a central topic of public health, and whoever wants to reduce them has to see them first. This is harder than it sounds. [The survey contains about 4,200 deaths. The national data cover every death]{C57}, but they [say nothing about the income or education of the people who died.]{C48}

What such data often do contain is a place of residence. [If we know how deprived each place is, we can study social inequalities even so.]{C3} In this way, researchers found that [life expectancy in the most deprived districts of Germany is years shorter than in the least deprived ones.]{C40 C42}

How do we know how deprived a place is? A single number such as the unemployment rate is quickly found, but a region can have little unemployment and low wages at the same time. An index of area deprivation therefore brings several indicators together. [The English index has appeared in seven editions since 2000]{C71}, and [the German index GISD covers every year from 1998 to 2023.]{C16} Researchers work with them, and so do authorities, as the example of NHS England shows.

The result looks simple: one number for each place. Two things are hidden in it, the decisions that went into it and the mix of people who live there. You will now build such an index yourself, find out how many of the people with low incomes the team in England reaches, and choose an index for a study. The [slope index](primer:slope-and-relative-index-of-inequality) and the [concentration index](primer:concentration-index) can then sum up in one number how health changes from the least to the most deprived places.

## What an area index measures {#idea}

:::skip
Skip this section if you can name four jobs of an area index in a study, and say which of them need further data on the people.
:::

Before we build an index, we need to know what it is supposed to measure, because two words are easily mixed up. [People live in poverty if they lack the money to meet their needs. Deprivation is wider: needs stay unmet because resources of any kind are missing.]{C1} An area index turns this into a number for a place. [The place itself is not deprived. It is called deprived if a larger share of its residents is affected than elsewhere.]{C2}

The number has one of four jobs:

- **Stand-in (proxy) for people.** [Many health data contain neither income nor education. The index of the home area then makes social inequalities visible.]{C3}
- **Feature of the place (context).** Do people in deprived neighbourhoods sleep worse at the same personal income? This also needs data on the people, and an index for the right area: the neighbourhood for noise, a whole district for access to a hospital. [In German studies, regional deprivation mostly remained linked with health among people of the same social position.]{C30}
- **Signpost to the highest need.** This also needs the number of people concerned, which no score contains.
- **Covariate.** A study of something else, such as noise, adds the index to its model. The model then compares areas with a similar social position, so that social differences do not distort the result (confounding). Differences between people in one area remain.

## Building an index step by step {#building}

:::skip
Skip this section if you can choose indicators for an index, turn three of them into a score from 0 to 1 with one turned round, and say when z-scores or ranks fit better.
:::

How do several indicators become one number? Take five invented districts. Which of them is the most deprived? The three indicators disagree:

| District | Unemployed, % | No school certificate, % | Income, € per month |
| :-- | --: | --: | --: |
| Port city | 12 | 10 | 1,700 |
| Big city | 8 | 6 | 2,200 |
| Rural district | 4 | 12 | 1,600 |
| Small town | 6 | 5 | 2,100 |
| Suburb | 2 | 2 | 2,600 |

1. **Choose indicators** that measure a lack of resources. [Allik and colleagues advise leaving out features of groups that are often deprived, such as single parents, because they are not deprivation as such.]{C5} [The data should be current, reliable and collected in the same way for all areas.]{C84} A value should also mean the same everywhere. Vocational training fails this test: [in eastern Germany, for historical reasons, few employees lack it]{C51}, so a low value there says little about deprivation.
2. **Align the direction.** Much unemployment means more deprivation, a high income less. So income is turned round.
3. **Put the indicators on one scale.** Percentages and euros cannot be added. Here, each runs from 0 for the least to 1 for the most deprived district (min-max).
4. **Weight and add.** Each counts one third. With many indicators, this happens in two rounds: first within groups such as education (domains), then across the groups.

:::example The score of the big city
1. Unemployment runs from 2 to 12 per cent. With 8 per cent, the big city has covered (8 − 2) / (12 − 2) = 0.6 of the way.
2. No certificate: (6 − 2) / (12 − 2) = 0.4.
3. Income, turned round: (2,600 − 2,200) / (2,600 − 1,600) = 0.4.
4. Score: (0.6 + 0.4 + 0.4) / 3 = 0.467.
:::

:::check
Calculate the score of the rural district. Is it more deprived than the big city?
+++
Unemployment: (4 − 2) / 10 = 0.2. No certificate: (12 − 2) / 10 = 1. Income: (2,600 − 1,600) / 1,000 = 1. The score is 2.2 / 3 = 0.733.

Yes, despite its low unemployment. The port city comes first with 0.900, high in all three.
:::

For step 3, three scales are common:

| Scale | The 8 per cent of the big city | Weak point | Fits when |
| :-- | :-- | :-- | :-- |
| z‑score | 0.42: distance from the mean in standard deviations, (8 − 6.4) / 3.85 | [extreme values have more influence]{C6} | distances matter and no single value dominates |
| 0 to 1 | 0.6: as in the example | [the lowest and the highest value set the scale]{C7} | readers need fixed ends |
| Rank | second highest of five | [distances are lost]{C8} | only the order matters |

For an extreme value, take logarithms first, cap it (replace it by an upper limit), or use ranks.

## Weights are decisions {#weights}

:::skip
Skip this section if you can name three ways to weight the indicators of an index, and say why none of them is neutral.
:::

With three indicators, each can simply count one third, as in the five districts above. This looks like a neutral choice, and it is a decision like any other. [Weights are value judgements, whichever method produces them, and equal weights are weights too.]{C9} Indices group their indicators into domains. Three ways of weighting are common:

- **Equal weights for all indicators.** [A domain with many indicators then counts more than one with few.]{C37}
- **Weights from theory.** [The weights of the English domains go back to the literature on poverty and to how reliable the indicators are.]{C55}
- **Weights from the data.** [A principal component analysis looks for the weighted sum of the indicators that differs most between the areas.]{C56} [It gives large weights to indicators that move together. The weights show overlap and do not measure importance.]{C10} [They also differ between years and places.]{C11} The German index GISD uses them within its domains.

:::check
An index contains household income, debts, income tax, unemployment and school certificates. Each counts one fifth. How much does money count, and what could you do about it?
+++
Three of five indicators describe money, so money counts 60 per cent. Combine these three first, then weight money, work and education equally. A principal component analysis would not help: the three move together, so it gives them large weights.
:::

[When domains are added up, a deficit in one can be made up by a surplus in another.]{C12} [The English index limits this. It ranks the areas within each domain and stretches the deprived end: a step between two very deprived areas counts more than the same step elsewhere. So strong deprivation in one domain outweighs low deprivation in another.]{C13}

:::formal Principal component and exponential transformation (optional, 5 minutes)
**Principal component.** [Take the standardised indicators $z_1, \dots, z_p$. The first component is the weighted sum $a_1 z_1 + \dots + a_p z_p$ with the largest variance, if the squared weights add up to 1.]{C56} The variance of the sum is $1 + 2\sum_{j<k} a_j a_k r_{jk}$, where $r_{jk}$ is the correlation between two indicators. It becomes large only if indicators with high correlations have large weights. An indicator that correlates with no other gets a weight near zero, even if it matters to people.

**Exponential transformation.** [In the English index, $R$ is the rank within a domain divided by the number of areas, with 1 for the most deprived. The value of the domain is]{C14}

$$X = -23\,\ln\bigl(1 - R\,(1 - e^{-100/23})\bigr)$$

For this formula, the ranks are counted from the least deprived area upwards, the reverse of the published ranks. $X$ runs from 0 to 100. An area in the middle ($R = 0.5$) gets 15.6 and only the most deprived tenth more than 50.

Compare two areas in two domains with equal weights. Area A is the most deprived in one domain and the least deprived in the other. Area B is in the middle of both. The average rank $R$ is 0.5 for both. The transformed values average 50 for A and 15.6 for B, so A counts as far more deprived. [The constant 23 was chosen for this: A still ends at about the 90th percentile.]{C14}

![A curve of the transformed value X against R. It rises slowly to 15.6 at R = 0.5 and steeply to 100 at R = 1. Area A has one point at each end, with the mean 50. Both points of area B lie in the middle at 15.6.](figures/stretch.svg)
:::

## Three indices in comparison {#indices}

:::skip
Skip this section if you can say which domains the two German indices and the English index contain, and at which end of its numbers each one is the most deprived.
:::

What do real indices look like? Here are three that you will meet in German and English studies. They differ in content, in the size of the areas, and in the direction of their numbers:

| | [GISD, German Index of Socioeconomic Deprivation]{C15 C16 C50 C53} | [GIMD, German Index of Multiple Deprivation]{C17 C53 C67} | [IMD 2025, Index of Multiple Deprivation, England]{C18 C53 C70 C71} |
| :-- | :-- | :-- | :-- |
| Domains and weights | education, employment, income: one third each | income, employment: 25% each; education, public revenue: 15% each; social capital (ties and participation, such as political engagement): 10%; environment, security: 5% each | income, employment: 22.5% each; education, health: 13.5% each; crime, housing and services, living environment: 9.3% each |
| Smallest area | municipality (Gemeinde) | municipality | neighbourhood of about 1,500 residents (Lower layer Super Output Area, LSOA) |
| Years and access | every year from 1998 to 2023, open data | editions such as 2010 and 2015, on request from the authors | release 2025: income of March 2024, employment of 2022/23; open data |
| Most deprived | score 1, fifth 5 | fifth 5 | highest score, rank 1, tenth (decile) 1 |

:::check
You have two lists of places: fifth 1 of the GISD and tenth 1 of the IMD 2025. Which of them contains the most deprived places of its own country?
+++
The list of the IMD. [Its tenth 1 is the most deprived tenth in England, while fifth 1 of the GISD is the least deprived fifth in Germany.]{C53} So write the direction into the label of every table and figure.
:::

:::formal How the GISD is built (optional, 2 minutes)
1. **Nine indicators.** [Education: employees with a university degree, employees without vocational training, school leavers without a certificate. Employment: unemployed people, employees with German social insurance, gross earnings at the place of work. Income: income tax, household income, debtors.]{C58}
2. **Adjustments.** [Values in euros are corrected for inflation and enter as logarithms. Differences in prices between regions remain.]{C59} [Few employees in the east lack vocational training, for historical reasons, so the mean difference to the west is added there.]{C51}
3. **Weights within a domain.** [They come from a principal component analysis of all municipalities over 20 years. One set of weights holds for all years of a release.]{C52}
4. **Domains.** [Each one is rescaled to 0 to 1 every year, and the three are added with equal weight.]{C15}
5. **Larger areas.** [For a district, the three domain scores of its municipalities are averaged, weighted by population, rescaled among the districts, and added.]{C16}
:::

:::formal How the English index is built (optional, 2 minutes)
1. **Indicators.** [Income and employment are shares: people who receive certain benefits, divided by all people at risk.]{C80} [Only the scores of these two domains can be compared by their size.]{C72} The other domains combine many kinds of indicators. [The health domain consists of premature deaths, health-related benefits, emergency admissions and mental health.]{C19}
2. **Small numbers.** [The value of a small area is moved towards the average of similar areas in the same local authority. The less reliable it is, the further it moves (shrinkage).]{C79}
3. **Domains.** [In three parts of the index, among them health and crime, a factor analysis, a relative of the principal component analysis, weights the indicators. Elsewhere, the indicators of a part count equally.]{C80}
4. **Ranks.** [The areas are ranked within each domain, and the deprived end is stretched, so the index separates the less deprived areas less well.]{C13}
5. **Index.** The transformed domains are added with the weights of the table. The sum is the score, and its order gives the ranks and the tenths.
:::

## Reading scores, ranks and fifths {#reading}

:::skip
Skip this section if you can say what the ranks 500 and 1,000 tell about two areas, why scores of two years or of two countries cannot be compared, and why a fifth of the areas can hold more than a fifth of the people.
:::

Published indices come as scores, ranks or fifths. Each of these numbers is easily taken for more than it says, above all when years or countries are compared.

**In one year.** A GISD score of 0.6 is not twice the deprivation of 0.3: 0 only marks the least deprived district. [Ranks tell which of two areas is more deprived and not by how much. Rank 1,000 is not half as deprived as rank 500.]{C20} A fifth of the areas need not be a fifth of the people: [the least deprived fifth of the German districts holds 24 per cent of the population.]{C66}

**Over time.** [The GISD is rescaled every year. A score shows the position between the least and the most deprived region of that year, so a lower score need not mean less deprivation.]{C22} [An English area, too, can improve and still move to a more deprived rank.]{C23} For a trend, look at the indicators themselves.

**Between countries.** [Indicators, years and sizes of areas differ, so scores and fifths of two countries cannot be compared directly.]{C24}

**As a ranking for other measures.** An area index sorts the places. The [slope index](primer:slope-and-relative-index-of-inequality) and the [concentration index](primer:concentration-index) sum up in one number how health changes along this order. Mind the direction: the GISD rises with deprivation, as does the ranking in the primer on the slope index. The concentration index starts with the worst off, so turn the score round for it (1 − score).

:::check
A German district had the GISD score 0.60 in 2012 and has 0.52 now. An English neighbourhood lies in tenth 1. What do these numbers say, and what do they leave open?
+++
The district has moved towards the least deprived end, although its problems may have grown. The neighbourhood belongs to the most deprived tenth in England. Which of the two is more deprived stays open: this needs one index for both countries.
:::

## From places to people {#people}

:::skip
Skip this section if you can calculate which share of all people in need lives in the most deprived fifth of the areas, explain the ecological fallacy, and say why the GISD shows no differences inside a large city.
:::

Back to the check-ups. [The English index counts people as income deprived if they depend on means-tested benefits, whether they are out of work or have low earnings.]{C38} Only people with a low income and little savings receive such benefits. [The figure shows their share in each fifth of the small areas, sorted by the whole index. Every fifth has about the same number of residents.]{C26}

![Five bars of the same length, one for each fifth of the small areas in England. Income deprived are 47.9 per cent of the residents in the most deprived fifth, 28.9 in the second, 18.5 in the third, 12.5 in the fourth and 7.3 per cent in the least deprived fifth.](figures/fifths.svg)

:::check
What share of all income deprived people lives in the most deprived fifth?
+++
The fifths have the same size, so the percentages can be added like numbers of people: 47.9 + 28.9 + 18.5 + 12.5 + 7.3 = 115.1. The most deprived fifth contributes 47.9 / 115.1 = 42 per cent.

The team reaches about two fifths of the people with low incomes, as far as benefits measure them. The other three fifths live elsewhere, and about half of those invited are not income deprived.
:::

[Deprived people and others live in every fifth, so the index is unsuitable for selecting individuals.]{C27} The mix also hides who is affected. Two invented districts of 100 adults:

| District | Low income | Smokers |
| :-- | --: | --: |
| A | 20 | 10 |
| B | 40 | 20 |

:::check
B has more low incomes and more smokers. Is it possible that nobody with a low income smokes?
+++
Yes. The 10 smokers in A can all be among the 80 adults without a low income, and the 20 in B among the other 60.
:::

[The ecological fallacy is to conclude that an association between areas must also exist among individuals.]{C28} It may exist, and data on areas cannot show it. [The people in a small area are more alike, and the coarser the areas, the more health inequalities are underestimated. Results change with the size of the areas and with their borders, the modifiable areal unit problem (MAUP).]{C29} [Within large cities, the GISD cannot tell neighbourhoods apart.]{C39} [Postcodes do not help: their values come from the municipality.]{C64}

:::pitfall The district becomes a personal income
A survey without incomes uses the GISD fifth of the home district. The paper says: "People with low incomes smoke more." Write what was measured: "people living in the most deprived fifth of districts".
:::

## Choosing an index {#choosing}

:::skip
Skip this section if you can choose between two indices and two sizes of areas for a study, justify the choice in a methods section, and say what to do if the index contains your outcome.
:::

Suppose you plan a study and need an index. Which one do you take, and for areas of which size? Four points decide:

1. **Level.** The job decides. A stand-in or a covariate needs the smallest areas. A feature of the place needs the area in which it works, such as the neighbourhood for noise. A signpost needs the level at which the decision is made. For a stand-in with the GISD, start with the municipality. The district (Kreis) is a defensible second choice, [because six of the nine indicators are known for districts only and all municipalities of a district share them]{C65}. [Still, one in four people gets another fifth if you take the fifth of the district in place of the fifth of the municipality. Part of the reason is that the cut-offs differ.]{C82}
2. **Content.** [The authors of the GISD prefer purely socioeconomic indicators for explaining health. Indices with more domains, they add, show the need for care better.]{C68}
3. **Time.** To explain an outcome, take data from before. To describe a gap, take the same years.
4. **Overlap.** Check whether the index contains the outcome. [If an index with a health domain explains health, causes and consequences are mixed.]{C31} Studies disagree on how much that matters, so show the result with and without it.

:::formal Does the health domain matter? Three studies (optional, 2 minutes)
- [In most cases, Mohammed and colleagues advise leaving out the domains that are related to the outcome.]{C32} [In Wales, the odds ratio for diabetes between the outer fifths was 1.93 with the full index and 1.88 without the health domain.]{C76}
- [In England, Adams and White found hardly any change in the inequalities of two health measures from the census. Their abstract still calls leaving it out probably the best practice.]{C85}
- [Bradford and colleagues call the risk negligible. In Scotland, results with and without the health domain were almost the same, and they expect the choice of the measure and the size of the areas to matter more.]{C33}

The direct test of an overlap is the same index without the domain: add the transformed scores of the others with their weights, then rank the areas. [For England, the research report describes how to calculate it]{C77}, [and so does the guidance for the Welsh index.]{C69} A single domain, such as income, changes the content of the index as well. Some ill health stays in both: [employment and income also count people who receive benefits because an illness keeps them from work.]{C78}
:::

:::example A choice and its justification
A team studies emergency admissions for heart failure in England in 2026. The hospital data contain no incomes. Its methods section:

"We gave patients the fifth of their neighbourhood (about 1,500 residents) in the income domain of the Index of Multiple Deprivation 2025, as a stand-in for the missing social position. We chose this domain because the full index contains emergency admissions, which are our outcome. Fifth 1 contains the most deprived fifth of all neighbourhoods. [Its data are from March 2024]{C70}, before the admissions. In a second analysis, we use the full index without its health domain. The results compare people by where they live. They do not show the effect of a person's own income."
:::

:::check
Two teams in Germany use data of 2019. One has a survey with personal incomes and asks whether the place matters for depression. The other asks where older people will need the most support. GISD or GIMD?
+++
Depression: the GIMD, if the team suspects one of its further domains behind the effect (public revenue, social capital in the sense of ties and participation, environment or security). Otherwise the GISD, which describes the social position of the place. The methods section says what about the place could matter.

Support: the GIMD can fit better, as point 2 says. For data of 2019, the team asks for an edition newer than 2015. With either index, it also needs the number of older people in each area, because no score contains it.
:::

## What a report needs {#summary}

Nobody can see from the number for a place how it was made and what it covers. A report therefore names:

1. The index with its release and year, the size of the areas, and its job in the study
2. The domains, the scale, the weights, and any overlap with the outcome
3. The direction, and whether a fifth means a fifth of the areas or of the people
4. Words that fit the data, such as "people living in deprived districts"
5. The gap with its confidence interval, and the distance that it covers: the outer fifths, or the ends of the score
6. The result with another index, domain or weighting
