## Question and data {#data}

[The KiGGS study of the Robert Koch Institute describes how healthy young people in Germany are.]{C22} Thomas Lampert and colleagues asked whether social inequality has changed between the first survey (2003–2006) and the third (2014–2017). We follow one of their outcomes: [at least 500 ml of sugary soft drinks a day, for example cola, iced tea or energy drinks.]{C23}

[The social position of a family combines the education, occupation and income of the parents. The lowest fifth forms the low group, the highest fifth the high group, and the 60 per cent between them the medium group.]{C24}

In these ten years, high consumption became much rarer. An average alone does not say who has profited from this. That is the job of the two indices.

## Published numbers {#numbers}

Share of children and adolescents aged 3 to 17 with at least 500 ml a day (Table 3 of the article), and both indices (Table 4):

| Social position | 2003–2006 | 2014–2017 |
| :-- | --: | --: |
| high | [9.0%]{C25} | [2.6%]{C25} |
| medium | [20.3%]{C25} | [10.3%]{C25} |
| low | [28.9%]{C25} | [17.9%]{C25} |
| Slope index (95% interval) | [0.25 (0.22 to 0.29)]{C26} | [0.20 (0.17 to 0.23)]{C26} |
| Relative index (95% interval) | [3.35 (2.86 to 3.94)]{C26} | [6.78 (5.04 to 9.10)]{C26} |

[The slope index comes from a linear model, the relative index from a log-binomial model. Both are adjusted for age, sex and migration background.]{C27} [The ranking starts with the highest position.]{C3}

![Shares of children with 500 ml or more a day against the rank of their social group, with one line for each survey. In 2003–2006, the three points are 9.0, 20.3 and 28.9 per cent, in 2014–2017 they are 2.6, 10.3 and 17.9 per cent. The second line is lower, a little flatter, and almost reaches zero at the top.](figures/softdrinks.svg)

## How to read them {#reading}

You can check the slope index with three published shares. The groups of 20, 60 and 20 per cent have the ranks 0.1, 0.5 and 0.9. The medium group lies exactly in the middle of the ranking, so it moves the line up or down without tilting it. The slope then depends on the outer groups alone, whose middles are 0.8 apart:

$$\text{SII} = \frac{28.9 - 9.0}{0.8} = 24.9 \text{ percentage points}$$

The article gives 0.25, which is 25 points. In a sentence: at the very bottom of the social ranking, the share of children with this many soft drinks was about 25 percentage points higher than at the very top.

:::check
Calculate the slope index for 2014–2017 in the same way, and compare it with the article.
+++
(17.9 − 2.6) ÷ 0.8 = 19.1 points. The article gives 0.20, so 20 points. The small difference comes from the adjustment and from the data on individuals.
:::

:::check
In 2014–2017, the mean of the line is 10.3 per cent, at rank 0.5. Which shares does it give for the top and the bottom of the ranking, and which ratio follows? Why is the published relative index so much smaller?
+++
Half of the slope index lies on each side: 10.3 − 9.6 = 0.7 per cent at the top and 10.3 + 9.6 = 19.9 at the bottom. Their ratio is about 28. The line almost reaches zero, and then a tiny change of the upper end decides: if it were at 1.4 per cent, the ratio would be half as large. The article uses a model on a log scale, which stays above zero. [With the three shares, such a model gives 6.7]{C32}, close to the published 6.78.
:::

:::check
Has inequality in soft drinks grown or shrunk? Write two sentences for a report that names both views.
+++
A possible answer: "The share of children who drink at least half a litre a day fell in all social groups. In percentage points, the gap between the bottom and the top of the social ranking became smaller (25 to 20 points), while the ratio doubled: at the bottom, high consumption is now about seven times as frequent as at the top, compared with three times ten years before."
:::

## What the numbers support, and what stays open {#limits}

- **Everybody gained, not in the same proportion.** [In the low group, the share fell by 11.0 percentage points or 38 per cent, in the high group by 6.4 points or 71 per cent.]{C33} That is why the two indices move in opposite directions. Chance is a poor explanation for either trend: [the p values are 0.009 for the slope index and below 0.001 for the relative index.]{C26}
- **The sizes of the groups play no part.** Low, medium and high are defined as fifths of the ranking, so their shares of the population stay the same.
- **Another outcome, another answer.** [Smoking among adolescents fell from 21.6 to 7.2 per cent. The slope index fell from 0.16 to 0.04, and the relative index shows no clear change (2.04 and 1.78, p = 0.388).]{C28}
- **What the study cannot show.** [The questions on soft drinks were not identical in both surveys. The authors do not attribute the change to single measures.]{C29}
- **For policy,** [the authors note that children from the low status group do not benefit equally from the existing measures, and they name a tax on sugary drinks and limits on advertising to children as proposals under discussion.]{C29} The indices describe the task. Which measure would close the gap is a question for other studies.

## The slope index in official statistics {#policy}

[The Office for National Statistics in the United Kingdom reports the slope index of life expectancy, as the gap between the most and the least deprived areas.]{C31} [In England in 2022 to 2024, it was 10.4 years for men and 8.0 years for women, across ten groups of areas.]{C30} The unit is that of the outcome, here years. The groups are areas, so the index does not say how long poorer and richer people live.

:::check
[Men lived 73.2 years on average in the most deprived tenth of the areas and 83.6 years in the least deprived tenth.]{C30} The gap between these two tenths is 10.4 years, as large as the slope index. What would you expect if life expectancy rose evenly from tenth to tenth?
+++
The outer tenths have the ranks 0.05 and 0.95, so their middles are 0.9 apart. With an even rise, the slope index would be 10.4 ÷ 0.9 = 11.6 years. It is smaller, so the outer tenths lie further apart than the line. A look at all ten values shows where the gradient bends.
:::
