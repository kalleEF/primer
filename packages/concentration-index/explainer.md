In one country, 20 per cent of the poorest fifth and 60 per cent of the richest fifth take part in a free screening test. In a second country, every group reaches 10 points more: 30 and 70 per cent. Which country is more unequal? Make a guess. The concentration index gives a single number, yet three careful researchers could give three answers.

## Why put inequality into one number? {#motivation}

In social epidemiology, we often want to know how health differs between social groups. That it does is rarely in doubt: [in Germany, 20 per cent of people in the poorest income fifth rated their health as bad or very bad in 2024, compared with 4 per cent in the richest.]{C80} The harder questions come next. Is the gap growing? Is it wider here than in the Netherlands? Did a new programme reach poorer people as well as richer ones?

To answer them, we need a measure that can be compared between years, countries and outcomes. The obvious first choice is the gap between the poorest and the richest group. It is easy to explain and belongs in every report. However, [it uses two groups only.]{C59} With income fifths, it says nothing about the 60 per cent of people in between.

Several summary measures therefore use the whole ranking from poor to rich. [In 1991, Wagstaff, Paci and van Doorslaer examined the measures of inequality in health that were in use, among them the gap between the outer groups. Only two convinced them: the [slope index of inequality](primer:slope-and-relative-index-of-inequality), which has a primer of its own, and the concentration index.]{C90} [The concentration index works like the Gini coefficient, which sums up inequality in income in one number.]{C69} [Economists tend to prefer this index]{C78}, and you will meet it in reports [of the OECD]{C30} and [the World Health Organization.]{C10}

Squeezing inequality into one number takes decisions, though. This is why three careful researchers can give three answers to the question above. After this text, you can calculate the index, say what a value means, and defend the version you choose.

## The idea {#idea}

:::skip
Skip this section if you can say what a point on the concentration curve shows, how C follows from the area, and on which side of the diagonal it is negative.
:::

Before any formula, it helps to picture what the index looks at. Line up all people from the poorest to the richest, walk along the line and collect everyone who was screened.

[The concentration curve draws this walk: the cumulative share of people on the horizontal axis, poorest first, and the cumulative share of screened people on the vertical axis.]{C2} If screening were spread equally, the curve would follow the diagonal.

![Concentration curve for five income groups, below the diagonal of equal spread. The poorest 20 per cent of the people include 10 per cent of the screened, the poorest 40 per cent include 25, the poorest 60 per cent 45 and the poorest 80 per cent 70. The area between the curve and the diagonal is shaded, and C is twice this area.](figures/curve.svg)

[The concentration index C is twice the area between the curve and the diagonal. It is positive if the curve runs below the diagonal and negative if it runs above.]{C3} So [a positive index means concentration among richer people, a negative one concentration among poorer people]{C1}. The figure shows the first country. The shaded area covers 0.10 of the square, so C is 0.20. [If income itself were added up, this would be the Lorenz curve, and C the Gini coefficient.]{C69}

## Calculating it by hand {#calculation}

:::skip
Skip this section if you can calculate C for three education groups that hold 20, 50 and 30 per cent of the people, and for four single persons.
:::

Nobody wants to measure areas in a figure, and most data come as a table. Fortunately, the area has a shortcut. [Give each person a weight that depends on the position in the income ranking, average the weighted values, and divide by the mean:]{C4}

$$C = \frac{1}{n}\sum_{i=1}^{n} \frac{h_i}{\mu}\,(2R_i - 1)$$

- $h_i$ is the value of person $i$: 1 for screened and 0 for all others.
- $\mu$ is the mean of these values. For a yes/no outcome, it is the share of people with a yes.
- $R_i$ is the fractional rank. [Each of $n$ people covers a stretch of $1/n$ on the line and has the middle of this stretch as rank.]{C57} Four people have the ranks 0.125, 0.375, 0.625 and 0.875.
- $2R_i - 1$ is the weight, negative in the poorer half and positive in the richer half.

[A group also takes the middle of its stretch.]{C5} Five groups of equal size have the ranks 0.1, 0.3, 0.5, 0.7 and 0.9.

:::example The first country in numbers
| Income fifth | Screened, % | Weight | Screened × weight |
| :-- | --: | --: | --: |
| Poorest | 20 | −0.8 | −16 |
| 2nd | 30 | −0.4 | −12 |
| 3rd | 40 | 0 | 0 |
| 4th | 50 | 0.4 | 20 |
| Richest | 60 | 0.8 | 48 |

1. Average the shares. The mean is (20 + 30 + 40 + 50 + 60) / 5 = 40 per cent.
2. Average the last column. This weighted average is (−16 − 12 + 0 + 20 + 48) / 5 = 8 percentage points.
3. Divide the second result by the first: C = 8 / 40 = 0.2.
4. The shares also give the curve. They add up to 200. Of the poorest fifth, 20 per cent were screened, and these are 20 / 200 = 10 per cent of all screened people. The two poorest fifths hold 50 / 200 = 25 per cent.
:::

:::check
In the second country, every group has 10 points more than in the first. What happens to the weighted average, and to C?
+++
The weighted average stays at 8, because the weights add up to zero. The mean rises to 50, so C falls to 8 / 50 = 0.16.
:::

:::check
Groups of unequal size count with their share of people. The low group covers the line from 0 to 0.2, so its rank is 0.1. Calculate C for smoking:

| Education | Share of people | Smokers, % |
| :-- | --: | --: |
| Low | 0.2 | 40 |
| Middle | 0.5 | 30 |
| High | 0.3 | 10 |
+++
The ranks are 0.10, 0.45 and 0.85, the weights −0.8, −0.1 and 0.7.

1. Mean: 0.2 × 40 + 0.5 × 30 + 0.3 × 10 = 26 per cent.
2. Weighted average: 0.2 × 40 × (−0.8) + 0.5 × 30 × (−0.1) + 0.3 × 10 × 0.7 = −5.8 points.
3. C = −5.8 / 26 = −0.22. Smoking is concentrated among people with less education.
:::

:::formal Why the weights lead to the area and to the covariance (optional, 3 minutes)
For five equal groups, the curve connects the points $(0, 0), (0.2, L_1), \dots, (1, 1)$. $L_k$ is the share of all screened people in the poorest $k$ groups, so $L_k - L_{k-1} = h_k / (5\mu)$, where $h_k$ is the share screened in group $k$.

The area under the curve consists of five trapezoids: $A = \sum_k 0.2 \cdot (L_{k-1} + L_k)/2$. The area under the diagonal is one half, so $C = 2(0.5 - A) = 1 - 2A$. The factor 2 lets C reach 1, because the triangle below the diagonal covers only half of the square.

Now follow one group $j$. Its share $h_j/(5\mu)$ counts half in its own trapezoid and fully in each of the $5 - j$ later ones. Each trapezoid is 0.2 wide, so the share is multiplied by $0.1 + 0.2\,(5 - j) = 1.1 - 0.2j$. With the rank $R_j = (j - 0.5)/5$, this is the same as $1 - R_j$.

The area is therefore $A = \sum_j \frac{h_j}{5\mu}\,(1 - R_j)$. The shares $h_j/(5\mu)$ add up to 1, so $1 - 2A = \sum_j \frac{h_j}{5\mu}\,\bigl(1 - 2(1 - R_j)\bigr) = \sum_j \frac{h_j}{5\mu}\,(2R_j - 1)$. This is the formula above.

**Covariance.** The ranks have the mean one half. The average of $h_i\,(2R_i - 1)$ is therefore twice the covariance between the values and the ranks, and $C = 2\,\mathrm{cov}(h, R)/\mu$. [Software often uses this form.]{C4} The covariance divides by $n$ here. In R, `cov()` divides by $n - 1$, so five groups give 0.25 in place of 0.20. Multiply by $(n - 1)/n$.
:::

## Reading sign and size {#reading}

:::skip
Skip this section if you can say what sign and size of C = −0.12 for diabetes mean, and name two different patterns that give an index of zero.
:::

A value such as 0.2 means little to most readers, so a report has to translate it. Begin with the sign, and say what was counted: a positive index means more screening, or more disease, among richer people.

For the size, imagine that everyone in the richer half gives something away, and more the further they stand from the middle of the line. [To reach zero, C × 75 per cent of the variable would have to move to the poorer half in this way.]{C7} With C = 0.2, this is 15 per cent of all screenings. For a negative index, the direction turns round. We call this the rule of 75. [In articles, it is the redistributive interpretation of Koolman and van Doorslaer.]{C7}

:::check
C is −0.12 for diabetes. Say in one sentence what sign and size mean.
+++
Diabetes is concentrated among poorer people, and about 9 per cent of the cases (0.12 × 75) would have to move from the poorer to the richer half to reach zero.
:::

:::formal Where the 75 comes from (optional, 2 minutes)
A person with the rank $R_i$ in the richer half gives away $a\,(2R_i - 1)$, and a person in the poorer half receives the corresponding amount. The average of $h_i\,(2R_i - 1)$ then falls by $a$ times the average of $(2R_i - 1)^2$. For a large number of people, this average is one third. To bring the average from $C\mu$ to zero, $a$ has to be $3C\mu$.

The richer half makes up one half of the people, and its average weight is one half. It gives away $a/4 = 0.75\,C\mu$ per head of the population. In the first country, this is 0.75 × 0.2 × 40 = 6 of 100 people, who would pass their screening on. Divided by the mean, it is $0.75\,C$, or C × 75 per cent.

With the five groups of the first country, the average of $(2R_i - 1)^2$ is 0.32, so $a$ is 8 / 0.32 = 25. The richest fifth gives away 25 × 0.8 = 20 points and the 4th fifth 10. Together, this is 30 of the 200 points in all fifths, again $0.75\,C$.
:::

And an index of zero? [It appears if all groups have the same share, and also if a curve crosses the diagonal with equal areas on both sides.]{C6} So look at the groups before you call a distribution equal.

## Relative and absolute {#relative}

:::skip
Skip this section if you can calculate the generalised index from C and the mean, and know which of the two stays the same when every group gains 10 points.
:::

In the second country, every group has 10 points more than in the first, and yet C falls from 0.20 to 0.16. The reason lies in the division by the mean. [C is a relative measure: it stays the same when all values are multiplied by the same number and changes when everyone gains the same amount.]{C8}

The weighted average, 8 points or 0.08, is also an index. [This generalised concentration index GC equals C times the mean. It is an absolute measure and stays the same when everyone gains the same amount.]{C9}

## Two surprises of yes/no outcomes {#binary}

:::skip
Skip this section if you can say how large C can become at a coverage of 95 per cent, and calculate C of the unscreened from C of the screened.
:::

[In a review of 44 studies that used the index or one of its variants, 40 had an outcome with only two values]{C91}, such as screened or not, smoker or not. With such outcomes, the index behaves in two ways that are easy to overlook.

**The ceiling moves.** [In general, C lies between −1 and 1. For a yes/no (binary) outcome with the mean μ, it can only lie between μ − 1 and 1 − μ.]{C11} At a coverage of 10 per cent, C can reach 0.9, at 95 per cent only 0.05, because even the most unequal pattern leaves out only the poorest 5 per cent. [Experts disagree on whether C can still compare places with different coverage.]{C73}

:::check
In the first country, the share of the screened rises from 20 to 60 per cent, with a mean of 40. The weighted average is 8 points, and C is 0.200. Now count the unscreened. What is their C, and why does it have another size?
+++
The weighted average keeps its 8 points and only changes its sign. C divides it by the mean of whoever is counted: 8 / 40 = 0.200 for the screened and −8 / 60 = −0.133 for the others.
:::

**The other side has another size.** [In general, the index of the unscreened equals the index of the screened times −μ/(1 − μ).]{C12}

:::formal Where the ceiling and the factor come from (optional, 2 minutes)
**Ceiling.** C is largest when the richest people, and only they, have a yes. They make up the share $\mu$, so their ranks run from $1 - \mu$ to $1$ with an average of $1 - \mu/2$. Their average weight is $2(1 - \mu/2) - 1 = 1 - \mu$. Each of them contributes $1/\mu$ times the weight, and they are a share $\mu$ of all people, so $C = \mu \cdot \frac{1}{\mu} \cdot (1 - \mu) = 1 - \mu$. If only the poorest have a yes, the sign changes and $C = \mu - 1$.

**Factor.** The unscreened have the value $1 - h_i$. The weights average to zero, so the average of $(1 - h_i)(2R_i - 1)$ is $-\mathrm{GC}$. Dividing by their mean $1 - \mu$ gives $-\mathrm{GC}/(1 - \mu) = -C \cdot \mu/(1 - \mu)$. The sizes of both indices add up to $C/(1 - \mu)$, which is the Wagstaff index of the next section: 0.200 + 0.133 = 0.333.
:::

## Versions for yes/no outcomes {#versions}

:::skip
Skip this section if you know the mirror property, and can calculate the generalised, Erreygers and Wagstaff index and their largest sizes from C and the mean.
:::

In the last section, one country had two sizes of inequality, 0.200 for the screened and 0.133 for the others. [Erreygers and Van Ourti recommend an index without this difference, and call this a value judgement that readers have to make for themselves.]{C23} Three other versions have the mirror property: the same size with the opposite sign when the people with a no are counted.

| Version | Formula | First country, μ = 0.4 | [Mirror property]{C17} | [Largest size at the mean μ]{C58} | [Other names]{C10 C27 C30} |
| :-- | :-- | --: | :-- | :-- | :-- |
| Standard, C | see above | 0.200 | no | 1 − μ | relative concentration index (RCI), CI |
| Generalised, GC | C × μ | 0.080 | yes | μ(1 − μ) | absolute concentration index (ACI), GCI, CIg |
| Erreygers, E | [4 × GC / width of the outcome's scale (1 for shares, 100 for per cent)]{C15} | 0.320 | yes | 4μ(1 − μ) | CIc |
| Wagstaff, W | C / (1 − μ) | 0.333 | yes | 1 | CIw |

[E reaches 1 only at a mean of 50 per cent.]{C58} [W divides C by its largest possible value, so it can reach −1 and 1 at every mean.]{C16} [Papers call both E and W "corrected" or "normalised", so look for the formula.]{C75}

[Each version has its own scale, so never compare values of different versions.]{C61} E has no unit: 0.320 is not 32 points.

## Which change leaves inequality the same? {#views}

:::skip
Skip this section if you can say for each index which change in all groups leaves it the same, and why experts disagree on E and W.
:::

Which of the versions is the right one? No calculation can settle this, because they answer one question differently: which change leaves inequality the same? [Three answers are common, and each is a value judgement:]{C25}

| Inequality stays the same if | Example, poorest and richest fifth | Index that stays the same |
| :-- | :-- | :-- |
| Absolute: every group gains the same number of points | 20 and 60% screened become 30 and 70% | GC and E |
| Relative, among the screened: their share grows by the same percentage everywhere | 20 and 60% screened become 22 and 66% | C of the screened |
| Relative, among the unscreened: their share shrinks by the same percentage everywhere | 80 and 40% unscreened become 72 and 36% | C of the unscreened |

Usually, W changes under all three. [It adds up both sizes of C, 0.200 + 0.133, and so mixes the two relative views.]{C20} [Papers call the view of the good side, here the screened, attainment-relative, and that of the bad side shortfall-relative.]{C25}

:::check
Vaccination rises by a quarter in every group, for example from 40 to 50 and from 80 to 100 per cent. Which view calls inequality unchanged?
+++
The relative view of the vaccinated: their C stays the same. The gap has grown from 40 to 50 points, so GC and E rise.
:::

[No index with weights by rank can be purely relative and have the mirror property.]{C18} Experts differ. Read their positions with the two countries from the beginning in mind, where every group of the second one has 10 points more:

- [Erreygers requires four properties: the index reacts if health moves from a richer to a poorer person, ignores equal gains, is the same in shares and in per cent, and has the mirror property. E meets all four.]{C21}
- [If the two relative views disagree, Wagstaff suggests W for its fixed ceiling and mirror property.]{C60} [W reacts to equal gains. To his critics he replies that this matters only if the aim is absolute inequality.]{C22}
- [Erreygers and Van Ourti find W hard to justify, because it can rise while relative differences among the screened shrink and absolute ones stay the same.]{C23}
- [In 2022, Ataguba named a weakness of E and W: they can hide that a service reaches poorer and poorer people.]{C68} The last box of this section shows how.
- [Kjellsson, Gerdtham and Petrie see no single best measure and advise showing all three views.]{C24}

:::check
Which of these experts would call both countries equally unequal?
+++
Erreygers, because his index ignores equal gains. Those who look at relative differences see less inequality among the screened of the second country. Wagstaff's index also changes a little. Kjellsson and colleagues would show you all three views.
:::

:::formal A service that spreads from the richest downwards (optional, 1 minute)
A new service reaches the richest 10 per cent of the people first, then the richest 20, 50 and 80 per cent. At each step, no pattern could be more unequal, so [every index has its largest size:]{C58}

| Reached, richest first | C | E | W |
| :-- | --: | --: | --: |
| 10% | 0.9 | 0.36 | 1 |
| 20% | 0.8 | 0.64 | 1 |
| 50% | 0.5 | 1 | 1 |
| 80% | 0.2 | 0.64 | 1 |

[C falls with every step, E rises until half of the people are reached, and W stays at 1. Erreygers criticised this 1. Wagstaff defended it, because it says that the pattern is as unequal as possible.]{C68}
:::

## Choosing a version {#choosing}

:::skip
Skip this section if you know which data the index needs, can choose a version for a given purpose, and can test whether a ranking holds in every version.
:::

If experts disagree, how can you decide? Start from your own question and your data, and ask three things.

**Is it the right tool?** [The index uses all groups, a gap only two of them. The ranking needs a natural order, such as income, education or the [deprivation of an area](primer:area-deprivation).]{C59} [C needs an outcome with a true zero and no negative values. Ordered answers, such as self-rated health, need a cut into yes and no, or numbers with fixed distances between the answers.]{C65} [Another ranking variable can give another index, because people change places in the line]{C74}, and [groups hide the differences inside them.]{C76} So compare only indices with the same ranking and groups.

**Which view fits the purpose?**

- C of those with a yes: who benefits, or who carries the burden?
- C of those with a no: who is left behind, or who is spared?
- GC or E, which always rank alike: how large are the differences in points?
- W: how much of the possible inequality has occurred?

:::check
A health department compares regions with a vaccination coverage between 30 and 90 per cent. Its target: the gap between the poorest and the richest fifth should shrink by 10 percentage points. Justify a version for the methods section: which change leaves it the same, and why does it fit the target?
+++
For example: "Our target is set in points, so we take an absolute view: inequality stays the same if coverage rises by the same number of points in every income group. We report the Erreygers index, with the coverage, which limits its size, and the poorest and the richest fifth, whose gap the target names. To test the ranking, we add the standard index for vaccinated and unvaccinated people."
:::

**Does the ranking hold?** [If one population is more unequal by both relative views, it is also more unequal in absolute terms.]{C26} So calculate C for both ways of counting. If they agree, every version gives this ranking. Chance is another question.

:::formal Three rules: mirror property, ranking and transfers (optional, 3 minutes)
**No relative index with weights by rank has the mirror property.** The versions divide the weighted average by a function of the mean: C by μ, E by a quarter, W by μ(1 − μ). A common factor disappears only if this function is μ times a fixed number. Such an index is C times a fixed number, so it is enough to test C.

Take the first country and multiply all screened shares by 1.25: 20 to 60 per cent becomes 25 to 75. The index of the screened stays the same. If the mirror property held, the index of the unscreened would stay the same as well.

Now reduce all unscreened shares by a fifth. The index of the unscreened stays the same, so with the mirror property the index of the screened would have to do so too. The screened shares are now 40 to 80 per cent. This is the first country plus 20 points, and C has fallen from 0.200 to 0.133.

**If both relative views agree, the ranking holds in every version.** Suppose place P is more unequal than place Q among the screened and among the unscreened. GC is C of the screened times their share, and its size is also C of the unscreened times theirs. The two shares add up to 1, so at least one of them is not smaller in P than in Q. So the GC of P is larger, and with it E. W adds up both sizes of C, so it is larger too.

**All versions reward transfers to poorer people.** [While the index is positive, all versions count it as less inequality if health moves from a richer to a poorer person, even if the richer one is sicker.]{C70}
:::

:::check
Back to the two countries, with a C of 0.200 and 0.160. Among the unscreened, C is −0.133 in the first. Calculate it for the second, where the mean is 50 per cent. What does this mean for the ranking?
+++
It is −0.16 × 0.5 / 0.5 = −0.160. The first country is more unequal among the screened, the second among the unscreened, and in points they are equal (E = 0.320). So a report has to name its view.
:::

## Its sister, the slope index {#slope-index}

:::skip
Skip this section if you can say what the slope index of inequality measures, and why the same gradient can have a negative C and a positive slope index.
:::

In reports, you will often find another index beside this one or in its place. [Economists tend to prefer the concentration index. Public health reports often use the slope index of inequality (SII) and its relative version.]{C78} Both rest on the same ranks. [The SII lays a straight line through the groups and reads off the distance between the two ends of the ranking, in the unit of the outcome.]{C79} The primer on the [slope and relative index of inequality](primer:slope-and-relative-index-of-inequality) shows how to calculate it, and starts the ranking at the top.

[In 2024, these shares of people in Germany aged 16 or older rated their health as bad or very bad:]{C80}

| Income fifth | Poorest | 2nd | 3rd | 4th | Richest | Mean |
| :-- | --: | --: | --: | --: | --: | --: |
| Bad or very bad health, % | 19.8 | 13.5 | 10.0 | 6.9 | 4.2 | 10.9 |

- [C is −0.28:]{C86} bad health is concentrated among people with low incomes.
- [The SII is 18.9 points:]{C86} along the line, bad health is 18.9 points more frequent at the bottom of the income ranking than at the top.

[Both describe the same line. C is twice the variance of the ranks times the SII of this straight line, divided by the mean.]{C81} The rule is not exact if a report takes the SII from a logistic model or a model on a log scale. The five ranks 0.1 to 0.9 have the variance 0.08, so C has the size 2 × 0.08 × 18.9 / 10.9 = 0.28.

:::pitfall The two can start at opposite ends
[For C, the ranking begins with the poorest. For the SII, the German KiGGS study begins at the top, and the World Health Organization at the bottom.]{C82} The same gradient can therefore have a negative C and a positive SII. Look for the start of the ranking before you compare two signs.
:::

## What a report needs {#summary}

Readers can only judge your index if they know the decisions behind it. A report names:

1. What you count, and what ranks the people
2. The mean and the values of the groups. Say whether they are adjusted for age, and whether the curve crosses the diagonal
3. The version, its view, and why it fits the purpose
4. Each ranking in the other views
5. A confidence interval that respects the survey design. For a comparison, give the interval of the difference: [two intervals that stay apart show a difference, but two that overlap a little do not rule one out]{C87}
