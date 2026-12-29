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

The European office of the WHO asked this question for 34 countries. [It split income-related inequality in self-rated health among five conditions of life. Income security and social protection made up 35 per cent of it, living conditions such as housing 29 per cent, social and human capital 19, health services 10, and work 7 per cent.]{C1} Such numbers draw attention, because they seem to say where a government should begin.

[The method behind many of these studies was first used in 2003 for the growth of children in Vietnam.]{C2} It is close to the [Oaxaca-Blinder decomposition](primer:oaxaca-blinder-decomposition). While that method compares two groups, this one covers all people from the poorest to the richest.

You will learn to calculate the contribution of a characteristic from its two ingredients, and to read a published table. And you will learn to spot two traps: a rest that disappears by a trick, and contributions that are taken for causes.

## Two ingredients {#idea}

:::skip
Skip this section if you can explain with a figure why a strong characteristic can contribute nothing to a concentration index.
:::

A characteristic can only contribute to the inequality in health if two things are true. It has to go along with health, and it has to be spread unequally over the incomes.

- **Its share of the outcome.** Without low education, there would be 10 × 0.36 = 3.6 points less pain in this model. This is 36 per cent of all pain. For no job, it is 20 × 0.12 = 2.4 points, or 24 per cent.
- **Its own concentration index.** Low education and joblessness are concentrated among poorer people themselves, with indices of −0.22 and −0.33.

[The contribution is the product of the two.]{C3} In a figure, it is the area of a rectangle.

![Two rectangles side by side. The horizontal axis is the share of all pain that goes along with a characteristic, the vertical one the size of its own concentration index. Low education is 0.36 wide and 0.22 high, no job 0.24 wide and 0.33 high. Both have the area 0.08.](figures/areas.svg)

The two rectangles have different shapes and the same area. A wide and flat one belongs to a characteristic that many people have and that is only somewhat unequal. A narrow and tall one belongs to a rarer characteristic that is very unequal.

A rectangle without height has no area. If each income fifth had the same share of people with low education, this characteristic would contribute nothing, however much pain goes along with it. The same is true for a rectangle without width: something that is common among poor people and has no link with pain.

## The calculation {#steps}

:::skip
Skip this section if you can calculate a contribution from a coefficient, two means and a concentration index.
:::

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

:::formal In general
With the regression $h_i = a + \sum_j b_j x_{ji} + e_i$ and the mean $\mu$ of $h$, the concentration index is

$$C = \sum_j \underbrace{\frac{b_j \bar x_j}{\mu}}_{\text{share}} C_j + \frac{GC_e}{\mu}$$

$C_j$ is the index of the characteristic $j$, and $GC_e = \frac{2}{n}\sum_i e_i R_i$ the absolute index of the residuals. The formula follows from $C = \frac{2}{\mu}\,\mathrm{cov}(h, R)$: the covariance of a sum with the rank is the sum of the covariances.
:::

:::check
In a third of the households, somebody smokes indoors (mean 0.30). The children there have asthma 6 percentage points more often. Overall, 9 per cent of the children have asthma. Indoor smoking has a concentration index of −0.40. What does it contribute to the index of asthma?
+++
Share of the outcome: 0.06 × 0.30 ÷ 0.09 = 0.20. Contribution: 0.20 × −0.40 = −0.08. If the index of asthma is −0.10, this is 80 per cent of it.
:::

## A minus sign, and rows that belong together {#rows}

:::skip
Skip this section if you can interpret a contribution of −20 per cent, and say why the rows of one variable have to be added.
:::

A contribution can point against the inequality. Suppose that people born abroad smoke less and have lower incomes. The link with smoking is negative, and so is their index. The product of two negative numbers is positive, while the index of smoking is negative. Without this characteristic, smoking would be even more concentrated among poorer people.

For a variable with several categories, add up the rows. In a Swedish study of mental health, [the ages 45 to 64 had a contribution of 14 per cent, and the ages from 65 on one of minus 16 per cent.]{C4} Together, age contributed about nothing. The article counted only the first row and named age among the important factors.

[For outcomes of yes or no, many studies use probit models. Then the contributions depend on the category that is left out, which a linear model avoids.]{C5}

## The rest that disappears {#rest}

:::skip
Skip this section if you can explain why income as a characteristic in the regression makes the rest small.
:::

A model that leaves a small rest looks good. There is an easy way to get one: put income itself into the regression.

Remember what the index measures. It asks how health changes along the ranking by income. If the rank of the people is one of the characteristics, the regression can reproduce this change perfectly. [The rest becomes zero, and nothing has been explained. The method has only found that inequality along the ranking goes along with the ranking.]{C6} With income in place of the rank, almost the same happens.

So look for income in the table before you read "the model accounts for 90 per cent". Its contribution is the part of the inequality for which the study has no other name.

## What a contribution means {#meaning}

:::skip
Skip this section if you can say which thought experiment a contribution describes, and name two reasons why it is no share of a cause.
:::

**The thought experiment.** Low education contributes −0.08. This says: if low education were spread evenly, with 36 per cent in each fifth, and everything else stayed, the index would be −0.08 in place of −0.16. It does not say what would happen if low education disappeared. Then the mean of pain would fall as well, and the index is measured in relation to the mean.

**The coefficients are associations.** People with low education differ from others in childhood, health and work. [As a description, the decomposition is a kind of accounting. To read it as cause and effect, the coefficients would have to be effects.]{C7}

**The index has two sides.** It describes the link between health and income. [The method explains health only and treats the income ranking as given.]{C8} But education also changes incomes. If more people finished school, some of them would move up in the ranking, and the calculation knows nothing about this.

How much can this matter? Researchers in Lund compared two methods with data on Swedish twins. [In the usual decomposition, education contributed 28 per cent to the inequality in health. With another method that also lets the ranking change, its contribution was close to zero. Within pairs of twins, neither method found one.]{C9}

:::pitfall The word "determinant"
Many articles write that determinants "explain" the inequality. Write "goes along with", and add the other characteristics of the model. Another list of characteristics gives other contributions.
:::

## In short {#summary}

| | |
| :-- | :-- |
| Contribution | share of the outcome that goes along with a characteristic × its own concentration index |
| Zero if | the characteristic has no link with the outcome, or is spread evenly over incomes |
| Against the inequality | the sign differs from the sign of the index |
| Rest | what does not go along with the characteristics; close to zero as soon as income is one of them |
| Not | the change after a programme, or a share of a cause |

A sentence for a report: "Pain is concentrated among poorer adults (C = −0.16). Half of this inequality goes along with low education and half with having no job, in a model with these two characteristics. The analysis describes the pattern. It does not show what would change it."
