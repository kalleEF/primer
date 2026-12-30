## Half and half {#question}

In a country, pain on most days is more frequent among poorer adults. The table shows the five income fifths. It also shows two characteristics of the people in them. All numbers are invented.

| Income fifth | Pain on most days | Low education | No job |
| :-- | --: | --: | --: |
| Poorest | 14% | 56% | 22% |
| 2nd | 12% | 46% | 17% |
| 3rd | 10% | 36% | 12% |
| 4th | 8% | 26% | 7% |
| Richest | 6% | 16% | 2% |
| **All** | **10%** | **36%** | **12%** |

The [concentration index](primer:concentration-index) of pain is −0.16. A regression says: with low education, pain is 10 percentage points more frequent, and without a job 20 points.

:::check
Which of the two goes along with more of the inequality? Make a guess: the characteristic with the larger number of points, or the more frequent one?
+++
Neither of them. Both contribute exactly half, −0.08 each. No job goes along with more pain and is more unequally spread, but it is rare. Low education is three times as frequent. This primer shows how to weigh these things against each other.
:::

## From one number to its parts {#motivation}

The concentration index sums up in one number how unequally health is spread over the whole ranking from poor to rich. Once it is known, the next question comes by itself: what is behind it? Poorer people differ from richer ones in many ways, and each of them could play a role.

The European Health Equity Status Report of the WHO asked this question for 34 countries. [It split income-related inequality in self-rated health among five conditions of life. Income security and social protection made up 35 per cent, living conditions such as housing 29 per cent, social and human capital 19, health services 10, and work 7 per cent.]{C1} Such numbers draw attention, because they seem to say where a government should begin. Look at them once more: they add up to 100, and the largest share belongs to a condition that is close to income. You will soon see why both should make a reader careful.

[The method behind many of these studies was first used in 2003 for the growth of children in Vietnam.]{C2} It is close to the [Oaxaca-Blinder decomposition](primer:oaxaca-blinder-decomposition). While that method compares two groups, this one covers all people from the poorest to the richest.

You will learn to calculate the contribution of a characteristic from its two ingredients, and to read a published table. And you will learn to spot two traps: a rest that disappears by a trick, and contributions that are taken for causes.

## Two ingredients {#idea}

:::skip
Skip this section if you can explain with a figure why a strong characteristic can contribute nothing to a concentration index.
:::

A characteristic can only make up a part of the inequality if two things are true. It has to go along with pain, and it has to be spread unequally over the incomes.

- **Its share of the outcome.** In this model, 10 × 0.36 = 3.6 of the 10 points of pain belong to low education. This is 36 per cent of all pain. For no job, it is 20 × 0.12 = 2.4 points, or 24 per cent.
- **Its own concentration index.** Low education and joblessness are themselves concentrated among poorer people, with indices of −0.22 and −0.33.

[The contribution is the product of the two.]{C3} In a figure, it is the area of a rectangle.

![Two rectangles side by side. The horizontal axis is the share of all pain that goes along with a characteristic, the vertical one the size of its own concentration index. Low education is 0.36 wide and 0.22 high, no job 0.24 wide and 0.33 high. Both have the area 0.08.](figures/areas.svg)

The two rectangles have different shapes and the same area. A wide and flat one belongs to a characteristic that many people have and that is only somewhat unequal. A narrow and tall one belongs to a rarer characteristic that is very unequal.

A rectangle without height has no area. If each income fifth had the same share of people with low education, this characteristic would contribute nothing, however much pain goes along with it. The same is true for a rectangle without width: something that is common among poorer people and has no link with pain.

## The calculation {#steps}

:::skip
Skip this section if you can calculate a contribution from a coefficient, two means and a concentration index.
:::

The sides of both rectangles come from four numbers: the coefficient, the mean of the characteristic, its own index, and the mean of the outcome.

| | Coefficient | Mean | Share of the outcome | Own index | Contribution |
| :-- | --: | --: | --: | --: | --: |
| Low education | 0.10 | 0.36 | 0.36 | −0.222 | −0.080 |
| No job | 0.20 | 0.12 | 0.24 | −0.333 | −0.080 |
| **Together** | | | | | **−0.160** |

1. Fit a regression of the outcome with all characteristics.
2. For each characteristic, multiply its coefficient by its mean, and divide by the mean of the outcome: 0.10 × 0.36 ÷ 0.10 = 0.36. Articles call this number the elasticity.
3. Calculate the concentration index of the characteristic, with the same ranking by income.
4. Multiply both, and compare with the index of the outcome.

In the example, nothing is left over, since pain depends on two characteristics alone. In real data, there is a rest. [It is the part of the inequality that does not go along with the characteristics in the model.]{C3}

This primer uses the usual, relative index. For an outcome of yes or no, the primer on the [concentration index](primer:concentration-index#versions) shows other versions. Each of them multiplies the index and all contributions by the same number, so the contributions in per cent stay the same. This only holds if the index and the contributions come from the same version. The real-world example shows what happens otherwise.

:::formal In general
With the regression $h_i = a + \sum_j b_j x_{ji} + e_i$ and the mean $\mu$ of $h$, the concentration index is

$$C = \sum_j \underbrace{\frac{b_j \bar x_j}{\mu}}_{\text{share}} C_j + \frac{GC_e}{\mu}$$

$C_j$ is the index of the characteristic $j$, and $GC_e = \frac{2}{n}\sum_i e_i R_i$ the absolute index of the residuals. The formula follows from $C = \frac{2}{\mu}\,\mathrm{cov}(h, R)$: the covariance of a sum with the rank is the sum of the covariances.
:::

:::check
Of 100 children, 30 live in a household in which somebody smokes indoors (mean 0.30). These children have asthma 6 percentage points more often. Overall, 9 per cent of the children have asthma. Indoor smoking has a concentration index of −0.40. What does it contribute to the index of asthma?
+++
Share of the outcome: 0.06 × 0.30 ÷ 0.09 = 0.20. Contribution: 0.20 × −0.40 = −0.08. If the index of asthma is −0.10, this is 80 per cent of it.
:::

## A minus sign, and rows that belong together {#rows}

:::skip
Skip this section if you can interpret a contribution of −20 per cent, and say why the rows of one variable have to be added.
:::

A contribution can point against the inequality. Suppose that adults under 30 have pain less often than others, and lower incomes. The link with pain is negative, and so is their own index. The product of two negative numbers is positive, while the index of pain is negative. If adults under 30 were spread evenly over the incomes, pain would be even more concentrated among poorer people.

For a variable with several categories, add up the rows. Each row compares one category with the one that is left out. With another category left out, every row changes, and only the sum has a meaning of its own.

Gladys Amroussia and colleagues (2017) studied mental health in northern Sweden. [The ages 45 to 64 had a contribution of 14 per cent, and the ages from 65 on one of minus 16 per cent.]{C4} Together, age contributed about nothing. The summary of the article counts only the first row and names age among the important factors. Its discussion mentions that the oldest group works against the inequality.

Which regression fits an outcome of yes or no? Vasoontara Yiengprugsawan and colleagues (2010) compared three:

- **A probit model** bends the line, so that no share leaves the range from 0 to 100 per cent. On a bent line, the points of a characteristic differ from person to person. [In the article, even the sum of a variable then depended on the category that was left out.]{C5} [This happens if the points are calculated for an average person. If they are averaged over all people, the sum stays the same.]{C22}
- **A linear model** keeps the line straight. [The sum stays the same, but the model ignores that the outcome is yes or no.]{C5}
- **A binomial model with an identity link** keeps the line straight and takes the kind of outcome into account. [The authors recommend this one.]{C5}

Many studies still use the linear model, and so does the practice. With its data, both of the last two models give education 42 per cent of the index.

:::check
A table lists contributions to the inequality in smoking by type of household: single +12 per cent, single parent +5, couple with children −14. Couples without children are left out. What do you write about the type of household?
+++
As a whole, it goes along with 3 per cent of the inequality. The 12 per cent for single people compare them with couples without children only. In a linear model with another category left out, this row would have another value, and the sum would still be 3.
:::

## The rest that disappears {#rest}

:::skip
Skip this section if you can explain why income as a characteristic in the regression makes the rest small.
:::

A model that leaves a small rest looks good. There is an easy way to get one: put income itself into the regression.

Remember what the index measures. It asks how health changes along the ranking by income. If the rank of the people is one of the characteristics, the regression can reproduce this change perfectly. [The rest becomes zero, and nothing has been explained. The method has only found that inequality along the ranking goes along with the ranking.]{C6} With income in place of the rank, almost the same happens.

So look for income in the table before you read "the model accounts for 90 per cent". Its contribution contains the part of the inequality for which the study has no other name, and a piece of the characteristics that go along with income. The five shares of the WHO report add up to 100, and one of them is income security. This primer takes them from a summary in a handbook of the WHO (2024), which does not say where a rest went.

How should a report handle this? [Roselinde Kessels and Guido Erreygers (2016) call it misleading to put the ranking variable into the regression.]{C21} Yet it is common. [The handbook of the World Bank adds that the rest should be close to zero if the model is a good one]{C18}, which rewards exactly this trick. This primer advises to leave income out, or to show both versions, and to treat a large rest as an open question.

:::check
A table on tooth decay shows: income 58 per cent, education of the parents 21, sweets 11, place of residence 6, rest 4. The families were ranked by income. What have the authors found out?
+++
That 38 per cent of the inequality go along with education, sweets and place of residence among families with the same income. The 58 per cent and the small rest follow from the method: income describes the change along the ranking by income. Without income, the rest would be larger, and the other three would take over some of the 58 per cent.
:::

## What a contribution means {#meaning}

:::skip
Skip this section if you can say which thought experiment a contribution describes, and name two reasons why it is no share of a cause.
:::

**The thought experiment.** Low education contributes −0.08. This says: if low education were spread evenly, with 36 per cent in each fifth, and everything else stayed, the index would be −0.08 in place of −0.16. It does not say what would happen if low education disappeared. Then the mean of pain would fall as well, and the index is measured in relation to the mean. [For this reason, some authors hold that, strictly speaking, only versions without this mean can be split: the absolute index and the one of Erreygers.]{C23} In per cent, the contributions are the same in all these versions. If a paper reports them in units of the index, it can avoid the objection: it splits one of these two and says so.

**The coefficients are associations.** People with low education differ from others in childhood, health and work. [As a description, the decomposition is a kind of accounting. To read it as cause and effect, the coefficients would have to be effects.]{C7}

**The index has two sides.** It describes the link between health and income. [The regression describes health only and treats the income ranking as given.]{C8} But education may also change incomes. If more people finished school, some of them could move up in the ranking, and the calculation knows nothing about this.

How much can this change a result? Gawain Heckley, Ulf-Göran Gerdtham and Gustav Kjellsson (2016) compared two methods with data on Swedish twins. [In the usual decomposition, education contributed 28 per cent to the inequality in health.]{C9} [The second method, the regression with the recentred influence function, also counts changes of the ranking.]{C24} [It found no clear link between years of schooling and the index. Within pairs of twins, neither method found one.]{C9} These are the results of one study, and "no clear link" is no proof that there is none.

:::pitfall The word "determinant"
Many articles write that determinants "explain" the inequality. Write "goes along with", and add the other characteristics of the model. Another list of characteristics gives other contributions.
:::

**The numbers are estimates.** Coefficients, means and indices come from a sample, so each contribution needs an interval. Percentages are the least certain, above all if the index itself is small, because it stands in the denominator. In the practice, education goes along with 42 per cent of the inequality in inactivity, and the interval reaches from about 37 to 47. The bootstrap repeats the whole calculation with new samples of people, and the practice shows how. It also gives an interval for the difference between two groups.

## In short {#summary}

| | |
| :-- | :-- |
| Contribution | share of the outcome that goes along with a characteristic × its own concentration index |
| Zero if | the characteristic has no link with the outcome, or is spread evenly over incomes |
| Against the inequality | the sign differs from the sign of the index |
| Rest | what does not go along with the characteristics; close to zero as soon as income is one of them |
| Not | the change after a programme, or a share of a cause |

A sentence for a report: "Pain is concentrated among poorer adults (C = −0.16). Half of this inequality goes along with low education and half with having no job, in a model with these two characteristics. The analysis describes the pattern. It does not show what would change it."
