## Has the gap become smaller? {#question}

Two surveys, ten years apart, ask adults whether they smoke. Each education group contains a quarter of the population. The numbers are invented.

| Education | First survey | Second survey |
| :-- | --: | --: |
| highest | 12% | 6% |
| second | 20% | 13% |
| third | 28% | 20% |
| lowest | 36% | 27% |

Smoking has become rarer in every group. Has inequality become smaller as well? Decide now, and note your reason. The answer stands at the end.

The usual numbers contradict each other. The difference between the outer groups fell from 24 to 21 percentage points, and their ratio rose from 3.0 to 4.5. Both also leave out half of the population, the two groups in the middle. [The slope index and the relative index of inequality use all groups and their sizes.]{C20}

## From groups to ranks {#rank}

Imagine all adults in one line, from the highest to the lowest education. [Each group covers a stretch that is as wide as its share of the population. Its **rank** is the middle of this stretch, on a scale from 0 to 1.]{C2}

$$\text{rank} = \text{share of people in front} + \tfrac{1}{2} \cdot \text{own share}$$

In the example, the highest group covers the stretch from 0 to 0.25 and has the rank 0.125. The others follow with 0.375, 0.625 and 0.875. Nobody knows who stands first within a group, so the middle stands for all of its members.

:::check
In a country, 50 per cent of the people have a high, 30 a medium and 20 a low education. Which ranks do the three groups get?
+++
High: 0.50 ÷ 2 = 0.25. Medium: 0.50 in front plus 0.15 gives 0.65. Low: 0.80 in front plus 0.10 gives 0.90.
:::

:::pitfall Where does the ranking start?
Here, 0 is the top and 1 the bottom of the ranking. [The German KiGGS study does the same. The World Health Organization starts with the most disadvantaged group, also for the concentration index.]{C3} The other direction changes the sign of the slope index, and it turns a ratio of 5 into 1 ÷ 5 = 0.2. The inequality is the same, so look for the start of the ranking before you read a value.
:::

## The slope index {#slope}

![Shares of smokers of 12, 20, 28 and 36 per cent in four education groups. A line through the middles of the groups starts at 8 per cent at rank 0 and ends at 40 per cent at rank 1. The difference of 32 points is the slope index.](figures/line.svg)

The shares rise evenly, by 8 points for each 0.25 on the ranking. A line through them starts at 8 per cent and ends at 40 per cent.

[The **slope index of inequality** (SII) is the slope of this line. As the ranking runs from 0 to 1, the slope is also the difference between the values at both ends, in the unit of the outcome.]{C1}

$$\text{SII} = 40 - 8 = 32 \text{ percentage points}$$

In a sentence: "According to the line, the share of smokers is 32 percentage points higher at the very bottom of the education ranking than at the very top." The outer groups differ by only 24 points, because their middles lie 0.75 apart. The line continues to both ends.

Real shares rarely lie on a line. The line with the smallest squared distances is taken then, and [each group counts with its size]{C2}.

:::formal The slope by hand
With the share $p_j$ of group $j$, its rank $x_j$ and its value $y_j$:

$$\text{SII} = \frac{\sum_j p_j\,(x_j - \bar{x})(y_j - \bar{y})}{\sum_j p_j\,(x_j - \bar{x})^2}$$

The weighted mean of the ranks, $\bar{x}$, is always 0.5. The mean of the outcome, $\bar{y}$, is 24 here.

- Distances of the ranks from 0.5: −0.375, −0.125, 0.125, 0.375
- Distances of the shares from 24: −12, −4, 4, 12
- Numerator: 0.25 × (4.5 + 0.5 + 0.5 + 4.5) = 2.5
- Denominator: 0.25 × (0.1406 + 0.0156 + 0.0156 + 0.1406) = 0.0781
- SII = 2.5 ÷ 0.0781 = 32

The line passes through the mean at rank 0.5. So half of the SII lies on each side: 24 − 16 = 8 and 24 + 16 = 40.
:::

:::check
Five income groups of equal size. Obesity is 8 percentage points more frequent in the lowest than in the highest fifth, and the shares rise evenly. A report gives an SII of 10 points. Is this a mistake?
+++
No. The outer fifths have the ranks 0.1 and 0.9, so their middles are 0.8 apart. A rise of 8 points over 0.8 is a rise of 10 points over the whole ranking.
:::

## The relative index {#relative}

The **relative index of inequality** (RII) puts the gap in relation to the level. Three definitions share this name:

| Definition | In the example | Without inequality |
| :-- | :-- | --: |
| [Ratio of the values at both ends]{C4} | 40 ÷ 8 = 5.0 | 1 |
| [Ratio from a model on a log scale]{C6} | 4.0 | 1 |
| [SII divided by the mean]{C5} | 32 ÷ 24 = 1.33 | 0 |

The first says: at the very bottom, smoking is five times as frequent as at the very top. The second asks for the same ratio with another model: the line expects equal differences from step to step, the log scale equal ratios. On the original scale, this is a curve. The third compares the gap with the average: it amounts to 133 per cent of the mean.

An "RII of 1.4" therefore says little on its own. As a ratio, it means 40 per cent more at the bottom than at the top. As SII divided by the mean, it means a gap of 1.4 times the average, which is far more. Name the definition in every report.

Name also what you count. Among the people who do not smoke, the ends are 92 and 60 per cent. The SII keeps its size of 32 points, while the larger end is only 1.5 times the smaller one.

:::check
A study reports a mean of 15 per cent, an SII of 21 points and an RII of 1.4. Which definition was used?
+++
21 ÷ 15 = 1.4, so the SII was divided by the mean. The line goes from 15 − 10.5 = 4.5 to 15 + 10.5 = 25.5 per cent, and the ratio of these ends would be 5.7.
:::

## Which model? {#model}

With data on people, everyone gets the rank of the own group, and a regression with the rank as explanatory variable gives both indices. It can also contain age and sex, if they differ between the groups. For a yes/no outcome, three models are common:

| Model | SII | RII |
| :-- | :-- | :-- |
| Linear | coefficient of the rank | ratio of the ends |
| Log scale (log-binomial, or Poisson with robust standard errors) | difference of the predicted shares | $e^b$, with the coefficient $b$ of the rank |
| Logistic | difference of the predicted shares | ratio of the predicted shares |

"Predicted" means: at the ranks 0 and 1.

[A line expects an even rise, and for rare or very frequent outcomes it can leave the range from 0 to 100 per cent.]{C7} Close to zero, the ratio of its ends becomes arbitrary. [For the coverage of health services, Barros and Victora strongly advise the logistic model.]{C8} [In their example, measles vaccination in Nigeria, the ratio of the ends is 10.6 with a line and 6.4 with a logistic model.]{C9} [The KiGGS study takes the SII from a linear and the RII from a log-binomial model.]{C27} Both ways are defensible, and the methods section has to say which one was used.

:::pitfall The coefficient of a logistic model
In a logistic model, $e^b$ is an odds ratio. In the example it is 6.2, while the ratio of the shares is 4.0. [The odds ratio exaggerates the ratio of the shares if the outcome is frequent.]{C10} [Among men in South Korea, of whom more than half smoked, the ratio of the shares rose from 1.31 to 1.58 between 1999 and 2006. The odds ratio hardly moved, from 2.7 to 2.8.]{C11} So calculate the predicted shares at rank 0 and 1, and divide them.
:::

Data from a sample need confidence intervals. [Robust standard errors are advisable, because the model is an approximation.]{C12}

## Reading a trend {#trend}

Back to the two surveys. The second line runs from 2.5 to 30.5 per cent.

| | First survey | Second survey |
| :-- | --: | --: |
| SII, linear model | 32 points | 28 points |
| RII, ratio of the ends | 5.0 | 12.2 |
| RII, model on a log scale | 4.0 | 6.0 |

The gap in points has shrunk, and relative to the level it has grown. The lowest group gained most in points (9 against 6), the highest most in per cent (half against a quarter).

[When an outcome becomes rarer, the difference can shrink while the ratio rises. When it becomes more frequent, the difference can grow while the ratio falls. The measures then answer different questions.]{C13} [The choice between them contains a value judgement. For Barros and Victora, a ratio gives an idea of how unfair a situation is, a difference of the effort that closes the gap.]{C15} [Report both views with one measure each, and say how they moved together.]{C14}

:::check
An outcome falls by 30 per cent in every group, for example from 10 to 7 and from 40 to 28 per cent. What happens to both indices?
+++
All values are multiplied by 0.7, and so is the line. The SII falls by 30 per cent. The RII stays the same in all three definitions.
:::

## When the groups change their size {#sizes}

Education rises from one generation to the next. Suppose the four shares of smokers stay at 12, 20, 28 and 36 per cent, while the highest group grows from 25 to 40 per cent of the population and the lowest shrinks from 25 to 10. Nobody's group smokes more. The SII falls from 32 to 30 points, and the RII (ratio of the ends) rises from 5.0 to 6.3.

Experts disagree on what follows:

- [Wagstaff, Paci and van Doorslaer require an index to react to the sizes of the groups. Without this, comparisons over time or between countries can mislead.]{C16}
- [Renard and colleagues warn against both indices when the social structure changes, because more education can then look like more inequality.]{C17} [In their example with constant death rates, the RII rose by 31 per cent.]{C18}

In practice, [show the values and the sizes of all groups next to the indices]{C46}. Groups that are defined by the ranking itself, such as fifths of income, keep their size, so this problem does not arise.

## When to use them {#when}

Both indices need [groups with a natural order]{C20}, such as education, income or deprivation of the area. With two groups, difference and ratio are enough. [They also suit a broad audience, if they lead to the same conclusion as the indices.]{C47}

Look at the groups before you look at the index. [If only the lowest group lags behind, measures for this group fit. If only the highest is ahead, most people need them.]{C21} The indices do not tell these patterns apart. Look at the sizes, too: a small group hardly moves the line, however far behind it is.

:::formal Relation to the concentration index
[The concentration index $C$ contains the third definition of the RII: with the variance $\sigma_x^2$ of the ranks and the mean $\mu$ of the outcome,]{C19}

$$C = 2\,\sigma_x^2 \cdot \frac{\text{SII}}{\mu}$$

For the example, the variance is 0.0781 (the denominator above), so $C$ = 2 × 0.0781 × 1.33 = 0.21. Ranked from the worst off, as is usual for $C$, the sign is negative: −0.21. With a rank of its own for everybody, the variance is $\tfrac{1}{12}$, and $C$ is a sixth of SII ÷ mean.
:::

## In short {#summary}

Has inequality in smoking become smaller? In points yes: the SII fell from 32 to 28. Relative to the level no: the RII rose from 5.0 to 12.2, or from 4.0 to 6.0 in a model on a log scale. The sizes of the groups have not changed, so they explain nothing here. A report that gives only one of the two answers takes sides without saying so.

For your own analysis: order the groups, calculate the ranks, look at the group values, choose the model, and take difference and ratio at the ranks 0 and 1. Report the start of the ranking, the definition of the RII, the intervals and the sizes of the groups.
