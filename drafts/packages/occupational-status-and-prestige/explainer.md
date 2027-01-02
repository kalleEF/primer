## The farmer, the clerk and the cleaner {#question}

Three people meet at a wedding: a farmer with a farm of his own, a clerk from an office, and a cleaner. Two well-known scales give a number to each of their occupations. [The first one ends at 78, the second one at 89, and a higher number means a higher position.]{C26}

| Occupation | First scale | Second scale |
| :-- | --: | --: |
| Farmer with crops and animals | 44 | 18 |
| Office clerk | 42 | 43 |
| Cleaner | 20 | 15 |

:::check
On one scale, farmers stand beside clerks. On the other, they stand beside cleaners. Is one of the scales wrong? Guess what the two scales ask.
+++
Neither is wrong. They ask different questions. The first scale is one of prestige: it tells how people rate the standing of an occupation. The second one is a status score: it is made from the education and the income of the people who work in the occupation. Farmers are respected, and in the data behind the second scale, they have little schooling and a low income on average. This primer shows how both numbers are made, and what the choice means for a study on health.
:::

## Why give occupations a number? {#motivation}

The primer on [occupational class](primer:occupational-class) sorted jobs into groups. Their numbers were names without an order. Many questions need more. Does health improve step by step with the position? Is the gradient steeper today than twenty years ago? How can occupation enter an index together with education and income? For all of this, each occupation has to stand on a scale.

In Germany, you have probably met such a scale without noticing it. The health surveys of the Robert Koch Institute use an [index of socioeconomic status](primer:indices-of-socioeconomic-status). [It adds up points for education, income and occupation. For the occupation, it uses the International Socio-Economic Index of occupational status, ISEI for short.]{C1}

Gunnel Hensing and colleagues (2025) used the other kind of scale. They sorted 2.6 million employed people in Sweden by the prestige of their occupations. [Of those with very high prestige, 12.5 per cent were on sick leave for more than two weeks at least once in the next three years. Down the five groups, the share rose to 30.3 per cent.]{C2} These are plain shares, without regard to age or sex. The gradient is steep. The authors ask whether it goes along with the standing of the work itself: who is respected little may feel it. But what does the number show? Cleaners and porters stand at the lower end, lawyers and physicians at the upper one. They differ in the respect for their work. They also differ in schooling, in money and in the strain of a working day.

So a scale needs a second look before anybody interprets it. What went into the number? Where do the scales disagree? And what is already inside when a model adjusts for education and income? These are the questions of this primer.

## Two questions about an occupation {#idea}

:::skip
Skip this section if you can say how SIOPS and ISEI are made, and why farmers stand at different places on them.
:::

At the wedding, two scales gave two answers for the same farmer. [An occupation stands for several things at once: respect, working conditions, hazards and income.]{C28} No single number can hold all of them. So each scale picks one side, and the two best-known ones pick different sides.

**Prestige** asks what others think. [In surveys in about 60 countries, people rated the standing of occupations. The averages form the Standard International Occupational Prestige Scale, SIOPS.]{C3} You might expect that every society has a ranking of its own. [In fact, the ratings differ little between societies and over time. This finding is called the Treiman constant, after Donald Treiman, whose work of 1977 stands behind the scale.]{C4} The method also has its critics. [People differ in their ratings, and many rate their own occupation higher than others do.]{C4}

**A status score** asks what people in the occupation have. [ISEI combines the education and the income of the people who work in it. The version for the job codes of ISCO-08 rests on data on 198,500 men and women. It runs from 11, for farmers who grow food for themselves, to 89, for judges.]{C5} [For this version, the income is the one of the whole household.]{C30}

A third idea looks at whom people marry and have as friends. [The CAMSIS scales put occupations close to each other if their members often marry each other or are friends.]{C6} This primer mentions it only here.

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
Skip this section if you could make a simple status score for four occupations from their average education and income. You should also know why two lists of ISEI-08 must not be mixed.
:::

The status score needs no survey about respect. You can build a simple one yourself. Take five occupations with the average schooling and the average monthly pay of the people in them. The numbers are invented.

| | Schooling, years | Pay, euros | Schooling, 0 to 100 | Pay, 0 to 100 | Score |
| :-- | --: | --: | --: | --: | --: |
| Waiter | 10 | 1,800 | 0 | 0 | 0 |
| Electrician | 12 | 3,300 | 25 | 25 | 25 |
| Social worker | 16 | 3,300 | 75 | 25 | 50 |
| Sales manager | 14 | 5,400 | 50 | 60 | 55 |
| Judge | 18 | 7,800 | 100 | 100 | 100 |

1. Bring both columns to the same scale. Here, the lowest value becomes 0 and the highest 100. For the pay of the sales manager, this is (5,400 − 1,800) ÷ (7,800 − 1,800) = 60 per cent of the way.
2. Take the average of both numbers. This is the score: (50 + 60) ÷ 2 = 55.

The second step hides a decision: why should schooling and pay count the same? ISEI leaves this decision to the data. It starts from a simple idea: people turn schooling into income, and the occupation is the way in which they do it. [The scores are chosen so that as much as possible of the link between schooling and income runs by way of the occupation, and as little as possible past it. Age is taken into account.]{C8}

A status score therefore belongs to the data from which it was made. [The first ISEI rested on data from 1968 to 1982, on 73,901 men in 16 countries who worked at least 30 hours a week.]{C9} The pay and the schooling of women were left out, also for occupations in which most people are women. The version for ISCO-08 includes women.

:::pitfall Two lists with the same name
There are two published lists of ISEI for ISCO-08, both from Harry Ganzeboom. [One has decimals and runs from 11.01 to 88.96. It is the one in the PISA studies. The other has whole numbers from 10 to 89.]{C10} [They put the occupations into nearly the same order, with a correlation of 0.96. But the points differ, for about half of 127 occupations by more than 5. Nurses and midwives have 68.7 points in the first list and 54 in the second, drivers of heavy lorries 25.7 and 36.]{C10} So never mix the two lists, and name the one that you use. This primer uses the one with decimals.
:::

:::check
In the table above, use schooling alone as the score. Which occupations move, and does the order change?
+++
The scores become 0, 25, 75, 50 and 100. Social workers rise from 50 to 75, and sales managers fall from 55 to 50. So the order changes: social workers now stand above sales managers. Nobody has changed the job. Only the recipe is another one.
:::

## Calculating with a score {#use}

:::skip
Skip this section if you can turn 1.5 percentage points per 10 points of SIOPS into a gradient per standard deviation. You should also know why the difference between two gradients needs an interval of its own.
:::

With a scale, a gradient becomes one number: how much does poor health change per point of the scale? For most people, one point of ISEI says nothing. Two units are more useful.

- **Per 10 points** is easy to picture: a cook (25 points) stands 10 points above a cleaner (15).
- **Per standard deviation** makes scales comparable. SIOPS spreads less than ISEI. [In the Polish survey of the practice, the standard deviation is 13 points for SIOPS and 21 for ISEI.]{C11} Ten points of SIOPS are therefore a larger step than ten points of ISEI. With the standard deviation as the unit, both stand on an equal footing.

To change the unit, multiply the gradient. Suppose that poor health falls by 0.09 percentage points with each point of ISEI. One standard deviation is 21 such points, so this makes 0.09 × 21 = 1.9 percentage points per standard deviation.

:::formal In general
With the weighted mean $\bar x$ and the standard deviation $s$ of a scale, the standardised value is $z = (x - \bar x)/s$. If the regression on $x$ has the slope $b$, the one on $z$ has the slope $b \cdot s$. The standard deviation comes from the people in the study, so a slope per standard deviation also depends on how different their occupations are.
:::

Older people have other jobs than younger ones and more illness. So a gradient compares people of the same age and sex, in a regression or with [standardised numbers](primer:age-standardisation). And a gradient from a survey needs an interval. If you compare two scales, calculate the interval of the difference between both gradients. Both scales describe the same people, so both gradients move together from sample to sample, and two separate intervals say little. The practice shows how to do this.

A single number assumes a straight line. Look at groups first, for example five equal ones, and see whether the steps are similar. The [slope index of inequality](primer:slope-and-relative-index-of-inequality) and the [concentration index](primer:concentration-index) go one step further. They use the rank of people on the scale, and the scale only has to give the right order.

The questions from the primer on classes come back. People without work get the score of their last job. [For children, the German health survey takes the higher score of both parents.]{C12} And the score belongs to a version of the job codes: ISCO-88 and ISCO-08 have lists of their own.

:::check
Study A reports 1.0 percentage points less poor health per 10 points of ISEI (standard deviation 21), study B 1.5 percentage points less per 10 points of SIOPS (standard deviation 13). In which study is the gradient steeper?
+++
Per standard deviation, A finds 1.0 × 2.1 = 2.1 percentage points and B 1.5 × 1.3 = 1.95. The two are nearly the same. Per 10 points, B looked much steeper, because 10 points of SIOPS are a larger step through the population.
:::

## Where the scales disagree {#disagree}

:::skip
Skip this section if you can say which occupations make the result depend on the scale.
:::

Two gradients, one for each scale: how different can they be? Since both scales go together so closely, the choice often changes little. [This holds for measures of occupations in general: they correlate highly, whatever theory they come from.]{C13} But a high correlation can hide a group. If one occupation stands at very different places on the two scales, everything that is said about this group depends on the choice.

Farmers are the clearest case. With ISEI, they stand near the bottom of the population, with SIOPS in the upper middle. Whoever reads "the lowest fifth by occupational status" thinks of cleaners and labourers. In a country with many farms, this fifth is also full of farmers.

Does this change a gradient in health? It depends on two things: where the group stands on the scale, and whether its health fits this place. A group at the end of a scale turns the line if its health is unusual for this end. A group in the middle hardly turns it. The toy example lets you give the farmers good or poor health and watch both gradients. The practice looks at real farmers in Poland. [There, 9 per cent of the people between 25 and 64 work as farmers who produce for the market, or did so in their last job.]{C27}

How should you choose, then?

- **Follow the question.** For respect and recognition, take prestige. For schooling and money in an occupation, take a status score.
- **Use an existing scale and name its source.** [A review by Roxanne Connelly and colleagues (2016) advises against scales of one's own and against changes that nobody can repeat.]{C14}
- **Repeat the analysis with a second measure,** and report it. [The same review recommends this.]{C14}

Jan Hovanec and colleagues (2018) did so for lung cancer, with data on 17,021 patients and 20,885 other people. In each group, the odds are the number of patients divided by the number of people without cancer. [With age and smoking in the model, the odds of men in the lowest of four groups of ISEI were 1.84 times those in the highest. The team also used the classes of ESeC. The odds of the working class were 1.53 times those of managers and professionals.]{C25} The primer on [occupational class](primer:occupational-class#idea) explains these classes. Both measures show the gradient, and this makes the result stronger. The two numbers are no contest between the measures, though. [Of the men without cancer, the lowest group of ISEI holds 14 per cent, the working class of ESeC 49 per cent.]{C25} A small group at the very end usually differs more from the top than a group that holds half of all men.

## What is already inside {#inside}

:::skip
Skip this section if you can explain why a gradient by ISEI shrinks when a model adjusts for education, and why this is no proof of anything.
:::

One more choice has to be made: which other variables stand in the model? The overview shows what it means to put [several measures into one model](primer:measures-of-social-position#together). Here, one of them already contains the others: a status score is made from education and income, and prestige goes along with both. What happens if a study puts the scale and the person's education and income into one model?

Chioma Nwaru and colleagues (2021) did this step by step for about 97,000 employed people in Sweden. [With age, sex, marital status and earlier sick leave in the model, people in occupations with low prestige had 2.35 times as many days of sick leave as people with high prestige. Education and income brought the factor down to 1.44, and occupational class to 1.01.]{C15}

Is the difference by prestige therefore an illusion? No. The three numbers answer three questions:

- **2.35:** how much do people at both ends of the scale differ? [With age alone in the model, it is 2.48.]{C15} Such numbers describe the inequality.
- **1.44:** how much do they differ if they have the same education and the same income? [Such pairs come above all from people with secondary education. Of them, 47 per cent work in occupations with low prestige and 13 per cent in occupations with high prestige.]{C32}
- **1.01:** how much do they differ if they also belong to the same class? Now manual workers with low prestige are compared with manual workers with high prestige. [Only 0.2 per cent of the manual workers in the study have such an occupation.]{C32}

Each step removes a part of what an occupation with high prestige has. So the last number cannot tell how large the inequality is. It also says little about respect itself, because the comparison that is left rests on few and unusual people.

How much is left differs between studies. [Among the 2.6 million people from the opening, the odds of sick leave were still 1.29 times as high (1.27 to 1.32) with very low as with very high prestige. This model held sex, age, education, family, country of birth, place of living, and manual or other work.]{C31} Income was not among them. Neither study can tell what stands behind the rest.

The mixture of schooling and income also has critics among sociologists. [Daniel Oesch and colleagues (2026) object that ISEI joins what leads to an occupation with what follows from it, and that its points have no concrete meaning. Their own scale, the occupational earning potential, uses only the median earnings of full-time employees in an occupation. 50 points mean that they equal the median of all full-time employees.]{C29} [It goes along closely with ISEI-08, with a correlation of 0.90.]{C29}

:::check
An article reports: "After adjustment for education, ISEI was no longer associated with obesity. Occupational status is therefore irrelevant for obesity." What do you object?
+++
ISEI is made from the education and the income in each occupation, so it goes along with a person's own education. Adjusting for education takes out a large part of what the score measures. The result compares people with the same schooling in occupations of different status. The remaining difference can be small, even if obesity differs greatly between occupations with low and with high status. For the size of the inequality, the first model counts. The word "irrelevant" would need a causal question and a design for it.
:::

## In short {#summary}

| | Prestige (SIOPS) | Status score (ISEI) |
| :-- | :-- | :-- |
| Asks | how do others rate the occupation? | which education and income do its people have? |
| Made from | ratings in surveys in about 60 countries | data on schooling, income and age |
| Range | 5 to 78 | 11 to 89 |
| Farmers | in the middle | near the bottom |
| Fits | questions on respect and recognition | questions on resources, indices |

A sentence for a report, with invented numbers: "Occupational status was measured with ISEI-08 (Ganzeboom, list with decimals), assigned by three-digit ISCO-08 codes of the present or last job. At the same age and sex, poor health was 3.1 percentage points less frequent per standard deviation (19 points; 95 per cent interval 2.2 to 4.0). With SIOPS, it was 2.9 percentage points, and the difference lies between −0.3 and 0.7. Farmers stand low on ISEI and in the middle of SIOPS, and are shown separately."
