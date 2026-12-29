## Ten points between two kinds of families {#question}

A survey asks parents about their mental health and turns the answers into a score from 0 to 100, with more points for better health. Parents who live as a couple reach 70 points on average, single parents 60. Couples also have more money: 2,800 against 1,600 euros a month per person, adjusted for the size of the household. All numbers are invented.

In each group, the researchers draw a regression line. With 1,000 euros more, the score is 6 points higher among single parents and 4 points higher among couples.

:::check
Suppose single parents had the income of the couples. Would the gap close? Estimate with the numbers above before you open the answer.
+++
Only in part. The incomes differ by 1,200 euros. Along the line of the single parents, this is worth 1.2 × 6 = 7.2 points, along the line of the couples 1.2 × 4 = 4.8 points. Some points remain in both cases. How to choose between 7.2 and 4.8, and how to read the rest, is the subject of this primer.
:::

## When a table of groups is not enough {#motivation}

Health differs on average between apprentices and pupils, between people with and without work, between single parents and couples. A natural next question is what else differs between them. Usually, the answer is a long list, and many entries are quantities: income, age, hours of work. The method of Kitagawa needs a table with one row for each kind of person. With ten characteristics, this table would have thousands of rows, most of them without anybody in them. Regression solves the problem. It says in a few numbers how the outcome goes along with each characteristic.

Sandra Chyderiotis and colleagues (2020) did this for young people in France. [In 2017, about 46 per cent of the apprentices smoked every day at the age of 17, but only 22 per cent of the pupils at high schools.]{C1} What goes along with this gap? [Cannabis came first, with 13 to 17 per cent of the gap, and the money that the young people receive second, with 9 to 13 per cent.]{C2} [The place of money is uncertain, because its intervals contain 0.]{C24} [All measured characteristics together made up 29 to 51 per cent, depending on the year and the model. Without cannabis and alcohol, it was 18 to 35 per cent.]{C2} The rest remained between young people who were alike in all measured characteristics.

These last numbers show a theme of this primer. The result depends on the list of characteristics, and some of them, like cannabis, may simply be companions of the outcome.

[Two economists, Ronald Oaxaca and Alan Blinder, made this analysis popular in 1973. It is often used to ask why one group earns more than another.]{C3} Today, it is common in research on health inequalities as well.

You will learn to calculate both parts from two regressions, to read a table with the contributions of single variables, to choose the coefficients, and to judge what the result shows. The primer continues the [Kitagawa decomposition](primer:kitagawa-decomposition).

## The same picture, with a quantity {#idea}

:::skip
Skip this section if you can draw both parts into a figure with two regression lines and the means of two groups.
:::

You know the picture from [two rates](primer:kitagawa-decomposition#idea): two lines, and on each line a point for the population. One thing changes. The horizontal axis now shows a quantity, the income, and the lines come from two regressions, one in each group.

A regression line runs through the means of its data. So the point with the average income and the average score of a group lies on its line, and the distance between the two points is the gap.

![Two rising lines. The horizontal axis is the monthly income in 1,000 euros, the vertical one the score of mental health. The steeper line of the single parents runs through the point 1.6 and 60, the higher line of the couples through 2.8 and 70. A dashed line in the middle rises by 6.0 points between the two incomes: the composition part. At the average income of 2.2, the two lines are 4.0 points apart: the remaining part.](figures/lines.svg)

The dashed line is the average of both lines. Follow it from 1,600 to 2,800 euros, and it rises by 6.0 points.

The way from the single parents to the couples has two pieces again. The first one leads **along the lines**, from the lower to the higher income. This is the composition part, measured on the dashed line. The second one leads **from one line to the other**, at the same income. This is the remaining part.

## The calculation {#steps}

:::skip
Skip this section if you can calculate both parts from the means and the coefficients of two regressions.
:::

The calculation needs the means of both groups and the two lines. We take couples minus single parents, because more points mean better health: this way round, the gap is a positive number. For an outcome such as illness, the group that is worse off usually comes first.

| | Single parents | Couples | Difference | Average |
| :-- | --: | --: | --: | --: |
| Income, 1,000 euros | 1.6 | 2.8 | **1.2** | 2.2 |
| Points per 1,000 euros | 6 | 4 | −2 | **5** |
| Score at income zero | 50.4 | 58.8 | 8.4 | |
| Average score | 60 | 70 | 10 | |

- **Composition part:** [the difference between the means, multiplied by a coefficient]{C5}, here by the average of both. 1.2 × 5 = 6.0 points.
- **Remaining part:** the rest of the gap. 10 − 6.0 = 4.0 points. You can check it in the picture. At the average income of 2,200 euros, the lines stand at 63.6 and 67.6 points.

Articles have many names for the two parts. The first one is called explained part, endowments or characteristics, the second one unexplained part, coefficients or residual.

:::formal In general
In each group $g$, the regression $y = a_g + \sum_j b_{gj} x_j$ goes through the means: $\bar y_g = a_g + \sum_j b_{gj} \bar x_{gj}$. With the reference coefficients $b^*_j$, the gap between the groups A and B is

$$\bar y_A - \bar y_B = \underbrace{\sum_j (\bar x_{Aj} - \bar x_{Bj})\, b^*_j}_{\text{composition}} + \underbrace{(a_A - a_B) + \sum_j \left[ \bar x_{Aj} (b_{Aj} - b^*_j) + \bar x_{Bj} (b^*_j - b_{Bj}) \right]}_{\text{remaining}}$$

With $b^*_j = (b_{Aj} + b_{Bj})/2$, the last sum becomes $\sum_j (b_{Aj} - b_{Bj})(\bar x_{Aj} + \bar x_{Bj})/2$.
:::

:::check
Day workers sleep 7.0 hours on average, night workers 6.0. Their ways to work take 1.0 and 1.5 hours a day. With one hour more on the way, day workers sleep 0.4 hours less, and night workers 0.8 hours less. Calculate both parts for day minus night workers.
+++
The means differ by 1.0 − 1.5 = −0.5 hours on the way. The average coefficient is −0.6. Composition: −0.5 × −0.6 = +0.3 hours. Remaining: 1.0 − 0.3 = 0.7 hours. So 0.3 of the 1.0 hours go along with shorter ways to work.
:::

## Several characteristics at once {#several}

:::skip
Skip this section if you can read a table with contributions of single variables, and say why a contribution changes when another variable joins the model.
:::

Couples have more money, and more of them have somebody to confide in, 85 against 60 per cent. A regression with both characteristics gives new coefficients. [The composition part then becomes a sum with one term for each of them.]{C6}

| | Difference of the means | Average coefficient | Contribution |
| :-- | --: | --: | --: |
| Income, 1,000 euros | 1.2 | 4 | 4.8 |
| Somebody to confide in | 0.25 | 8 | 2.0 |
| **Composition part** | | | **6.8** |
| **Remaining part** | | | **3.2** |

A characteristic with the answers yes and no counts as 1 and 0, so its mean is a share: 0.85 − 0.60 = 0.25.

The contribution of income has fallen from 6.0 to 4.8. Why? Parents with more money also have somebody to confide in more often. In the first model, income took credit for some of this. A contribution belongs to a model and is no property of the variable.

Contributions can also be negative. If single parents were younger, and younger parents had higher scores, age would make the gap smaller than it could be. Equal ages would then widen it.

[With groups as the only characteristics, an outcome of yes or no and average coefficients, the method gives exactly Kitagawa's result.]{C4}

## Rows that nobody should read {#rows}

:::skip
Skip this section if you can say why the remaining part has to be read as a whole.
:::

Software prints a row for each variable in the remaining part as well. It is tempting to read them: "Income works against the couples, −4.4 points." Go back to the first table, and see what happens to this row.

The remaining part of 4.0 points consists of the different levels at income zero, +8.4, and of the different slopes, −2 × 2.2 = −4.4. Now count the income from 1,000 euros on. Then, 0 stands for 1,000 euros, and all means are 1 lower. The levels at this new zero are 56.4 and 62.8, a difference of +6.4. The row of the slopes becomes −2 × 1.2 = −2.4. The sum is 4.0 as before, but both rows have changed, although nothing happened to the parents.

[For the remaining part, single rows depend on where a variable has its zero. Ben Jann (2008) therefore allows readings only for variables with a natural zero.]{C7} Income has one, and yet somebody may count from another point. A score of social support from 11 to 55 has none at all. This primer goes the safe way and reads the remaining part as a whole. [For a variable with several categories, the rows also depend on the category that is left out.]{C8}

:::pitfall Which rows can be read?
In the composition part, read the contribution of each variable. For a variable with several categories, add up its rows first. [Their sum does not depend on the category that is left out.]{C8} In the remaining part, read only the total.
:::

:::check
Now count the income from 2,200 euros on, the average of both groups. What do both rows of the remaining part become, and their sum?
+++
At 2,200 euros, the lines stand at 63.6 and 67.6 points, so the row of the levels is +4.0. The average income lies at the new zero, so the row of the slopes is −2 × 0 = 0. The sum is 4.0 again. With this zero, income seems to have nothing to do with the remaining part. With the first one, its row was −4.4.
:::

## Which coefficients? {#coefficients}

:::skip
Skip this section if you can say which question belongs to the coefficients of either group, to their average and to a pooled regression.
:::

The question at the beginning had two answers, 7.2 and 4.8 points. Each of them belongs to a question of its own.

| Coefficient of income | Composition | Remaining | The question behind it |
| :-- | --: | --: | :-- |
| 6, single parents | 7.2 | 2.8 | How much would single parents gain with the income of the couples and their own coefficient? |
| 4, couples | 4.8 | 5.2 | How much would couples lose with the income of the single parents and their own coefficient? |
| 5, average | 6.0 | 4.0 | No direction: both groups count equally. |

Some articles use the coefficients of a pooled regression with all people. [This regression needs a variable for the group. Without it, the other coefficients take over a piece of the gap, and the composition part comes out too large.]{C9}

The choice can change the message. [In a handbook of the World Bank, the composition part of a gap in the height of children in Vietnam ranges from 97 to 120 per cent, depending on the coefficients.]{C10} So choose the coefficients from the question, before you see the results, and report how far the other choices lead.

## What the parts say, and what they do not {#meaning}

:::skip
Skip this section if you can name two reasons why a composition part of 60 per cent is no effect of the characteristics.
:::

The calculation is finished. What may a report say about it?

- **The composition part describes.** 6 of the 10 points go along with the different incomes. [Nothing in the method takes care of confounding. Reading the part as the effect of equal incomes needs the assumptions of a causal analysis.]{C11} They are the topic of the primer "Causal questions in social epidemiology" in this area. Illness, for example, can lower the score and the income.
- **Some characteristics are consequences.** Single parents have less money partly because they are alone with their children. Their income is then a way in which the gap arises. A large composition part says nothing about whether the gap is fair.
- **The remaining part has no name.** [It is often called discrimination. It also contains every characteristic that is missing in the model.]{C12} With another list of variables, it changes.
- **The model is part of the result.** Both parts rest on straight lines. If one group has no people with a high income, its line is a guess there. For an outcome of yes or no, a line can even leave the range from 0 to 100 per cent, above all if the outcome is rare or very frequent. [For such outcomes, there are versions with logistic regression.]{C13} The idea stays the same, and all points of this list hold for them too.

:::check
A press text on the two kinds of families says: "60 per cent of the mental health problems of single parents are explained by low income. With a benefit that closes the income gap, they would be gone." Find three mistakes.
+++
First, the 60 per cent belong to the gap of 10 points, and not to all problems of single parents. Second, "explained by" sounds like a cause, but the part only goes along with the income. Illness can also lower the income. Third, the forecast assumes that new money would act like the money that people have today, and even then 4 points would remain with average coefficients.
:::

## How sure are the parts? {#uncertainty}

:::skip
Skip this section if you know what is uncertain in both parts, and how a bootstrap gives an interval.
:::

With data from a sample, the means and the coefficients are both uncertain, and both parts inherit this. Coefficients vary more than means, above all in a small group. So a part can look large and still have an interval that reaches from almost nothing to half of the gap. The usual way is the bootstrap: draw new samples of people from both groups, fit both regressions again, and take the middle 95 per cent of the results. The practice does this for both parts and for single contributions. In a paper, each of these numbers needs its interval.

## In short {#summary}

| | Composition part | Remaining part |
| :-- | :-- | :-- |
| Question | What goes along with different characteristics? | What remains between people who are alike in them? |
| Calculation | difference of the means × coefficient, for each variable | the rest of the gap |
| Rows of single variables | may be read | depend on zero points and categories |
| Take care | depends on the coefficients and the model | contains everything that was not measured |

A sentence for a report: "Single parents score 10 points lower than couples. 6 of these points go along with their lower income, and 4 remain at the same income, with averages of the coefficients of both groups. The analysis does not show what would happen if the incomes were equal."
