## One gap, three headlines {#question}

A town examines the teeth of its children when they start school. It compares children whose parents have a low education with children whose parents have a high one. The numbers are invented.

| Children with tooth decay | 2005 | 2025 |
| :-- | --: | --: |
| Parents with low education | 40% | 24% |
| Parents with high education | 20% | 8% |

Three newspapers read the same report. "The gap has shrunk", writes the first. "The gap has grown", writes the second. "Healthy teeth are now shared more equally", writes the third.

:::check
Which of the three is wrong? Look for the calculation behind each headline before you open the answer.
+++
None of them. The gap fell from 20 to 16 percentage points. The ratio rose from 40 ÷ 20 = 2 to 24 ÷ 8 = 3. For children with healthy teeth, the ratio came closer to 1: from 60 ÷ 80 = 0.75 to 76 ÷ 92 = 0.83. The section "In short" says what the town should report.
:::

## Why one number is not enough {#motivation}

[Reducing inequalities in health between social groups is one of the great challenges for public health, even in the welfare states of Europe.]{C1} Social epidemiologists want to know how large such a gap is, and whether it closes. Governments want to know it as well: [in 1985, the World Health Organization set the target to reduce health inequalities by 25 per cent, and several European countries adopted targets of their own.]{C1} But 25 per cent of what? As soon as somebody has to answer, a choice begins that sounds technical and decides about success or failure.

Johan Mackenbach and colleagues (2016) show how much depends on it. They followed eleven European populations. [Between the early 1990s and the late 2000s, deaths became rarer among people with low and with high education almost everywhere. The difference between the two groups shrank in several countries, by up to 35 per cent and mainly among men. The ratio grew almost everywhere.]{C2} Were these two decades a success? One reader sees fewer additional deaths among people with little education, another sees that those with much education gained more in proportion.

Both readers are right, but many articles tell only one half. Nicholas King and colleagues (2012) counted. [Of 344 articles on social inequalities in health in leading journals of the year 2009, 75 per cent gave only relative measures, 18 per cent only absolute ones, and 7 per cent both.]{C3} [Almost half of those with relative measures alone did not even say how frequent the disease was, so nobody could work out the other half.]{C4}

You will learn to calculate both measures with their intervals, to foresee when they part, and to word a result that holds from both sides. This is the ground on which the other methods of this section stand. The [slope and relative index of inequality](primer:slope-and-relative-index-of-inequality) and the [concentration index](primer:concentration-index) extend the two measures to many groups, and the question "absolute or relative?" returns in each of them.

## Difference and ratio {#measures}

:::skip
Skip this section if you can say, for groups with 24 and 8 per cent, what the difference and the ratio are, which unit each has, and which value means "no inequality".
:::

There are two natural ways to compare two numbers: subtract one from the other, or divide one by the other.

[The **difference** is an absolute measure. It keeps the unit of the outcome, and it is 0 if there is no inequality.]{C5} In 2025, it is 24 − 8 = 16 percentage points. In a sentence: "Of 100 children from families with low education, 16 more have tooth decay than of 100 children from families with high education." The difference counts children.

[The **ratio** is a relative measure. It has no unit, and it is 1 if there is no inequality.]{C6} In 2025, it is 24 ÷ 8 = 3: tooth decay is three times as frequent among children of parents with low education. The ratio compares chances, whatever their size.

Many texts give the ratio as a percentage. A ratio of 3 means "200 per cent more", because the 100 per cent of the other group are part of it. A ratio of 1.25 means "25 per cent more". This is easy to confuse with percentage points, so name the unit each time.

Two decisions come before the calculation, and a report has to state them.

**Who is compared with whom?** [With ordered groups, it is usual to compare the most and the least advantaged ones.]{C7} In formulas, $p_1$ stands for the group that is worse off and $p_0$ for the other one. If you divide the high by the low group, the ratio is 1/3 in place of 3. [Both are equally far from 1, because a ratio multiplies: 2 has the same size as 0.5.]{C6} This primer always takes the worse-off minus or divided by the better-off group. For an illness, a positive difference and a ratio above 1 then mean more of it among people with less education.

**What is counted?** Shares of ill people, deaths per 100,000 people and year, or years of life all allow a difference. A ratio also needs a true zero: the value 0 has to mean "nothing there". Nobody would divide two temperatures in degrees Celsius.

:::check
In a country, 5 per cent of adults with high income and 6 per cent of those with low income cannot pay for a dentist. In another country, it is 20 and 24 per cent. Compare the two countries with both measures.
+++
The ratio is 1.2 in both. The difference is 1 percentage point in the first country and 4 points in the second. Of 100 people with low income, four times as many are affected beyond the level of the others in the second country as in the first, although the relative gap is the same.
:::

## Why the two part {#level}

:::skip
Skip this section if you can say without a calculation what happens to both measures when a disease falls by a half in every group, and when it falls by 5 points in every group.
:::

How can the same gap shrink and grow? The answer lies in the level. Both measures use the same two numbers, but each treats a change in its own way.

- If both groups fall by the same number of points, the difference stays and the ratio rises. From 24 and 8 per cent to 20 and 4, the difference remains 16, while the ratio jumps from 3 to 5.
- If both groups fall by the same percentage, the ratio stays and the difference shrinks. From 24 and 8 to 12 and 4, the ratio remains 3, while the difference is halved.

Between these two cases lies a wedge in which the difference falls and the ratio rises. The figure shows it for the town. Each point stands for one year: the group with high education on the horizontal axis, the group with low education on the vertical one.

![A map with the share of children with tooth decay among parents with high education on the horizontal axis and with low education on the vertical axis. The year 2005 lies at 20 and 40 per cent, the year 2025 at 8 and 24. A straight line through the first point runs parallel to the diagonal: on it, the difference is 20 points. Another line runs from the origin through the first point: on it, the ratio is 2. The second point lies in the wedge between the two lines, where the difference is smaller and the ratio is larger.](figures/map.svg)

Along the line parallel to the diagonal, the difference is always 20 points. Along the line through the origin, the ratio is always 2. Below the first line, the difference is smaller than in 2005, and above the second one, the ratio is larger. The town has moved into the wedge between the two lines, and so did many countries of the European study.

[For two groups that both improve, there is a simple rule. The ratio rises if the percentage decline is smaller in the group that is worse off. The difference falls if the decline in points is larger in that group.]{C8} The town meets both conditions. The group with low education fell by 16 points or 40 per cent, the group with high education by 12 points or 60 per cent. Because the first group started from a higher level, it could gain more in points and still less in per cent.

:::check
A disease rises in both groups: from 10 to 15 per cent among people with high education, and from 20 to 27 among those with low education. What do both measures say?
+++
The difference grows from 10 to 12 points, the ratio falls from 2.0 to 1.8. This is the same wedge in the other direction. [When an outcome becomes more frequent in both groups, the difference can grow while the ratio shrinks.]{C10}
:::

[If one group improves while the other gets worse, the two measures agree]{C9}, as long as the same group stays worse off. And the pattern is a tendency and no law. [Tanja Houweling and colleagues (2007) compared 43 countries with low and middle incomes. The ratio tended to be larger where an outcome was rarer. Still, there were countries with comparatively few deaths of children and a small ratio.]{C35} So a rising ratio is no automatic price of progress.

:::pitfall The baseline that nobody mentions
"The risk is twice as high" sounds the same for 40 against 20 per cent and for 2 against 1 in 100,000. In the first case, 20 of 100 people more are ill, in the second 1 of 100,000. Always give the level of at least one group next to a ratio.
:::

## The ill or the healthy? {#side}

:::skip
Skip this section if you can say what happens to both measures when you count the healthy, and why a ratio of 3 is impossible at 40 per cent.
:::

The third newspaper counted healthy teeth. For the difference, this changes nothing but the sign: 76 − 92 is −16 points. The ratio, however, becomes another number. For tooth decay, it moved away from 1, from 2.0 to 3.0. For healthy teeth, it moved towards 1, from 0.75 to 0.83.

The reason is again the level. A gap of 16 points is large compared with 8 per cent and small compared with 92. [For an outcome with two sides, such as ill and healthy, a relative measure depends on the side that is counted. Choosing a side is therefore a judgement: is the aim less illness or more health?]{C11} [Houweling and colleagues warn against choosing the side by habit. Each describes another aspect of reality, and it can be useful to show both.]{C12}

The level also sets limits. If 40 per cent of the better-off group have a disease, the ratio can never exceed 100 ÷ 40 = 2.5. [At a very high level, a small ratio is unavoidable and therefore no success. A small difference is unavoidable at a very low and at a very high level.]{C13}

:::check
In region A, 95 per cent of children from rich and 90 per cent of children from poor families are vaccinated. In region B, it is 60 and 50 per cent. Which region has the larger relative inequality? Answer once for the vaccinated and once for the unvaccinated children.
+++
Poor divided by rich, as always in this primer. Vaccinated: 90 ÷ 95 = 0.95 in A and 50 ÷ 60 = 0.83 in B. The second lies further from 1, so B has the larger inequality. Unvaccinated: 10 ÷ 5 = 2.0 in A and 50 ÷ 40 = 1.25 in B, so now it is A. The difference is 5 points in A and 10 points in B on either side.
:::

## How sure is the gap? {#intervals}

:::skip
Skip this section if you can calculate an interval for a difference and for a ratio from two shares and their standard errors, and know how to test whether a gap has changed.
:::

The town examines all children. Most studies see a sample, so both measures need an interval. All you need is the share and its standard error (SE) for each group. For a simple random sample of $n$ people with the share $p$, it is $\text{SE} = \sqrt{p\,(1 - p) / n}$. For a rate that rests on $D$ cases, it is about the rate divided by $\sqrt{D}$.

For the difference, [the squared standard errors add up, if the two groups were sampled independently of each other]{C20}:

$$\text{SE}_\text{difference} = \sqrt{\text{SE}_1^2 + \text{SE}_0^2}$$

A ratio cannot fall below 0, but it can lie far above 1, so an interval of the same width on both sides would not fit. [The usual way is to calculate on the logarithmic scale and to return at the end.]{C14} There, the squared relative errors add up:

$$\text{SE}_{\log \text{ratio}} = \sqrt{\left(\frac{\text{SE}_1}{p_1}\right)^2 + \left(\frac{\text{SE}_0}{p_0}\right)^2}$$

:::example Both intervals for a sample
Suppose the 24 and 8 per cent of 2025 come from samples of 500 children in each group. The standard errors are $\sqrt{0.24 \times 0.76 / 500}$ = 0.0191 and $\sqrt{0.08 \times 0.92 / 500}$ = 0.0121.

- Difference: 16 points. SE = $\sqrt{0.0191^2 + 0.0121^2}$ = 0.0226, or 2.26 points. The 95 per cent interval is 16 ± 1.96 × 2.26, from 11.6 to 20.4 points.
- Ratio: 3. SE of its logarithm = $\sqrt{(0.0191/0.24)^2 + (0.0121/0.08)^2}$ = 0.171. The logarithm of 3 is 1.099, so the interval on this scale is 1.099 ± 1.96 × 0.171, from 0.764 to 1.434. The exponential function leads back: from 2.1 to 4.2.
:::

The interval of the ratio reaches further above 3 than below. On the logarithmic scale, both sides are equal, and the way back stretches the upper one.

**Has the gap changed?** Two intervals side by side do not answer this question. [Even if they overlap, the change can be larger than chance.]{C15} The change has an interval of its own. For the difference, it is the difference of the two differences, here 16 − 20 = −4 points, and its squared standard error is the sum of both squared standard errors. For the ratio, it is the ratio of the two ratios, here 3 ÷ 2 = 1.5, calculated on the logarithmic scale in the same way. In the practice, a regression with the product of group and year gives the change with its interval: one for the difference, and one on the logarithmic scale for the ratio. All this holds for two separate samples. If the same people are asked twice, as in a panel, the years are not independent.

:::check
A study reports a ratio of 1.8 in 2010 (95 per cent interval 1.5 to 2.2) and of 2.3 in 2020 (1.9 to 2.8). Is this enough to say that relative inequality has grown?
+++
No. You need the ratio of both ratios, 2.3 ÷ 1.8 = 1.28, and its interval. A published interval gives you the standard error: it reaches 1.96 standard errors to each side, so the distance of its limits on the logarithmic scale is 3.92 of them. For 2010, this is (ln 2.2 − ln 1.5) ÷ 3.92 = 0.098, for 2020 (ln 2.8 − ln 1.9) ÷ 3.92 = 0.099. Together, they give √(0.098² + 0.099²) = 0.139, and the interval of 1.28 runs from 0.97 to 1.68. It contains 1, so the data also fit a ratio that has not changed.
:::

## What two groups leave out {#groups}

:::skip
Skip this section if you can name four things that a comparison of the two outer groups hides, and a method that uses all groups.
:::

So far, each comparison had two groups. They are easy to explain, and this is their strength. A society, however, has more than two groups, and its groups differ in more than one way.

- **The middle disappears.** Tooth decay among children of parents with medium education may be close to the lower or to the upper group. The two outer numbers do not tell.
- **Sizes disappear.** Five additional ill people among 100 weigh more if the group holds half of the population than if it holds a twentieth.
- **Groups change.** [In the European study, the share of people with low education fell strongly over the two decades. A group that has become small can stand for a more extreme position than before.]{C16} Part of a growing gap may then come from who is left in the group.
- **Age hides behind the groups.** Adults with low education are often older, because they went to school when fewer people reached a high level. Part of a gap can then come from age alone. Compare people of similar age, or use [rates that are standardised for age](primer:age-standardisation).

Therefore, show the values and the sizes of all groups in a table, and choose the two groups because of the question, before you have seen the result. Groups without an order, such as regions, have no top and no bottom. There, name a reference that everybody understands, such as the whole population. If you want one number for the whole gradient, take the [slope and the relative index of inequality](primer:slope-and-relative-index-of-inequality), which use all groups and their sizes. For [areas ranked by deprivation](primer:area-deprivation), many reports compare the outer fifths, and the same limits apply.

:::check
A report on smoking is planned. The survey has five levels of education, and so far you only know their sizes. Which two groups do you compare, and why? Decide before you open the answer.

| Education | Share of the adults |
| :-- | --: |
| No certificate | 4% |
| Lower school certificate | 26% |
| Vocational training | 40% |
| Upper school certificate | 12% |
| Degree | 18% |
+++
The shares of smokers are, from the first to the last row, 45, 36, 28, 22 and 14 per cent. One good plan joins the two lowest levels, because 4 per cent are few, and compares them with the degree. The joined group has (4 × 45 + 26 × 36) ÷ 30 = 37.2 per cent smokers. The difference is 23.2 points and the ratio 2.7. The largest gap is the one between no certificate and degree: 31 points and a ratio of 3.2. It is just as true, but it describes 22 per cent of the adults, and whoever searches for the largest pair will also find those that are large by chance. A report should name the groups, their sizes and the reason for the choice.
:::

## Which of the two matters? {#choice}

:::skip
Skip this section if you can give the best argument for the absolute and for the relative view, and say what a report needs so that readers can judge themselves.
:::

If both are right, which one should a government look at? This is a question of values, and data cannot settle it.

- **For the absolute view:** [Mackenbach and colleagues (2016) argue that the additional deaths affect people's lives, while the ratio may describe an event that is becoming ever rarer.]{C17} A shrinking difference is then worth something even if the ratio rises.
- **For the relative view:** [Moonesinghe and Beckles (2015) see a use for both. Absolute measures show whether a gap is being reduced. If the goal is that it disappears, relative ones may be more useful: when an outcome declines, a gap can only disappear if the relative one shrinks as well.]{C18}

The two arguments answer different questions. How many people could be helped? This is a question for the difference. How unequal are the chances? This is one for the ratio. [Reporting guidelines and the WHO handbook recommend giving both]{C19}, and [Houweling and colleagues add that the level belongs to them, because both measures depend on it.]{C34}

:::pitfall Choosing after the result
With two measures and two sides of the outcome, almost every trend allows a good and a bad headline. Fix the measures, the groups and the side in the protocol. Then report both views, also the one that does not fit the story.
:::

## In short {#summary}

What should the town report? "Between 2005 and 2025, tooth decay became rarer in both groups. It fell from 40 to 24 per cent if the parents had a low education, and from 20 to 8 per cent if they had a high one. The difference fell from 20 to 16 percentage points. Relative to the level, the gap grew: tooth decay was twice as frequent in the first group in 2005 and three times as frequent in 2025."

| | Difference | Ratio |
| :-- | :-- | :-- |
| Question | How many more of 100 are affected? | How many times as frequent is it? |
| No inequality | 0 | 1 |
| Both groups fall by the same points | stays | rises |
| Both groups fall by the same percentage | falls | stays |
| Counting the healthy | only the sign changes | another number |
| Interval | on the original scale | on the logarithmic scale |

With a sample, add the intervals, the interval of the change, and the values and sizes of all groups.
