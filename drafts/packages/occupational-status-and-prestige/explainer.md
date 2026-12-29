## The farmer, the clerk and the cleaner {#question}

Three people meet at a wedding: a farmer with a farm of his own, a clerk from an office, and a cleaner. Two well-known scales give a number to each of their occupations. Both run roughly from 5 to 90, and a higher number means a higher position.

| Occupation | First scale | Second scale |
| :-- | --: | --: |
| Farmer with crops and animals | 44 | 18 |
| Office clerk | 42 | 43 |
| Cleaner | 20 | 15 |

:::check
On one scale, the farmer stands beside the clerk. On the other, he stands beside the cleaner. Is one of the scales wrong? Make a guess what the two scales ask.
+++
Neither is wrong. They ask different questions. The first scale is one of prestige: it tells how people rate the standing of an occupation. The second one is a status score: it is made from the education and the income of the people who work in the occupation. Farmers are respected, and on average they have little schooling and a low income. This primer shows how both numbers are made, and what the choice means for a study on health.
:::

## Why give occupations a number? {#motivation}

The primer on [occupational class](primer:occupational-class) sorted jobs into groups. Their numbers were names without an order. Many questions need more. Does health improve step by step with the position? Is the gradient steeper today than twenty years ago? How can occupation enter an index together with education and income? For all of this, each occupation has to stand on a scale.

In Germany, you have probably met such a scale without noticing it. [The index of socioeconomic status in the health surveys of the Robert Koch Institute adds up points for education, income and occupation. For the occupation, it uses the International Socio-Economic Index of occupational status, ISEI for short.]{C1}

Gunnel Hensing and colleagues (2025) used the other kind of scale. They sorted 2.6 million employed people in Sweden by the prestige of their occupations. [Of those with very high prestige, 12.5 per cent were on sick leave for more than two weeks at least once in the next three years. Down the five groups, the share rose to 30.3 per cent.]{C2} The gradient is impressive. But what does it show? The cleaner at the lower end is respected less than the engineer at the upper end. She also has less schooling, less money and another working day.

So a scale needs a second look before anybody interprets it. What went into the number? Where do the scales disagree? And what is already inside when a model adjusts for education and income? These are the questions of this primer.

## Two questions about an occupation {#idea}

:::skip
Skip this section if you can say how SIOPS and ISEI are made, and why farmers stand at different places on them.
:::

**Prestige** asks what others think. [In surveys in more than 60 countries, people rated the standing of occupations. The averages form the Standard International Occupational Prestige Scale, SIOPS.]{C3} You would expect a judge and a cleaner to be rated differently in India and in Sweden. [In fact, the ratings differ little between societies and over time. The discovery is known as the Treiman constant, after Donald Treiman.]{C4} The method also has its critics. [People differ in their ratings, and many rate their own occupation higher than others do.]{C4}

**A status score** asks what people in the occupation have. [ISEI combines the education and the income of the people who work in it. The version for the job codes of ISCO-08 rests on data on 198,500 men and women. It runs from 11, for farmers who grow food for themselves, to 89, for judges.]{C5}

A third idea looks at the company that people keep. [The CAMSIS scales are made from friendships and marriages: occupations stand close to each other if their members often marry each other or are friends.]{C6} It is used less often in health research, and this primer mentions it only here.

Both main scales use the same job codes as the classes. You look up the number of an occupation in a list. Everybody with this occupation gets it, whatever their own schooling or income may be. [Across 127 occupations, the two lists go together closely, with a correlation of 0.89.]{C7} The figure shows them. Each dot is an occupation, with its prestige from left to right and its status score from bottom to top.

![A cloud of dots that rises from lower left to upper right. Cleaners stand at the lower left, medical doctors at the upper right. Lorry drivers, office clerks and nurses lie in the cloud between them. Farmers lie far below it: their prestige is in the middle, their status score close to the bottom. Software developers lie above the cloud.](figures/scales.svg)

Farmers lie far below the cloud. Software developers lie above it: their pay and schooling are higher than the respect for their occupation would suggest.

:::check
A town compares two groups of 200 people each: farmers and drivers of heavy lorries. SIOPS gives 44 and 33 points, ISEI 18 and 26. Which group has the higher position?
+++
It depends on the question. In the eyes of others, farmers stand higher. By education and income, lorry drivers do. A report has to say which of the two it means, and it should not write "higher social position" without this information.
:::

## How a status score is made {#recipe}

:::skip
Skip this section if you could make a simple status score for four occupations from their average education and income.
:::

The word index sounds like a machine that nobody can look into. You can build a simple one yourself. Take four occupations with the average schooling and the average monthly pay of the people in them. The numbers are invented.

| | Schooling, years | Pay, euros | Schooling, 0 to 100 | Pay, 0 to 100 | Score |
| :-- | --: | --: | --: | --: | --: |
| Cleaner | 9 | 1,500 | 0 | 0 | 0 |
| Farmer | 10 | 1,600 | 10 | 2 | 6 |
| Developer | 15 | 5,000 | 60 | 64 | 62 |
| Doctor | 19 | 7,000 | 100 | 100 | 100 |

1. Bring both columns to the same scale. Here, the lowest value becomes 0 and the highest 100: for the developer's schooling, (15 − 9) ÷ (19 − 9) = 60 per cent of the way.
2. Take the average of both numbers. This is the score.

The second step hides a decision: why should schooling and pay count the same? With other weights, some occupations change places. ISEI uses the data to find the weights. It starts from a simple idea: people turn schooling into income, and the occupation is the way in which they do it. [The scores are chosen so that as much as possible of the link between schooling and income runs by way of the occupation, and as little as possible past it. Age is taken into account.]{C8}

A status score therefore belongs to the data from which it was made. [The first ISEI rested on men with full-time jobs in 16 countries.]{C9} In occupations with many women, their pay and schooling played no role. The version for ISCO-08 includes women.

:::pitfall Two lists with the same name
There are two published lists of ISEI for ISCO-08, both from Harry Ganzeboom. [One has decimals and runs from 11.01 to 88.96. It is the one in the PISA studies. The other has whole numbers from 10 to 89.]{C10} They agree in most cases, but not in all: [nurses and midwives have 68.7 points in the first list and 54 in the second.]{C10} Name the list in your report. This primer uses the one with decimals.
:::

:::check
In the table above, use schooling alone as the score. Which occupations change their place on the scale, and does the order change?
+++
The scores become 0, 10, 60 and 100. The farmer rises from 6 to 10 and the developer falls from 62 to 60. The order stays. With a nurse in the table (16 years, 2,900 euros), it would change: by schooling alone, she stands at 70 and above the developer, and by the average of both at 48 and below him.
:::

## Calculating with a score {#use}

:::skip
Skip this section if you know what "per standard deviation of ISEI" means and when it is better than "per point".
:::

With a scale, a gradient becomes one number: how much does poor health change per point? For most people, one point of ISEI says nothing. Two units are more useful.

- **Per 10 points** is easy to picture: a cook (25 points) stands 10 points above a cleaner (15).
- **Per standard deviation** makes scales comparable. SIOPS spreads less than ISEI. [In Poland, the standard deviation was 13 points for SIOPS and 21 for ISEI.]{C11} Ten points of SIOPS are therefore a larger step than ten points of ISEI. Dividing by the standard deviation puts both on an equal footing.

Suppose that poor health falls by 0.09 percentage points with each point of ISEI. With a standard deviation of 21 points, this is 0.09 × 21 = 1.9 points of poor health per standard deviation.

:::formal In general
With the weighted mean $\bar x$ and the standard deviation $s$ of a scale, the standardised value is $z = (x - \bar x)/s$. If the regression on $x$ has the slope $b$, the one on $z$ has the slope $b \cdot s$. The standard deviation comes from the people in the study, so a slope per standard deviation also depends on how different their occupations are.
:::

A single number assumes a straight line. Look at groups first, for example five equal ones, and see whether the steps are similar. The [slope index of inequality](primer:slope-and-relative-index-of-inequality) and the [concentration index](primer:concentration-index) go one step further. They use the rank of people on the scale, and the scale only has to give the right order.

The questions from the primer on classes come back. People without work get the score of their last job. [For children, the German health survey takes the higher score of both parents.]{C12} And the score belongs to a version of the job codes: ISCO-88 and ISCO-08 have lists of their own.

:::check
Study A reports 1.0 percentage points less poor health per 10 points of ISEI (standard deviation 21), study B 1.5 points less per 10 points of SIOPS (standard deviation 13). In which study is the gradient steeper?
+++
Per standard deviation, A finds 1.0 × 2.1 = 2.1 and B 1.5 × 1.3 = 1.95. The two are nearly the same. Per 10 points, B looked much steeper, because 10 points of SIOPS are a larger step through the population.
:::

## Where the scales disagree {#disagree}

:::skip
Skip this section if you can say which occupations make the result depend on the scale.
:::

Since both scales go together so closely, the choice often changes little. [Reviews of such measures find the same: they correlate highly, whatever theory they come from.]{C13} But an average can hide a group. If one occupation stands at very different places on the two scales, everything that is said about this group depends on the choice.

Farmers are the clearest case. With ISEI, they stand near the bottom of the population, with SIOPS in the upper middle. Whoever reads "the lowest fifth by occupational status" thinks of cleaners and labourers. In a country with many farms, this fifth is also full of farmers.

Place on the scale also decides how much weight a group has. A group in the middle hardly moves a straight line, however healthy or ill it is. A group at the end pulls it. So the health of farmers counts a lot in a gradient by ISEI and little in one by SIOPS. The toy example lets you try this.

How should you choose, then?

- **Follow the question.** For respect and recognition at work, take prestige. For resources that come with an occupation, take a status score.
- **Use an existing scale and name its source.** [A review by Roxanne Connelly and colleagues (2016) advises against scales of one's own and against changes that nobody can repeat.]{C14}
- **Repeat the analysis with a second scale,** and report it in the appendix. [The same review recommends this.]{C14}

## What is already inside {#inside}

:::skip
Skip this section if you can explain why a gradient by ISEI shrinks when a model adjusts for education, and why this is no proof of anything.
:::

A status score contains education and income. Prestige goes along with both. What happens if a study puts the scale and the person's education and income into one model?

Chioma Nwaru and colleagues (2021) did this step by step for about 97,000 employed people in Sweden. [People in occupations with low prestige had 2.35 times as many days of sick leave as people with high prestige, after taking age, sex, marital status and earlier sick leave into account. With education and income in the model, the factor was 1.44, and with occupational class 1.01.]{C15}

Is the difference by prestige therefore an illusion? No. The three numbers answer three questions:

- **2.35:** how much do people at both ends of the scale differ? This describes the inequality.
- **1.44:** how much do they differ if they have the same education and the same income? Such people are rare. Most doctors studied, and most cleaners did not.
- **1.01:** how much do they differ if they also belong to the same class? Now manual workers with low prestige are compared with manual workers with high prestige, and there are few of the latter.

Each step removes a part of what makes an occupation high or low. The last number says little about whether respect matters for health, because too little of the comparison is left. It says nothing about how large the inequality is.

:::check
An article reports: "After adjustment for education, ISEI was no longer associated with obesity. Occupational status is therefore irrelevant for obesity." What do you object?
+++
ISEI is made from the education and the income in each occupation, so it goes along with a person's own education. Adjusting for education takes out a large part of what the score measures. The result compares people with the same schooling in occupations of different status. The remaining difference can be small, even if obesity differs greatly between occupations with low and with high status. For the size of the inequality, the first model counts. The word "irrelevant" would need a causal question and a design for it.
:::

## In short {#summary}

| | Prestige (SIOPS) | Status score (ISEI) |
| :-- | :-- | :-- |
| Asks | how do others rate the occupation? | which education and income do its people have? |
| Made from | ratings in surveys in many countries | data on schooling, income and age |
| Range | 5 to 78 | 11 to 89 |
| Farmers | in the middle | near the bottom |
| Fits | questions on respect and recognition | questions on resources, indices |

A sentence for a report: "Occupational status was measured with ISEI-08 (Ganzeboom 2010, list with decimals), assigned by three-digit ISCO-08 codes of the present or last job. Poor health was 1.9 percentage points less frequent per standard deviation (21 points). With SIOPS in place of ISEI, the result was nearly the same. Farmers are the exception, and are shown separately."
