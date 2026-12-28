## Question and data {#data}

[The KiGGS study of the Robert Koch Institute describes how healthy young people in Germany are.]{C22} Thomas Lampert and colleagues asked whether social inequality has changed between the first survey (2003–2006) and the third (2014–2017). We follow one of their outcomes: [at least 500 ml of sugary soft drinks a day, for example cola, iced tea or energy drinks.]{C23}

[The social position of a family combines the education, occupation and income of the parents. The lowest fifth forms the low group, the highest fifth the high group, and the 60 per cent between them the medium group.]{C24}

About eleven years lie between the two surveys. In this time, high consumption became much rarer. An average alone does not say whether the gap has become smaller. That is the job of the two indices. The shares of the groups show who has moved.

## Published numbers {#numbers}

Share of children and adolescents aged 3 to 17 with at least 500 ml a day (Table 3 of the article), and both indices (Table 4):

| Social position | 2003–2006 | 2014–2017 |
| :-- | --: | --: |
| high | [9.0%]{C25} | [2.6%]{C25} |
| medium | [20.3%]{C25} | [10.3%]{C25} |
| low | [28.9%]{C25} | [17.9%]{C25} |
| Slope index (95% interval) | [0.25 (0.22 to 0.29)]{C26} | [0.20 (0.17 to 0.23)]{C26} |
| Relative index (95% interval) | [3.35 (2.86 to 3.94)]{C26} | [6.78 (5.04 to 9.10)]{C26} |

[The slope index comes from a linear model, the relative index from a log-binomial model, which works on a log scale. Both are adjusted for age, sex and migration background.]{C27} [The ranking starts with the highest position.]{C3}

![Shares of children with 500 ml or more a day against the rank of their social group, with one line for each survey. The high group covers the ranks from 0 to 0.2, the medium group from 0.2 to 0.8 and the low group from 0.8 to 1. In 2003–2006, the three points are 9.0, 20.3 and 28.9 per cent, in 2014–2017 they are 2.6, 10.3 and 17.9 per cent. The second line is lower, a little flatter, and almost reaches zero at the top.](figures/softdrinks.svg)

## How to read them {#reading}

You can check the slope index with three published shares. The groups of 20, 60 and 20 per cent have the ranks 0.1, 0.5 and 0.9. The medium group lies exactly in the middle of the ranking, so it moves the line up or down without tilting it. The slope then depends on the outer groups alone, whose middles are 0.8 apart:

$$\text{SII} = \frac{28.9 - 9.0}{0.8} = 24.9 \text{ percentage points}$$

The article gives 0.25, which is 25 points. In a sentence: at the very bottom of the social ranking, the share of children with this many soft drinks was about 25 percentage points higher than at the very top.

:::check
Calculate the slope index for 2014–2017 in the same way, and compare it with the article.
+++
(17.9 − 2.6) ÷ 0.8 = 19.1 points. The article gives 0.20, so about 20 points. Rounding, the adjustment, and possibly a finer ranking of the families can explain the small difference.
:::

:::check
In 2014–2017, the mean of the three shares is 10.3 per cent, and the line passes through it at rank 0.5. Which shares does it give for the top and the bottom of the ranking, and which ratio follows? Why is the published relative index so much smaller?
+++
Half of the slope index lies on each side: 10.3 − 9.6 = 0.7 per cent at the top and 10.3 + 9.6 = 19.9 at the bottom. Their ratio is about 28. The line almost reaches zero at the top, and then a tiny change there decides: with 1.4 in place of 0.7 per cent, the ratio would be half as large. The article uses a model on a log scale, which stays above zero. [With the three shares, such a model gives 6.7]{C32}, close to the published 6.78.
:::

:::check
Has inequality in soft drinks grown or shrunk? Write a few sentences for a report that names both views.
+++
A possible answer: "Between 2003–2006 and 2014–2017, the share of children who drink at least half a litre a day fell in all social groups. In percentage points, the gap between the bottom and the top of the social ranking became smaller (25 to 20 points). The ratio doubled: at the bottom, high consumption was about three times as frequent as at the top in 2003–2006, and about seven times as frequent in 2014–2017."
:::

:::check
Can the sizes of the groups explain why the relative index has risen?
+++
No. Low, medium and high are defined as fifths of the ranking, so the groups hold 20, 60 and 20 per cent of the children in both surveys. With groups by education, you would have to compare the sizes first.
:::

## What the numbers support, and what stays open {#limits}

- **All three groups gained, in different proportions.** [In the low group, the share fell by 11.0 percentage points or 38 per cent, in the high group by 6.4 points or 71 per cent.]{C33} That is why the two indices move in opposite directions. Chance is a poor explanation for either trend: [the p values are 0.009 for the slope index and below 0.001 for the relative index.]{C26}
- **Another outcome, another answer.** [Smoking among adolescents fell from 21.6 to 7.2 per cent. The slope index fell from 0.16 to 0.04, and the relative index shows no clear change (2.04 and 1.78, p = 0.388).]{C28}
- **Who answered, and how?** [In 2003–2006, 66.6 per cent of the invited took part, in 2014–2017 40.1 per cent.]{C58} The answers are self-reports or come from the parents. [The weights adjust for age, sex, region, citizenship and the education of the parents.]{C58} They cannot correct for differences within these groups, for example if families who buy many soft drinks took part less often than others with the same education. If such families are missing from the low group in 2014–2017, the gap looks too small.
- **What the study cannot show.** [The questions on soft drinks were not identical in both surveys. The authors do not attribute the change to single policies.]{C29}
- **For policy,** [the authors note that children from the low status group do not benefit equally from the existing programmes, and they name a tax on sugary drinks and limits on advertising to children as proposals under discussion.]{C29} The indices describe the task. Which policy would close the gap is a question for other studies.

## Optional: the slope index in official statistics {#policy}

[The Office for National Statistics in the United Kingdom reports the slope index of life expectancy, as the gap between the most and the least [deprived areas](primer:area-deprivation).]{C31} [In England in 2022 to 2024, it was 10.4 years for men and 8.0 years for women, across ten groups of areas.]{C30} The unit is that of the outcome, here years. The groups are areas, so the index does not say how long poorer and richer people live.

:::check
People live longer in the least deprived areas, and still the published index is a positive number. What does this tell you about the ranking?
+++
It starts with the most deprived areas, so life expectancy rises along the ranking, or the report gives the size of the gap without its direction. In the direction of this primer, from the top to the bottom, the index for men would be −10.4 years.
:::
