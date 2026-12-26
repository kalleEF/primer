## Has the gap become smaller? {#question}

Two surveys, ten years apart, ask adults whether they smoke. Each education group contains a quarter of the population. The numbers are invented.

| Education | First survey | Second survey |
| :-- | --: | --: |
| highest | 12% | 6% |
| second | 20% | 13% |
| third | 28% | 20% |
| lowest | 36% | 27% |

:::check
Smoking has become rarer in every group. Has inequality become smaller as well? Decide, and note your reason.
+++
Two simple measures point in opposite directions. The difference between the outer groups fell from 24 to 21 percentage points, while their ratio rose from 3.0 to 4.5. The last section answers the question.
:::

The difference and the ratio of the outer groups leave out the two groups in the middle, half of the population. [The slope index and the relative index of inequality use all groups and their sizes.]{C20} Health reports describe social gradients with them.

## From groups to ranks {#rank}

:::skip
Skip this section if you can give the ranks of three education groups that hold 50, 30 and 20 per cent of the people.
:::

Imagine all adults in one line, from the highest to the lowest education. [Each group covers a stretch that is as wide as its share of the population. Its **rank** is the middle of this stretch, on a scale from 0 to 1.]{C2}

$$\text{rank} = \text{share of people in front} + \tfrac{1}{2} \cdot \text{own share}$$

In the example, the highest group covers the stretch from 0 to 0.25 and has the rank 0.125. The others follow with 0.375, 0.625 and 0.875. Nobody knows the order within a group, so the middle stands for all of its members.

:::check
In a country, 50 per cent of the people have a high, 30 a medium and 20 a low education. Which ranks do the three groups get?
+++
High: 0.50 ÷ 2 = 0.25. Medium: 0.50 in front plus 0.15 gives 0.65. Low: 0.80 in front plus 0.10 gives 0.90.
:::

:::pitfall Where does the ranking start?
Here, 0 is the top and 1 the bottom of the ranking. [The German KiGGS study does the same. The World Health Organization starts with the most disadvantaged group.]{C3} Look for the start of the ranking before you read an index.
:::

## The slope index {#slope}

![Shares of smokers of 12, 20, 28 and 36 per cent in four education groups. A line through the middles of the groups starts at 8 per cent at rank 0 and ends at 40 per cent at rank 1. The difference of 32 points is the slope index.](figures/line.svg)

The shares rise evenly, and a line through them runs from 8 to 40 per cent.

[The **slope index of inequality** (SII) is the slope of this line. As the ranking runs from 0 to 1, the slope is also the difference between the values at both ends, in the unit of the outcome.]{C1}

$$\text{SII} = 40 - 8 = 32 \text{ percentage points}$$

In a sentence: "According to the line, the share of smokers is 32 percentage points higher at the very bottom of the education ranking than at the very top."

:::check
The outer groups differ by 24 points. Why is the SII 32 points?
+++
The middles of the outer groups lie 0.75 apart. The SII covers the whole ranking, a distance of 1: 24 ÷ 0.75 = 32.
:::

The line always passes through the mean at rank 0.5. Half of the SII therefore lies on each side of the mean. With a mean of 24 per cent, the top is at 24 − 16 = 8 and the bottom at 24 + 16 = 40.

Real shares rarely lie on a line. Then the line with the smallest squared distances is taken, and [each group counts with its size]{C2}. The box shows this calculation, which you need in the quiz and the practice.

:::formal The slope by hand
In an older generation, the same four shares of smokers belong to groups of 10, 20, 30 and 40 per cent of the people. Group $j$ has the share $p_j$ of the population, the rank $x_j$ and the value $y_j$:

$$\text{SII} = \frac{\sum_j p_j\,(x_j - 0.5)(y_j - \bar{y})}{\sum_j p_j\,(x_j - 0.5)^2}$$

The mean of the ranks is always 0.5. The mean of the outcome is $\bar{y}$ = 0.1 × 12 + 0.2 × 20 + 0.3 × 28 + 0.4 × 36 = 28.

| Group | Share | Rank | Rank − 0.5 | Value − 28 | Part of the numerator | Part of the denominator |
| :-- | --: | --: | --: | --: | --: | --: |
| highest | 0.1 | 0.05 | −0.45 | −16 | 0.72 | 0.02025 |
| second | 0.2 | 0.20 | −0.30 | −8 | 0.48 | 0.01800 |
| third | 0.3 | 0.45 | −0.05 | 0 | 0 | 0.00075 |
| lowest | 0.4 | 0.80 | 0.30 | 8 | 0.96 | 0.03600 |
| sum | 1 | | | | 2.16 | 0.07500 |

The first group contributes 0.1 × (−0.45) × (−16) = 0.72 to the numerator and 0.1 × 0.45² = 0.02025 to the denominator. The result is SII = 2.16 ÷ 0.075 = 28.8 points.

Two remarks help later:

- Share times distance from 0.5 is the pull of a group on the line: 0.1 × 0.45 = 0.045 for the highest group, and only 0.3 × 0.05 = 0.015 for the third, although it is three times as large. Groups near the ends pull hard.
- Some texts write $y_j$ in place of $y_j - \bar{y}$. The result is the same, because the weighted distances of the ranks from 0.5 add up to 0.
:::

## The relative index {#relative}

The SII describes **absolute** inequality, in the unit of the outcome. The **relative index of inequality** (RII) puts the gap in relation to the level. Three definitions share this name:

| Definition | In the example | Without inequality |
| :-- | :-- | --: |
| [Ratio of both ends of the line (Kunst and Mackenbach)]{C4} | 40 ÷ 8 = 5.0 | 1 |
| [Ratio of both ends in a model on a log scale]{C6} | 4.0 | 1 |
| [SII divided by the mean (Pamuk)]{C5} | 32 ÷ 24 = 1.33 | 0 |

The first says: at the very bottom, smoking is five times as frequent as at the very top. The second asks for the same ratio with a curve in place of the line (next section). The third compares the gap with the average: 133 per cent of the mean.

An SII below 0 or a ratio below 1 has one of two reasons:

- The outcome is less frequent at the bottom. For not smoking, the line falls from 92 to 60 per cent: the SII is −32 points and the RII 60 ÷ 92 = 0.65, far closer to 1 than the 5.0 of smoking. [A relative measure depends on which side of the outcome is counted]{C56}, so name the side.
- [The ranking starts at the bottom.]{C3} For smoking, the SII is then −32 points and the RII 8 ÷ 40 = 0.2, the reciprocal of 5.

:::check
A study reports a mean of 15 per cent, an SII of 21 points and an RII of 1.4. Which definition was used?
+++
21 ÷ 15 = 1.4, so the SII was divided by the mean. As a ratio, 1.4 would mean 40 per cent more at the bottom than at the top. The line of this study runs from 15 − 10.5 = 4.5 to 15 + 10.5 = 25.5 per cent, a ratio of 5.7.
:::

## Which model? {#model}

With data on people, each person gets the rank of their group. A regression on the rank then predicts a share for the top (rank 0) and one for the bottom (rank 1), and both indices follow from these two shares. For a yes/no outcome, three models are common:

| Model | Expects from step to step | Top and bottom | SII | RII |
| :-- | :-- | :-- | --: | --: |
| Linear | equal differences | 8.0% and 40.0% | 32.0 = $b$ | 5.0 |
| Log scale (Poisson) | equal ratios | 11.2% and 44.4% | 33.2 | 4.0 = $e^b$ |
| Logistic | equal ratios of the odds | 10.6% and 42.4% | 31.8 | 4.0 |

In two cases, the coefficient $b$ of the rank gives an index directly.

![The four shares of smokers with the fitted line and the dashed curve of the model on a log scale. The line runs from 8.0 to 40.0 per cent, the curve from 11.2 to 44.4 per cent. They lie close together at the four groups and part at both ends.](figures/models.svg)

The SII hardly depends on the model here. The RII does, because its denominator is small: 8.0 or 11.2.

**Which model fits?** Look at the predicted top and bottom first. [A line can leave the range from 0 to 100 per cent if the outcome is rare or very frequent.]{C7} [A curve on a log scale stays above 0, but it can pass 100 per cent.]{C48} Only the logistic model always stays in the range.

- **Shares far from 0 and 100 per cent:** all three.
- **Rare, or one end close to 0:** log scale or logistic for the RII, because the ratio of a line would rest on a tiny number.
- **Frequent, or one end close to 100 per cent:** logistic.

The SII of the line stays usable as long as both ends are possible shares. Then compare the model with the groups.

A line works with differences, a log scale with ratios. [The KiGGS study takes the line for the SII and the log scale for the RII.]{C27} [For the coverage of health services, Barros and Victora strongly advise the logistic model for both.]{C8}

:::check
Which models would you consider for shares around 0.5 per cent, around 25 and around 95?
+++
- Around 0.5: log scale or logistic, which hardly differ for rare outcomes. A line could end below 0.
- Around 25: all three, as long as both ends stay in the range.
- Around 95: logistic, because line and log scale can pass 100 per cent.
:::

:::pitfall The coefficient of a logistic model
In a logistic model, $e^b$ is an odds ratio. In the example it is 6.2, while the ratio of the shares is 42.4 ÷ 10.6 = 4.0. [The odds ratio exaggerates the ratio of the shares if the outcome is frequent.]{C10} So calculate the shares at the ranks 0 and 1, and divide them. [Some articles publish the odds ratio under the name RII.]{C11}
:::

:::formal Poisson, standard errors and age
**Why Poisson, although nothing is counted?** [The log-binomial model is made for yes/no data and works on a log scale, but its calculation can fail with a continuous variable such as the rank. A Poisson model draws the same kind of curve. It assumes the variance of counts, which is too large for yes/no data, so its intervals would be too wide.]{C10} Robust standard errors correct this.

**What do robust standard errors do?** They take the variance from the data and no longer from the model. [They are advisable for both indices, because every model is only an approximation of the real shares.]{C12}

**What if the groups differ in age?** Put age into the model. In the linear model and on the log scale, the coefficient of the rank is still all you need. In a logistic model, the shares now depend on age as well. [Predict everybody's share at rank 0 and again at rank 1, and compare the two averages.]{C49} The primer on g-computation explains the idea. The R package survey does it in one step. The model contains age only, and the function adds the rank:

```r
model <- svyglm(smoker ~ age, design,
  family = quasibinomial())
svypredmeans(model, ~rank, predictat = c(0, 1))
```
:::

## Reading a trend {#trend}

:::skip
Skip this section if you can explain how the slope index can fall while the relative index rises.
:::

Back to the two surveys. In the second one, the line runs from 2.5 to 30.5 per cent and the curve from 6.0 to 35.8.

| | First survey | Second survey |
| :-- | --: | --: |
| SII, linear model | 32 points | 28 points |
| RII, ratio of both ends of the line | 5.0 | 12.2 |
| RII, model on a log scale | 4.0 | 6.0 |

Absolute inequality has shrunk, relative inequality has grown. In points, the share fell most in the lowest group: by 9, against 6 in the highest. In per cent, it fell most in the highest group: by a half, against a quarter in the lowest. The line now starts close to 0, so its ratio reacts to every tenth of a point. The ratio of the log scale is steadier, although the curve misses the four shares by up to 1.7 points.

[When an outcome becomes rarer, the difference can shrink while the ratio rises. When it becomes more frequent, the difference can grow while the ratio falls. Both are right, because they describe two sides of the same change.]{C13} [The choice between them contains a value judgement. For Barros and Victora, a ratio gives an idea of how unfair a situation is, and a difference shows how much effort it takes to close the gap.]{C15} [Report both views, and say how they moved together.]{C14} [On a logarithmic axis, 2 and 0.5 lie equally far from 1, so draw ratios there.]{C50}

**Is a change larger than chance?** Two samples give two indices, and these nearly always differ. [Studies put both years into one model and add the product of year and rank, an interaction.]{C59} In the linear model, its coefficient is the difference between the two slope indices. On a log scale, its exponent is the ratio of the two relative indices. The interval of this number answers the question, and the practice shows how to get it.

:::check
An outcome falls by 30 per cent in every group. What happens to both indices?
+++
All values are multiplied by 0.7, and so are both ends. The SII falls by 30 per cent, the RII stays the same.
:::

## When the groups change their size {#sizes}

Education rises from one generation to the next. Suppose the four shares of smokers stay the same, while the highest group grows from 25 to 40 per cent of the population and the lowest shrinks from 25 to 10. Still, the SII falls from 32 to 30 points, and the RII of the line rises from 5.0 to 6.3.

The ranks are the reason. The middle of the highest group moves from 0.125 to 0.2. The line reaches the 12 per cent of this group later, so it starts lower, at 5.6 in place of 8.0 per cent.

Experts disagree on what follows:

- [Wagstaff, Paci and van Doorslaer require an index to react to the sizes of the groups. Without this, comparisons over time or between countries can mislead.]{C16}
- [Renard and colleagues warn against both indices when the social structure changes, because more education can then look like more inequality.]{C17}

In practice, [show the values and the sizes of all groups next to the indices]{C46}. To see what the sizes explain, calculate each year with the group sizes of the other as well, and give both results. The practice does this with two age groups.

## When to use them {#when}

Both indices need three or more [groups with a natural order]{C20}, such as education, income or deprivation of the area. [They also work if every person has a rank of their own, as with income in euros. Economists often prefer the concentration index.]{C57} Other measures fit in two cases:

- Two groups: difference and ratio.
- Groups without an order, such as regions: [for example the mean difference from the average of the population.]{C51}

Look at the groups before you look at the index. [If only the lowest group lags behind, programmes for this group fit. If only the highest is ahead, most people need support.]{C21} The indices do not tell these patterns apart.

[Groups near the ends of the ranking have most influence on the line]{C52}, so even a small one counts. Suppose the lowest of four groups holds 5 per cent of the people, and its share of smokers is 24 points higher than in the other three, which are equally large. This small group alone gives an SII of 7.6 points. With four equal groups, the same distance would give 28.8, so the index hides how far behind a small group is.

## Its sister, the concentration index {#concentration-index}

[Economists often prefer the concentration index C]{C57}, so you will meet both in reports. C asks how strongly an outcome is concentrated at one end of the ranking. [In 2024, these shares of people in Germany aged 16 or older rated their health as bad or very bad:]{C60}

| Income fifth | Richest | 2nd | 3rd | 4th | Poorest | Mean |
| :-- | --: | --: | --: | --: | --: | --: |
| Rank | 0.1 | 0.3 | 0.5 | 0.7 | 0.9 | |
| Bad or very bad health, % | 4.2 | 6.9 | 10.0 | 13.5 | 19.8 | 10.9 |

- [The SII is 18.9 points:]{C61} along the line, bad health is 18.9 points more frequent at the bottom of the income ranking than at the top.
- [C is −0.28:]{C61} bad health is concentrated among people with low incomes.

[Both describe the same line. C is twice the variance of the ranks times the SII divided by the mean.]{C19} The five ranks have the variance 0.08, so C has the size 2 × 0.08 × 18.9 ÷ 10.9 = 0.28. It is a relative measure and belongs to the third definition of the RII.

The signs differ because the ranking starts at different ends. [For C, it is usual to begin with the worst off]{C3}, and an outcome that is more frequent among them gets a negative value. With this ranking, the SII would be −18.9 points as well.

## In short {#summary}

Has inequality in smoking become smaller? In points yes: the SII fell from 32 to 28. Relative to the level no: the RII of smoking rose from 4.0 to 6.0 on the log scale. The groups have kept their sizes, so the sizes explain nothing here.

Report the start of the ranking, the side of the outcome that you count, the definition of the RII, the model, the intervals, and the values and sizes of the groups.
