In one country, 20 per cent of the poorest fifth and 60 per cent of the richest fifth take part in a free screening test. In a second country, every group reaches 10 points more: 30 and 70 per cent. Which country is more unequal? Make a guess before you read on. The concentration index answers with a single number, yet three careful researchers could give three different answers.

## The idea {#idea}

Line up all people from the poorest to the richest, walk along the line and collect everyone who was screened. After the poorest 20 per cent, you may have collected only 10 per cent of all screened people.

[The concentration curve draws this walk: the cumulative share of people on the horizontal axis, poorest first, and the cumulative share of screened people on the vertical axis.]{C2} If screening were spread equally, the curve would follow the diagonal.

![Concentration curve for five income groups, below the diagonal of equal spread. The poorest 20 per cent include 10 per cent of the screened, the poorest 40 per cent include 25.](figures/curve.svg)

[The concentration index C is twice the area between the curve and the diagonal. It is positive if the curve runs below the diagonal and negative if it runs above.]{C3} So [a positive index means concentration among richer people, a negative one concentration among poorer people]{C1}.

## Calculating it by hand {#calculation}

The area has a shortcut. [Give each person a weight that depends on the position in the income ranking, average the weighted values, and divide by the mean:]{C4}

$$C = \frac{1}{n}\sum_{i=1}^{n} \frac{h_i}{\mu}\,(2R_i - 1)$$

- $h_i$ is the value of person $i$, here 1 for screened and 0 for all others.
- $\mu$ is the mean of these values. For a yes/no outcome, it is the share of people with a yes.
- $R_i$ is the fractional rank. [Each of $n$ people covers a stretch of $1/n$ on the line and has the middle of this stretch as rank.]{C57} Four people have the ranks 0.125, 0.375, 0.625 and 0.875.
- $2R_i - 1$ is the weight, negative in the poorer half and positive in the richer half.

[A group also takes the middle of its stretch.]{C5} Five groups of equal size have the ranks 0.1, 0.3, 0.5, 0.7 and 0.9 and the weights −0.8, −0.4, 0, 0.4 and 0.8.

:::example Five income groups of equal size
| Income fifth | Screened, % | Weight | Screened × weight |
| :-- | --: | --: | --: |
| Poorest | 20 | −0.8 | −16 |
| 2nd | 30 | −0.4 | −12 |
| 3rd | 40 | 0 | 0 |
| 4th | 50 | 0.4 | 20 |
| Richest | 60 | 0.8 | 48 |

1. Average the shares. The mean is (20 + 30 + 40 + 50 + 60) / 5 = 40 per cent.
2. Average the last column: (−16 − 12 + 0 + 20 + 48) / 5 = 8 percentage points.
3. Divide the second result by the first: C = 8 / 40 = 0.2.
:::

:::check
Groups of unequal size count with their share of people. Calculate C for smoking by education:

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

[Software often uses an equivalent form: twice the covariance between value and rank, divided by the mean.]{C4}

:::check
In the second country from the start, every group of the first table gains 10 percentage points. What happens to the average of the last column, and to C?
+++
The average stays at 8, because the weights add up to zero. The mean rises to 50, so C falls to 8 / 50 = 0.16.
:::

:::formal Why the weights lead to the area and to the covariance
For five equal groups, the curve connects the points $(0, 0), (0.2, L_1), \dots, (1, 1)$. $L_k$ is the share of all screened people in the poorest $k$ groups, so $L_k - L_{k-1} = h_k / (5\mu)$, where $h_k$ is the share screened in group $k$.

The area under the curve consists of five trapezoids: $A = \sum_k 0.2 \cdot (L_{k-1} + L_k)/2$. The area under the diagonal is one half, so $C = 2(0.5 - A) = 1 - 2A$.

Now follow one group $j$. Its share $h_j/(5\mu)$ counts half in its own trapezoid and fully in each of the $5 - j$ later ones. Each trapezoid is 0.2 wide, so the share is multiplied by $0.1 + 0.2\,(5 - j) = 1.1 - 0.2j$. With the rank $R_j = (j - 0.5)/5$, this is the same as $1 - R_j$.

The area is therefore $A = \sum_j \frac{h_j}{5\mu}\,(1 - R_j)$. The shares $h_j/(5\mu)$ add up to 1, so $1 - 2A = \sum_j \frac{h_j}{5\mu}\,\bigl(1 - 2(1 - R_j)\bigr) = \sum_j \frac{h_j}{5\mu}\,(2R_j - 1)$. This is the formula above.

**Covariance.** The ranks have the mean one half. The average of $h_i\,(2R_i - 1)$ is therefore twice the covariance between the values and the ranks, and $C = 2\,\mathrm{cov}(h, R)/\mu$. The R script of the toy example uses this form.
:::

## Reading sign and size {#reading}

Say what was counted before you judge the sign. A positive index means that richer people are screened more often, or carry more of a disease.

For the size, imagine a redistribution. [C × 75 is the percentage of the variable that would have to move from the richer to the poorer half to reach zero, if the amount grows evenly with the distance from the middle.]{C7} With C = 0.2, this is 15 per cent. In the first table, the richest fifth gives away 20 points and the 4th fifth 10, together 30 of 200. For a negative index, the direction turns round.

**Zero needs a second look.** [Equal groups give an index of zero. A curve that crosses the diagonal can give zero as well, if the areas on both sides have the same size.]{C6}

## Relative and absolute {#relative}

The second country has shown a property of C. [It is a relative measure: it stays the same when all values are multiplied by the same number and changes when everyone gains the same amount.]{C8}

The average of the last column, 8 points or 0.08, is also an index. [This generalised concentration index GC equals C times the mean. It is an absolute measure and stays the same when everyone gains the same amount.]{C9} GC × 75 counts people: here, 6 of 100 would have to pass their screening on to the poorer half.

## Two surprises of yes/no outcomes {#binary}

Papers call them binary or bounded variables.

**The ceiling moves.** [For a yes/no outcome with the mean μ, C can only lie between μ − 1 and 1 − μ.]{C11} At a coverage of 10 per cent, C can reach 0.9, at 95 per cent only 0.05. Comparing places with different coverage therefore mixes inequality with the room for the index.

**The other side has another size.** You can count screened or unscreened people. [The index of the unscreened equals the index of the screened times −μ/(1 − μ).]{C12} In the first country, C is 0.200 for the 40 per cent who are screened and −0.133 for the others. At a coverage of 95 per cent, the second value would be 19 times as large as the first.

:::formal Where the ceiling and the factor come from
**Ceiling.** C is largest when the richest people, and only they, have a yes. They make up the share $\mu$, so their ranks run from $1 - \mu$ to $1$ with an average of $1 - \mu/2$. Their average weight is $2(1 - \mu/2) - 1 = 1 - \mu$. Each of them contributes $1/\mu$ times the weight, and they are a share $\mu$ of all people, so $C = \mu \cdot \frac{1}{\mu} \cdot (1 - \mu) = 1 - \mu$. If only the poorest have a yes, the sign changes and $C = \mu - 1$.

**Factor.** The unscreened have the value $1 - h_i$. The weights average to zero, so the average of $(1 - h_i)(2R_i - 1)$ is $-\mathrm{GC}$. Dividing by their mean $1 - \mu$ gives $-\mathrm{GC}/(1 - \mu) = -C \cdot \mu/(1 - \mu)$.
:::

## Versions for yes/no outcomes {#versions}

Three other versions have the same size for both ways of counting, the mirror property. Only one of them also has a fixed ceiling. Example: the first country, mean 0.4.

| Version | Formula | Example | [Mirror property]{C17} | [Largest size at the mean μ]{C58} | [Other names]{C10 C27 C30} |
| :-- | :-- | --: | :-- | :-- | :-- |
| Standard, C | see above | 0.200 | no | 1 − μ | relative index, RCI, CI |
| Generalised, GC | C × μ | 0.080 | yes | μ(1 − μ) | absolute index, ACI, GCI, CIg |
| Erreygers, E | 4 × GC | 0.320 | yes | 4μ(1 − μ) | corrected index, CIc |
| Wagstaff, W | C / (1 − μ) | 0.333 | yes | 1 | normalised index, CIw |

[E is four times GC, so that it ranges from −1 to 1.]{C15} It reaches 1 only at a mean of one half, when the richer half has every yes. [W divides C by its largest possible value and covers the range from −1 to 1 at every mean.]{C16} It also adds up both ways of counting: 0.200 for the screened and 0.133 for the unscreened give 0.333.

[Each version has its own scale, so never compare values of different versions.]{C61}

:::check
A new service reaches 5 per cent of adults, and E is 0.10. Is this a small value?
+++
No. E cannot exceed 4 × 0.05 × 0.95 = 0.19, so 0.10 is more than half of the possible size. The ceiling of E moves, too.
:::

## Which change leaves inequality the same? {#views}

The choice of a version rests on this question. [Three answers are common, and each is a value judgement:]{C25}

| Inequality stays the same if | Example, poorest and richest fifth | Index that stays the same |
| :-- | :-- | :-- |
| every group gains the same number of points | 20 and 60% screened become 30 and 70% | GC and E |
| the screened share grows by the same percentage everywhere | 20 and 60% screened become 22 and 66% | C of the screened |
| the unscreened share shrinks by the same percentage everywhere | 80 and 40% unscreened become 72 and 36% | C of the unscreened |

[No index with weights by rank can be purely relative and have the mirror property.]{C18} C keeps the relative view, GC and E take the absolute view, and [W mixes the two relative ones]{C20}. Experts judge this differently:

- [Erreygers requires four properties: reaction to transfers between richer and poorer people, no reaction to equal gains, independence of the unit, and the mirror property. E meets all four.]{C21}
- [Wagstaff answers that C stands for relative inequality and that W was never meant to be absolute.]{C22} [If the two relative views disagree, he suggests W, because it solves the problem of the ceiling and has the mirror property.]{C60}
- [Erreygers and Van Ourti find W hard to justify, because it can rise while relative differences among the screened shrink and absolute ones stay the same. They recommend the mirror property and leave the judgement to the reader.]{C23}
- [Kjellsson, Gerdtham and Petrie see no single best measure and advise showing all three views.]{C24}

## Choosing a version {#choosing}

**Is it the right tool?** [The index needs groups with a natural order, such as income or education, so it does not suit regions. It uses all groups, while the gap between the richest and the poorest fifth ignores the middle.]{C59}

**Which view fits the purpose?** C of the screened asks who benefits, C of the unscreened who is left behind, E how wide the gap in points is, and W how much of the possible inequality has occurred.

:::example A choice and its justification
A study compares vaccination by income between regions with a coverage of 30 to 90 per cent. Its methods section could say:

"We report the Erreygers index, because we regard the gap in percentage points as the relevant inequality. Its largest possible value depends on coverage, so we show both. To test the ranking of regions, we add the standard index for vaccinated and for unvaccinated people."
:::

**Does the ranking hold?** [If one population is more unequal by both relative views, it is also more unequal in absolute terms.]{C26} So calculate C for both ways of counting. If they agree, the ranking holds. If not, it depends on the view.

**How certain is it?** An index from a survey is an estimate. Add a confidence interval that respects the survey design, as the R practice does.

:::check
Back to the two countries from the start, with a C of 0.200 and 0.160. Among the unscreened, C is −0.133 in the first. Calculate it for the second, where the mean is 50 per cent. What does this mean for the ranking?
+++
It is −0.16 × 0.5 / 0.5 = −0.160. The first country is more unequal among the screened, the second among the unscreened, and in points they are equal (E = 0.320). Each answer is right for its view, so a report has to name the view.
:::

## In short {#summary}

The concentration index weights a variable by the position in the ranking and divides by the mean. Its sign shows who has more; zero calls for a look at the curve. For yes/no outcomes, decide which change leaves inequality the same, choose the version that fits, and test rankings with the other views.
