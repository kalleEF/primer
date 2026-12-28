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
Two simple measures point in opposite directions. The difference between the outer groups fell from 24 to 21 percentage points, while their ratio rose from 3.0 to 4.5. The section "In short" answers the question.
:::

## Why measure a whole gradient? {#motivation}

Differences in health can run through a whole society, step by step along the social ladder, and so can differences in health care. [In Nigeria in 2008, 75 per cent of the children from the richest fifth were vaccinated against measles. In the next fifths, it was 58, 41 and 28 per cent, and in the poorest 17.]{C9} This pattern is a social gradient. Has it become flatter since then? Is it steeper than in a neighbouring country?

To answer such questions, we need a number for the whole gradient. The difference and the ratio of the outer groups are the natural start, and every report should show them. However, they leave out everybody in the middle: half of the population in the two surveys above, and 60 per cent in the example from Nigeria. They also do not notice how large the groups are: a lowest group with 2 per cent of the people counts as much as one with 40.

[The slope index and the relative index of inequality use all groups and their sizes.]{C20} [This is what Wagstaff, Paci and van Doorslaer demanded of a good measure in 1991. The slope index passed their test, also when it is divided by the mean as a relative index, and so did the [concentration index](primer:concentration-index). The gap between the outer groups failed it.]{C16} Today, [the Office for National Statistics uses the slope index for the gap in life expectancy in England]{C31}, and [the KiGGS study follows the health of children in Germany with both.]{C27} [Public health researchers tend to prefer them, while economists often take the concentration index.]{C57}

The difficult part begins when we compare two years or two countries. You will calculate both indices and choose a model that fits your outcome. Then we can answer the question about the two surveys: has inequality in smoking become smaller?

## From groups to ranks {#rank}

:::skip
Skip this section if you can give the ranks of three education groups that hold 50, 30 and 20 per cent of the people.
:::

To use all groups, we first need a common scale on which each of them has its place. Imagine all adults in one line, from the highest to the lowest education. [Each group covers a stretch that is as wide as its share of the population. Its **rank** is the middle of this stretch, on a scale from 0 to 1.]{C2}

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

:::skip
Skip this section if you can calculate the slope index of three groups with different sizes, and the values at both ends of the line.
:::

Every group now has a place between 0 and 1. So we can draw how smoking changes along this scale:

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

Real shares rarely lie on a line. Then the line with the smallest squared distances is taken, and [each group counts with its size]{C2}. Group $j$ has the share $p_j$ of the population, the rank $x_j$ and the value $y_j$. The mean of the outcome is $\bar{y}$, the mean of the ranks always 0.5:

$$\text{SII} = \frac{\sum_j p_j\,(x_j - 0.5)(y_j - \bar{y})}{\sum_j p_j\,(x_j - 0.5)^2}$$

:::example The slope by hand
In an older generation, the same four shares of smokers belong to groups of 10, 20, 30 and 40 per cent of the people. The mean is $\bar{y}$ = 0.1 × 12 + 0.2 × 20 + 0.3 × 28 + 0.4 × 36 = 28.

| Group | Share | Rank | Rank − 0.5 | Value − 28 | Part of the numerator | Part of the denominator |
| :-- | --: | --: | --: | --: | --: | --: |
| highest | 0.1 | 0.05 | −0.45 | −16 | 0.72 | 0.02025 |
| second | 0.2 | 0.20 | −0.30 | −8 | 0.48 | 0.01800 |
| third | 0.3 | 0.45 | −0.05 | 0 | 0 | 0.00075 |
| lowest | 0.4 | 0.80 | 0.30 | 8 | 0.96 | 0.03600 |
| sum | 1 | | | | 2.16 | 0.07500 |

The first group contributes 0.1 × (−0.45) × (−16) = 0.72 to the numerator and 0.1 × 0.45² = 0.02025 to the denominator. The result is SII = 2.16 ÷ 0.075 = 28.8 points.
:::

:::check
Three groups hold 50, 30 and 20 per cent of the people, so their ranks are 0.25, 0.65 and 0.90. In these groups, 10, 20 and 30 per cent smoke. Calculate the SII.
+++
1. Mean: 0.5 × 10 + 0.3 × 20 + 0.2 × 30 = 17.
2. Numerator: 0.5 × (−0.25) × (−7) + 0.3 × 0.15 × 3 + 0.2 × 0.40 × 13 = 0.875 + 0.135 + 1.040 = 2.05.
3. Denominator: 0.5 × 0.25² + 0.3 × 0.15² + 0.2 × 0.40² = 0.07.
4. SII = 2.05 ÷ 0.07 = 29.3 points.
:::

:::formal Two remarks on the slope (optional, 1 minute)
- Share times distance from 0.5 is the pull of a group on the line: 0.1 × 0.45 = 0.045 for the highest group, and only 0.3 × 0.05 = 0.015 for the third, although it is three times as large. Groups near the ends pull hard.
- Some texts write $y_j$ in place of $y_j - \bar{y}$. The result is the same, because the weighted distances of the ranks from 0.5 add up to 0.
:::

## The relative index {#relative}

:::skip
Skip this section if you know three definitions of the relative index, what each gives without inequality, and what changes if you count the people without the outcome.
:::

In the first survey, the slope index is 32 points. Is this much? One way to judge it is to ask how frequent smoking is in the first place. The SII describes **absolute** inequality, in the unit of the outcome, and leaves this aside. The **relative index of inequality** (RII) puts the gap in relation to the level. Three definitions share this name:

| Definition | In the example | Without inequality |
| :-- | :-- | --: |
| [Ratio of both ends of the line (Kunst and Mackenbach)]{C4} | 40 ÷ 8 = 5.0 | 1 |
| [Ratio of both ends in a model on a log scale]{C6} | 4.0 | 1 |
| [SII divided by the mean (Pamuk)]{C5} | 32 ÷ 24 = 1.33 | 0 |

The first says: at the very bottom, smoking is five times as frequent as at the very top. The second takes a curve (next section). The third says: the gap is 1.33 times the average.

An SII below 0 or a ratio below 1 has one of two reasons:

- The outcome is less frequent at the bottom. For not smoking, the line falls from 92 to 60 per cent: the SII is −32 points and the RII 60 ÷ 92 = 0.65, far closer to 1 than the 5.0 of smoking. [A relative measure depends on which side of the outcome is counted]{C56}, so name the side.
- [The ranking starts at the bottom.]{C3} For smoking, the SII is then −32 points and the RII 8 ÷ 40 = 0.2, the reciprocal of 5.

:::check
A study reports a mean of 15 per cent, an SII of 21 points and an RII of 1.4. Which definition was used?
+++
21 ÷ 15 = 1.4, so the SII was divided by the mean. The line of this study runs from 15 − 10.5 = 4.5 to 15 + 10.5 = 25.5 per cent, a ratio of 5.7.
:::

## Which model? {#model}

:::skip
Skip this section if you can say which model suits rare, medium and frequent outcomes, and how both indices follow from a logistic model.
:::

So far, a table with four shares was enough. In a study of your own, you have data on single people. You also want an interval, a comparison at equal age, and a model that fits the outcome. A regression gives all of this. Each person gets the rank of their group. A regression on the rank then predicts a share for the top (rank 0) and one for the bottom (rank 1), and both indices follow from these two shares. For a yes/no outcome, three models are common:

| Model | Expects from step to step | Top and bottom | SII | RII |
| :-- | :-- | :-- | --: | --: |
| Linear | equal differences | 8.0% and 40.0% | 32.0 = $b$ | 5.0 |
| Log scale (Poisson) | equal ratios | 11.2% and 44.4% | 33.2 | 4.0 = $e^b$ |
| Logistic | equal ratios of the odds | 10.6% and 42.4% | 31.8 | 4.0 |

The coefficient $b$ of the rank gives an index directly in two cases: in the linear model, $b$ is the SII, and on a log scale, $e^b$ is the RII. The logistic model needs both predicted shares. The log scale comes from a Poisson regression, which only serves to draw a curve with equal ratios here.

![The four shares of smokers with the fitted line and the dashed curve of the model on a log scale. The line runs from 8.0 to 40.0 per cent, the curve from 11.2 to 44.4 per cent. They lie close together at the four groups and part at both ends.](figures/models.svg)

The SII hardly depends on the model here. The RII does, because its denominator is small: 8.0 or 11.2.

**Which model fits?** Look at the predicted top and bottom first. [A line can leave the range from 0 to 100 per cent if the outcome is rare or very frequent.]{C7} [A curve on a log scale stays above 0, but it can pass 100 per cent.]{C48} Only the logistic model always stays in the range. Then see how far each group lies from the model: a line with possible ends can still miss one.

- **Shares far from 0 and 100 per cent:** all three.
- **Rare, or one end close to 0:** log scale or logistic for the RII, because the ratio of a line would rest on a tiny number.
- **Frequent, or one end close to 100 per cent:** logistic.

The SII of a line stays usable as long as both ends are possible shares. [The KiGGS study takes the line for the SII and the log scale for the RII.]{C27} [For the coverage of health services, Barros and Victora strongly advise the logistic model for both.]{C8}

:::check
Which models would you consider for shares around 0.5, 25 and 95 per cent?
+++
- 0.5: log scale or logistic, because a line could end below 0.
- 25: all three.
- 95: logistic, because the others can pass 100 per cent.
:::

:::pitfall The coefficient of a logistic model
In a logistic model, $e^b$ is an odds ratio. In the example it is 6.2, while the ratio of the shares is 42.4 ÷ 10.6 = 4.0. [The odds ratio exaggerates the ratio of the shares if the outcome is frequent.]{C10} So calculate the shares at the ranks 0 and 1, and divide them. [Some articles publish the odds ratio under the name RII.]{C11}
:::

:::formal Poisson, standard errors, age, and a tip for figures
**Why Poisson, although nothing is counted?** [The log-binomial model is made for yes/no data and works on a log scale, but its calculation can fail with a continuous variable such as the rank. A Poisson model draws the same kind of curve. It assumes the variance of counts, which is too large for yes/no data, so its intervals would be too wide.]{C10} Robust standard errors correct this.

**What do robust standard errors do?** They take the variance from the data and no longer from the model. [They are advisable for both indices, because every model is only an approximation of the real shares.]{C12}

**What if the groups differ in age?** Put age into the model. In the linear model and on the log scale, the coefficient of the rank is still all you need. In a logistic model, the shares now depend on age as well. [Predict everybody's share at rank 0 and again at rank 1, and compare the two averages.]{C49} The primer on [g-computation](primer:g-computation) explains the idea. The R package survey does it in one step. The model contains age only, and the function adds the rank:

```r
model <- svyglm(smoker ~ age, design,
  family = quasibinomial())
ends <- svypredmeans(model, ~rank, predictat = c(0, 1))
ends  # 0 is the top, 1 the bottom

# SII, and RII on the log scale, each with its interval
SII <- svycontrast(ends, quote(`1` - `0`))
log_RII <- svycontrast(ends, quote(log(`1` / `0`)))
c(coef(SII), confint(SII, df = degf(design)))
exp(c(coef(log_RII), confint(log_RII, df = degf(design))))
```

**How to draw ratios?** [On a logarithmic axis, 2 and 0.5 lie equally far from 1, so draw relative indices there.]{C50}
:::

## Reading a trend {#trend}

:::skip
Skip this section if you can explain how the slope index can fall while the relative index rises, and what the product of year and rank says in a linear model and on a log scale.
:::

We now have two indices and a model for each, so we can take up the question from the beginning: has the gap become smaller? In the second survey, the straight line runs from 2.5 to 30.5 per cent, and the curve on a log scale from 6.0 to 35.8.

| | First survey | Second survey |
| :-- | --: | --: |
| SII, linear model | 32 points | 28 points |
| RII, ratio of both ends of the line | 5.0 | 12.2 |
| RII, model on a log scale | 4.0 | 6.0 |

Absolute inequality has shrunk, relative inequality has grown. In points, the share fell most in the lowest group: by 9, against 6 in the highest. In per cent, it fell most in the highest group: by a half, against a quarter in the lowest. The line now starts close to 0, so its ratio reacts to every tenth of a point. The ratio of the log scale is steadier.

[When an outcome becomes rarer, the difference can shrink while the ratio rises. When it becomes more frequent, the difference can grow while the ratio falls. Both are right, because they describe two sides of the same change.]{C13} [The choice between them contains a value judgement. For Barros and Victora, a ratio gives an idea of how unfair a situation is, and a difference shows how much effort it takes to close the gap.]{C15} [Report both views, and say how they moved together.]{C14}

**Is a change larger than chance?** [Studies put both years into one model and add the product of year and rank, an interaction.]{C59} The ranks are calculated within each year. For our two surveys, the linear model has four coefficients: the first line starts at 8 and rises by 32, the second one starts 5.5 lower, and its rise is 4 smaller. This −4 is the coefficient of the product, the difference between the two slope indices. The model on a log scale has a coefficient of its own for the product, here 0.41. As $e^{0.41} = 1.5$, it stands for the ratio of the two relative indices, 6.0 ÷ 4.0. The interval of the product answers the question.

:::check
An outcome falls by 30 per cent in every group. What happens to both indices?
+++
All values are multiplied by 0.7, and so are both ends. The SII falls by 30 per cent, the RII stays the same.
:::

## When the groups change their size {#sizes}

:::skip
Skip this section if you can say why both indices change when more people reach a high education, although the share of smokers in each group stays the same.
:::

Both indices can also move although the outcome has not changed in any group, because the groups have changed their size. Education rises from one generation to the next. Suppose the four shares of smokers stay the same, while the highest group grows from 25 to 40 per cent of the population and the lowest shrinks from 25 to 10. Still, the SII falls from 32 to 30 points, and the RII of the line rises from 5.0 to 6.3.

The ranks are the reason. The middle of the highest group moves from 0.125 to 0.2. The line reaches the 12 per cent of this group later, so it starts lower, at 5.6 in place of 8.0 per cent.

Experts disagree on what follows:

- [Wagstaff, Paci and van Doorslaer require an index to react to the sizes of the groups. Without this, comparisons over time or between countries can mislead.]{C16}
- [Renard and colleagues warn against both indices when the social structure changes, because more education can then look like more inequality.]{C17}

In practice, [show the values and the sizes of all groups next to the indices]{C46}. To see what the sizes explain, calculate each year with the group sizes of the other as well, and give both results.

:::check
In a third survey, the four shares are the same once more, but the groups hold 10, 20, 30 and 40 per cent of the people, from the highest to the lowest. Is the RII of the line larger or smaller than 5.0?
+++
Smaller. The middle of the highest group lies at 0.05, so the line starts higher, at 13.6 per cent. It ends at 42.4 per cent. The SII is 28.8 points, and the RII is 42.4 ÷ 13.6 = 3.1.
:::

## When to use them {#when}

:::skip
Skip this section if you can name two patterns that both indices hide, and three cases in which other measures fit better.
:::

When are the two indices the right choice? Both need three or more [groups with a natural order]{C20}, such as education, income or [deprivation of the area](primer:area-deprivation). [They also work if every person has a rank of their own, as with income in euros.]{C57} Other measures fit in three cases:

- Two groups: difference and ratio.
- Groups without an order, such as regions: [for example the mean difference from the average of the population.]{C51}
- Readers without training in statistics: [difference and ratio of the outer groups, if they lead to the same conclusion.]{C65}

Look at the groups before you look at the index. [If only the lowest group lags behind, programmes for this group fit. If only the highest is ahead, most people need support.]{C21} The indices do not tell these patterns apart.

:::check
Five income groups of equal size. In region A, 6, 10, 14, 18 and 22 per cent have a disease, in region B 10, 10, 10, 10 and 30. The mean is 14 per cent and the SII 20 points in both. Which programme would you choose for each region?
+++
In A, most people need support, and more towards the bottom. In B, only the lowest group lags behind, so a programme for this group fits. Only the values of the groups show the difference.
:::

[Groups near the ends of the ranking have most influence on the line]{C52}, so even a small one counts. Suppose the lowest of four groups holds only 5 per cent of the people, and 24 points more smoke there than in the others. The SII is 7.6 points. With four equal groups, it would be 28.8. So the index hides how far behind a small group is.

## In short {#summary}

Has inequality in smoking become smaller? In points yes: the SII fell from 32 to 28. Relative to the level no: the RII of smoking rose from 4.0 to 6.0 on the log scale. The groups have kept their sizes, so the sizes explain nothing here.

Report the start of the ranking, the side of the outcome that you count, the definition of the RII, the model, the intervals, and the values and sizes of the groups.

## Its sister, the concentration index {#concentration-index}

:::skip
Skip this section if you can turn a slope index into a concentration index, and know why their signs can differ.
:::

In articles from health economics, you will often find another index in place of these two. [Economists often prefer the [concentration index](primer:concentration-index) C.]{C57} It asks how strongly an outcome is concentrated at one end of the ranking. [In 2024, these shares of people in Germany aged 16 or older rated their health as bad or very bad:]{C60}

| Income fifth | Richest | 2nd | 3rd | 4th | Poorest | Mean |
| :-- | --: | --: | --: | --: | --: | --: |
| Rank | 0.1 | 0.3 | 0.5 | 0.7 | 0.9 | |
| Bad or very bad health, % | 4.2 | 6.9 | 10.0 | 13.5 | 19.8 | 10.9 |

- [The SII is 18.9 points:]{C61} along the line, bad health is 18.9 points more frequent at the bottom of the income ranking than at the top.
- [C is −0.28:]{C61} bad health is concentrated among people with low incomes. [C lies between −1 and 1, and it is 0 without any inequality.]{C66} Like the SII, it is also 0 if deviations in both directions cancel.

[Both describe the same line. C is twice the variance of the ranks times the SII divided by the mean.]{C19} The third definition of the RII, SII divided by the mean, gives 18.9 ÷ 10.9 = 1.73 here. The five ranks have the variance 0.08, so C has the size 0.16 × 1.73 = 0.28. The primer on the [concentration index](primer:concentration-index) explains C.

The signs differ because the ranking starts at different ends. [For C, it is usual to begin with the worst off]{C3}, and an outcome that is more frequent among them gets a negative value. With this ranking, the SII would be −18.9 points as well.
