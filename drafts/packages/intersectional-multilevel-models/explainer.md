## Seen from two sides, and still missed {#motivation}

[General Motors, a car maker in the United States, hired no Black women before 1964. All those it hired after 1970 lost their jobs in a wave of layoffs, because the last to come were the first to go. Five of them went to court. The court compared twice. The company had hired women for years, so there seemed to be no discrimination by sex. For race, it pointed to another lawsuit. It did not accept that the two could belong together. Yet the women hired earlier had been white.]{C1}

Kimberlé Crenshaw (1989) used this case when she introduced the word **intersectionality**. People stand where several social positions cross. If we look at one position at a time, we can miss exactly those who are hit by all of them.

Health research has taken up the idea. Do low income, migration and sex simply add up? Or is a combination worse, or better, than the sum of its parts? With three positions, a table is enough. With five, there are hundreds of groups, and most of them are small in any survey.

A [multilevel model](primer:multilevel-models) helps with this. The approach is called **MAIHDA**, short for multilevel analysis of individual heterogeneity and discriminatory accuracy. This primer shows what its two key numbers say, and what they leave open.

## From positions to strata {#strata}

To see what happens where positions cross, we first have to build the crossings. Each combination of positions forms a group, called a **stratum**. Two sexes, three levels of education and four age groups give 2 × 3 × 4 = 24 strata. The trick of MAIHDA is to treat the strata like neighbourhoods: people live "in" a stratum, as they live in a place. [A stratum is seen as a position in society, and not as a bundle of traits of a person.]{C2}

Which positions should be crossed? [Clare Evans and colleagues (2024) advise to start from theory and earlier studies, and then to look at the data: what was measured, how well, and how many people are in each stratum.]{C3} Age often belongs to them. Groups with and without a university degree, for example, differ in age, and age goes along with nearly every disease.

::: check
A team crosses sex, five age groups, four levels of education, six income groups and ten regions of origin. The survey has 9,000 people. What will the strata look like?
+++
There are 2 × 5 × 4 × 6 × 10 = 2,400 strata, so fewer than four people in each on average. Many will be empty. The team has to join categories, for example three income groups and three regions of origin (360 strata, 25 people each).
:::

## The sum, and more than the sum {#sum}

::: skip
Skip this section if you can say when a group lies above the sum of its positions, and why the answer needs a scale.
:::

With the strata in place, we can ask the question of the court case as a calculation: do the positions of a stratum simply add up? Suppose we ask about back pain in four groups.

::: example Four groups
Per cent with back pain:

| | Office work | Manual work |
| :-- | --: | --: |
| Men | 10 | 18 |
| Women | 14 | 30 |

Manual work goes along with 8 points more among men. Being a woman goes along with 4 points more in the office. If the two simply added up, women in manual work would have 10 + 8 + 4 = **22** per cent. They have 30. So the combination lies **8 points above the sum**.
:::

If a group lies on the sum of its positions, we call the pattern **additive**. If it lies above or below, something belongs to the combination itself. Statisticians speak of an interaction. The figure shows both. Each bar starts with the 10 per cent of men in office work. The parts marked +8 and +4 below the dashed line go along with manual work and with being a woman. The part above this line belongs to the combination.

![Four bars for back pain. Men: office work 10, manual work 10 plus 8. Women: office work 10 plus 4, manual work 10 plus 8 plus 4. A dashed line marks this sum of 22. A further part of 8 stands above it.](figures/sum.svg)

The word "sum" needs a scale. Here we added percentage points. Someone who thinks in ratios would say: manual work goes along with 1.8 times as much pain, so we expect 14 × 1.8 = 25 per cent among women. The extra part is then smaller. As with [differences and ratios](primer:absolute-and-relative-inequality#measures), a report has to name its scale. [For public health, additive scales are usually more telling.]{C4}

## Two models, two numbers {#models}

With four groups, we can do this by hand. With 48 or 384 strata, two multilevel models do it.

**The first model** is the empty one: an overall average and a level for each stratum. It splits the variation into a part between the strata and a part within them. [The share between strata is often called variance partition coefficient, or **VPC**. It is the same as the intraclass correlation.]{C5} It says how much the stratum tells you about a single person. People in the same position differ widely, so large shares are rare. [For neighbourhoods, schools and workplaces, most studies find less than 5 per cent, and more than 10 is an exception.]{C25} [The German study in the real-world example has 14 per cent, and its authors call this rather high.]{C24}

**The second model** adds the positions as characteristics: sex, education, age group. Each one gets its own coefficient, and no products are included. So this model predicts the sum for each stratum. What is left between the strata is how far they lie away from their sums.

The variance between strata falls from the first to the second model. [The fall as a share of the first variance is the proportional change in variance, or **PCV**.]{C6}

$$\text{PCV} = \frac{\text{variance in model 1} - \text{variance in model 2}}{\text{variance in model 1}}$$

::: example Both numbers
Model 1: variance between strata 40, within strata 360. VPC = 40 ÷ 400 = **10 per cent**.

Model 2: variance between strata 10. PCV = (40 − 10) ÷ 40 = **75 per cent**.

Three quarters of the differences between the strata follow the sums. One quarter does not.
:::

::: check
Two diseases have the same PCV of 90 per cent. For the first one, the VPC is 12 per cent, for the second one 0.5 per cent. What does this say?
+++
In both cases, the differences between strata mostly follow the sums. But for the second disease, there are hardly any differences to describe. The PCV is a share of something, and the VPC tells you how large this something is. Always read them together.
:::

## The pull goes to the sum {#small}

Both models also give an estimate for each stratum. Small strata have wavering averages. As in every multilevel model, they are [pulled](primer:multilevel-models#shrinkage), and here lies the point that surprises most readers. In the first model, the pull goes towards the average of all strata. In the second one, it goes towards the **sum of the stratum's own positions**.

::: example One stratum, two estimates
Ten people in a stratum have an average strain of 44 points. All strata together have 28. The sum of the positions of this stratum predicts only 20. Within strata, the variance is 400, so the average of ten people has a chance part of 400 ÷ 10 = 40.

- **Model 1** (variance between strata 40): weight 40 ÷ (40 + 40) = 0.5. Estimate: 28 + 0.5 × (44 − 28) = **36**.
- **Model 2** (variance between strata 10): weight 10 ÷ (10 + 40) = 0.2. Estimate: 20 + 0.2 × (44 − 20) = **24.8**.
:::

The first model knows nothing about the positions. The second one has learned from hundreds of other people with the same education, the same sex and the same age. This borrowed knowledge is why the approach works with many small strata.

The distance from the sum, here 24.8 − 20 = 4.8 points, is what a reader wants to know about a stratum. It needs an interval. Its spread is the square root of the variance between strata times (1 − weight), here √(10 × 0.8) = 2.8 points. So the interval goes from 4.8 − 5.5 to 4.8 + 5.5, or from **−0.7 to 10.3**. This stratum may lie on its sum or far above it.

::: pitfall "No exception found" is not "no exception"
[Shrinkage protects against false alarms. It also hides true exceptions in small strata.]{C7} The smallest strata are often those that intersectionality is about. If their intervals are wide, the honest sentence is "we cannot tell".
:::

::: check
In a study, the average of the largest stratum lies 6 points above its sum, and that of the smallest one 15 points above it. In the second model, the largest keeps 5.8 points and the smallest 2. Is the model unfair to the smallest?
+++
It answers another question: what would we expect if we asked many more people of this stratum? For the largest, the answer is nearly the observed average. For the smallest, a large part of the 15 points can be chance. Whoever wants to know more has to ask more people there.
:::

## What a high PCV does not say {#reading}

So much for single strata. Back to the PCV, the number for all of them. [In most studies with this approach, little is left beyond the sums.]{C23} Four conclusions are tempting then, and each of them goes too far.

- **"Then there is little inequality at the crossing."** The sum of three disadvantages can be a very large gap. Additive is no other word for small.
- **"Then no group is an exception."** [The PCV describes all strata together. A single stratum far away from its sum hardly changes it.]{C8} Look at the strata one by one.
- **"Then intersectionality is refuted."** [Evans and colleagues stress that the idea is about the conditions in which people live. Whether they leave a trace beyond the sum in one outcome does not decide about it.]{C9}
- **"Then this is a property of society."** The number follows from choices of the study. The women in manual work of our example lie 8 points above their sum, and 5 points above it on the scale of ratios. So [another scale can change the PCV, with the same people and the same answers]{C10}. Another set of positions changes it as well. You will see this in the practice.

Two more words of care. Strata differ for many reasons, so none of these numbers is an effect of being in a stratum. And a stratum with a bad average has many healthy members. With a VPC of 5 per cent, 95 per cent of the variation lies among people of the same stratum.

::: check
A newspaper writes: "Young women with low income are ill because of their threefold disadvantage." The study was a MAIHDA with a VPC of 3 per cent and a PCV of 95 per cent. Name two mistakes.
+++
First, the study describes differences and does not show causes. Second, most young women with low income are not ill: only 3 per cent of the variation lies between the strata. The PCV adds that the group lies about where the sum of its positions would put it.
:::

## Do we need this model? {#alternatives}

::: skip
Skip this section if you can name two other ways to describe many combinations of groups, and say when they are good enough.
:::

With so much left open, what does the approach add? This is debated. [Evans and colleagues see advantages over ordinary regression. Each stratum gets an estimate of its distance from the sum, no group has to serve as the norm, and the number of coefficients stays small.]{C11} [Mayuri Mahendran and colleagues (2022) compared six methods with simulated data. In small samples, MAIHDA was among the best at finding the true averages. In large ones, a simple table of averages and nearly all other methods did as well.]{C12} They recommend to choose by the question.

| Method | Good for | Weak point |
| :-- | :-- | :-- |
| Table of averages | Large strata, easy to read | Small strata waver |
| Regression with products | A few combinations named in advance | Many coefficients, each against a reference group |
| MAIHDA | Many strata, some of them small | Hides exceptions in small strata |

::: formal Both models
For person $i$ in stratum $j$, the first model is $y_{ij} = \beta_0 + u_j + e_{ij}$. The variance of $u_j$ is $\tau_1^2$, the one of $e_{ij}$ is $\sigma^2$. Then $\text{VPC} = \tau_1^2 / (\tau_1^2 + \sigma^2)$.

The second model has a column $x_{1j}, \ldots, x_{pj}$ for each category of each position, apart from one reference category:

$$y_{ij} = \beta_0 + \beta_1 x_{1j} + \ldots + \beta_p x_{pj} + u_j + e_{ij}.$$

All these columns belong to the stratum, because everybody in it has the same values. The sum of a stratum is $s_j = \beta_0 + \beta_1 x_{1j} + \ldots + \beta_p x_{pj}$, and $u_j$ with variance $\tau_2^2$ is the distance from it. The estimate is

$$\hat u_j = w_j\,(\bar y_j - s_j), \qquad w_j = \frac{\tau_2^2}{\tau_2^2 + \sigma^2/n_j},$$

with a standard deviation of about $\sqrt{\tau_2^2\,(1 - w_j)}$. It leaves out that the coefficients and variances are estimates themselves, so the true uncertainty is a little larger.
:::

## In a report {#report}

Whichever method you take, a reader needs the same facts. Name the positions and why you chose them, the number of strata, and the size of the smallest ones. Give both models with VPC and PCV, and the scale. Show the averages of all strata, and the distances from the sum with their intervals. Speak about conditions, such as low pay or a closed labour market, and not about flaws of a group. A map of strata can help to see where support is needed. It can also become a list of people to blame.
