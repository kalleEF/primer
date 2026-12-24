In one country, 20 per cent of the poorest fifth and 60 per cent of the richest fifth take part in a free screening test. In a second country every group reaches a higher share, with similar gaps. Which country is more unequal? The concentration index answers with a single number. You will see how to calculate it, how to read it, and why an outcome such as "screened or not" makes the answer depend on a choice.

## The idea {#idea}

Line up all people from the poorest to the richest. Walk along the line and collect everyone who was screened. After the poorest 20 per cent of people, you may have collected only 10 per cent of all screened people.

[The concentration curve draws this walk: the cumulative share of people on the horizontal axis, poorest first, and the cumulative share of screened people on the vertical axis.]{C2} If screening were spread equally, the poorest 20 per cent of people would include 20 per cent of the screened, and the curve would follow the diagonal.

![Concentration curve for five income groups. It runs below the diagonal of equal spread. The poorest 20 per cent of people include 10 per cent of the screened, the poorest 40 per cent include 25 per cent.](figures/curve.svg)

[The concentration index C is twice the area between the curve and the diagonal. It is positive if the curve runs below the diagonal and negative if it runs above.]{C3} A positive index therefore says that [the variable is concentrated among richer people, a negative index that it is concentrated among poorer people]{C1}.

## Calculating it by hand {#calculation}

The area has a convenient shortcut. [Give each person a weight that depends on the position in the income ranking, average the weighted values, and divide by the mean:]{C4}

$$C = \frac{1}{n}\sum_{i=1}^{n} \frac{h_i}{\mu}\,(2R_i - 1)$$

- $h_i$ is the value of person $i$, here 1 for screened and 0 for all others.
- $\mu$ is the mean of these values. For a yes/no outcome, the mean is the share of people with a yes.
- $R_i$ is the fractional rank, the position in the income ranking from 0 (poorest) to 1 (richest).
- $2R_i - 1$ is the weight. It is negative in the poorer half, zero in the middle, and positive in the richer half.

Reports often show groups only. [Each group then takes the middle of its range as its rank.]{C5} Five groups of equal size have the ranks 0.1, 0.3, 0.5, 0.7 and 0.9, so their weights are −0.8, −0.4, 0, 0.4 and 0.8.

:::example Five income groups
| Income fifth | Screened, % | Weight | Screened × weight |
| :-- | --: | --: | --: |
| Poorest | 20 | −0.8 | −16 |
| 2nd | 30 | −0.4 | −12 |
| 3rd | 40 | 0 | 0 |
| 4th | 50 | 0.4 | 20 |
| Richest | 60 | 0.8 | 48 |

1. Average the shares. The mean is (20 + 30 + 40 + 50 + 60) / 5 = 40 per cent.
2. Average the last column: (−16 − 12 + 0 + 20 + 48) / 5 = 40 / 5 = 8 percentage points.
3. Divide the second result by the first: C = 8 / 40 = 0.2.
:::

:::check
Every group gains 10 percentage points. What happens to the average of the last column, and what happens to C?
+++
The average stays at 8. Adding the same amount everywhere has no effect, because the weights add up to zero. The mean rises to 50, so C falls to 8 / 50 = 0.16.
:::

:::formal Why the weights lead to the area
For five equal groups, the curve connects the points $(0, 0), (0.2, L_1), \dots, (1, 1)$. $L_k$ is the share of all screened people in the poorest $k$ groups, so $L_k - L_{k-1} = h_k / (5\mu)$, where $h_k$ is the share screened in group $k$.

The area under the curve consists of five trapezoids: $A = \sum_k 0.2 \cdot (L_{k-1} + L_k)/2$. The area under the diagonal is one half, so $C = 2(0.5 - A) = 1 - 2A$.

Now follow one group $j$. Its share $h_j/(5\mu)$ counts half in its own trapezoid and fully in each of the $5 - j$ later ones. Each trapezoid is 0.2 wide, so the share is multiplied by $0.1 + 0.2\,(5 - j) = 1.1 - 0.2j$. With the rank $R_j = (j - 0.5)/5$, this is the same as $1 - R_j$.

The area is therefore $A = \sum_j \frac{h_j}{5\mu}\,(1 - R_j)$. The shares $h_j/(5\mu)$ add up to 1, so $1 - 2A = \sum_j \frac{h_j}{5\mu}\,\bigl(1 - 2(1 - R_j)\bigr) = \sum_j \frac{h_j}{5\mu}\,(2R_j - 1)$. This is the formula above.
:::

## Reading sign and size {#reading}

The sign shows the direction. For the size, use a redistribution: [multiply C by 75. This is the percentage of the variable that would have to move from the richer to the poorer half, in a linear pattern, until the index is zero.]{C7} With C = 0.2, about 15 per cent of all screenings would have to move. For orientation, [the index for seeing a specialist lies between 0.005 in Denmark and 0.137 in Bulgaria in the report of part 3]{C44}. Compare values that were measured in the same way.

**Zero needs a second look.** [Equal groups give an index of zero. A curve that crosses the diagonal can give zero as well, because the areas on both sides cancel.]{C6} With shares of 40, 60, 50, 40 and 50 per cent, C is zero although the groups differ by up to 20 points. Look at the curve or the group values too.

:::pitfall Taking "pro-rich" for an advantage
[A positive index is often called pro-rich, a negative one pro-poor. The words describe among whom the variable is concentrated.]{C43} For screening, pro-rich means better access for richer people. For a disease, it means that richer people carry more of the burden. Say what was counted before you interpret the sign.
:::

## Relative and absolute versions {#relative}

The check question above shows a property of C. [It is a relative measure: it stays the same when all values are multiplied by the same number, and it changes when everyone gains the same amount.]{C8}

The average of the last column, 8 points or 0.08, is an index of its own. [This generalised concentration index GC equals C times the mean. It is an absolute measure and stays the same when everyone gains the same amount.]{C9} [WHO monitoring calls the pair relative and absolute concentration index, RCI and ACI, and often multiplies the RCI by 100.]{C10}

So "more unequal" needs a decision: relative to the mean, or in percentage points? A yes/no outcome adds two more problems.

## Two problems of yes/no outcomes {#binary}

**The ceiling moves.** [For a yes/no outcome with the mean μ, C can only lie between μ − 1 and 1 − μ.]{C11} If 80 per cent are screened, C cannot exceed 0.2, even if nobody in the poorest fifth is screened and everyone else is. If 10 per cent are screened, C can reach 0.9. A comparison of places with different coverage therefore mixes inequality with the room that the index has.

**The mirror is missing.** You can count screened or unscreened people. [C gives different sizes for the two: the index of the unscreened equals the index of the screened times −μ/(1 − μ).]{C12} In the example, C is 0.2 for the 40 per cent who are screened and −0.133 for the 60 per cent who are not.

The gap can be large. [In a survey from Cambodia, about 6.1 per cent of children died before their first birthday. The index was −0.189 for deaths and 0.012 for survival.]{C13} One report could describe marked inequality and another almost none, from the same data.

:::check
In country A, 20 per cent are screened and C is 0.2. In country B, 65 per cent are screened and C is 0.123. Which country has the larger index among the unscreened, apart from the sign?
+++
Country B. For A, the factor is 0.2/0.8 = 0.25, which gives a size of 0.05. For B, it is 0.65/0.35 = 1.86, which gives about 0.23. The ranking of the two countries turns round.
:::

:::formal Where the ceiling and the factor come from
**Ceiling.** C is largest when the richest people, and only they, have a yes. They make up the share $\mu$, so their ranks run from $1 - \mu$ to $1$ with an average of $1 - \mu/2$. Their average weight is $2(1 - \mu/2) - 1 = 1 - \mu$. Each of them contributes $1/\mu$ times the weight, and they are a share $\mu$ of all people, so $C = \mu \cdot \frac{1}{\mu} \cdot (1 - \mu) = 1 - \mu$. If only the poorest have a yes, the sign changes and $C = \mu - 1$.

**Factor.** The unscreened have the value $1 - h_i$. The weights average to zero, so the average of $(1 - h_i)(2R_i - 1)$ is $-\mathrm{GC}$. Dividing by their mean $1 - \mu$ gives $-\mathrm{GC}/(1 - \mu) = -C \cdot \mu/(1 - \mu)$.
:::

## Versions for yes/no outcomes {#versions}

Three versions address these problems. Two of them carry the names of their authors. The last column continues the example with a mean of 0.4.

| Version | Formula | Example |
| :-- | :-- | --: |
| Standard, C | see above | 0.200 |
| Generalised, GC | C × μ | 0.080 |
| Erreygers, E | 4 × C × μ | 0.320 |
| Wagstaff, W | C / (1 − μ) | 0.333 |

[E is four times GC and ranges from −1 to 1.]{C15} [W divides C by its largest possible value, so it always covers the range from −1 to 1.]{C16} [GC, E and W have the mirror property: screened and unscreened people give the same size with opposite signs.]{C17} In Cambodia, [E was 0.046 and W was 0.201 in size, for deaths as well as for survival]{C14}.

They differ when coverage changes. If every group gains 10 points, E stays at 0.320 and W falls to 0.320. If every group gains another 20 points, E still stays at 0.320, and W rises to 0.381. [W can rise while relative differences shrink.]{C19} [At a mean of one half, E and W are equal. For rare outcomes, W is close to C.]{C20}

## What the experts disagree about {#debate}

[No index of this family can be purely relative and have the mirror property.]{C18} Something has to give, and the authors of the two corrections chose differently.

- [Guido Erreygers asks for four properties, among them the mirror and an index that ignores equal gains. He considers his version superior because it meets all four.]{C21}
- [Adam Wagstaff replies that C expresses a commitment to relative inequality and that his version was never meant to be absolute. He concedes that it is no pure relative measure either.]{C22}
- [Erreygers and Van Ourti find W hard to justify, because it can rise while relative differences shrink and absolute differences stay the same. They recommend the mirror property and call it a value judgement that readers have to make themselves.]{C23}
- [Kjellsson, Gerdtham and Petrie see no single best measure and advise showing three views.]{C24}

The core is a question of values: [which change leaves inequality the same? The same number of points for everyone, the same percentage increase for those who are screened, or the same percentage reduction for those who are not.]{C25} Data cannot answer it.

## Choosing a version {#choosing}

| If inequality should stay the same when | Use |
| :-- | :-- |
| everyone gains the same number of points | E or GC |
| the screened share grows by the same percentage in every group | C of the screened |
| the unscreened share shrinks by the same percentage in every group | C of the unscreened |

[W fits none of the three rows, since it mixes the two relative views.]{C20} Its strengths are the fixed range and the mirror property.

For your own analysis, state what you count, give the mean and the group values, name the view your main index takes, and calculate the others as a check. [If one population is more unequal by both relative views, it is also more unequal in absolute terms.]{C26} Two values of C, one for each way of counting, therefore test how robust a ranking is.

In R, the function `ci()` from the package rineq calculates all versions. [Its argument type takes CI, CIg, CIc for Erreygers and CIw for Wagstaff.]{C27} With income groups or other ties, add `rank_function = rank_gwt`, because [the default ranking depends on the order of the rows]{C28}.

## In short {#summary}

The concentration index weights a health variable by the position in the income ranking and divides by the mean. Its sign shows who has more of the variable, and zero calls for a look at the curve. For yes/no outcomes, the standard version has a moving ceiling and changes its verdict with the way of counting. The Erreygers version measures absolute differences, the Wagstaff version uses the full range at every mean. Every ranking rests on a view of which change leaves inequality the same, so name yours and test the others.
