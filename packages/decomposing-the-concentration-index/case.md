## Question and data {#data}

In Sweden, almost all young people begin the upper secondary school, but not all of them finish it. Those who do not are more often from poorer families. Masoud Vaezghasemi and colleagues (2020) asked what else goes along with this inequality. The health of the children was one of their candidates.

[They used registers on a complete year of births in Sweden, 1991 with 116,812 children. Who of them had no certificate in 2010, at the age of 19?]{C10} [Poor mental health meant a prescription for a mental disorder in the last five years.]{C11} Families were ranked by the average income of the parents over ten years.

## Published numbers {#numbers}

[The concentration index was −0.224, with an interval of about −0.232 to −0.216: school without a certificate is concentrated among children from poorer families.]{C12} Two rows of the decomposition (their Table 2):

| | Coefficient | Share of the outcome | Own index | Contribution |
| :-- | --: | --: | --: | --: |
| Poor mental health of the child | [0.326]{C13} | [0.137]{C13} | [−0.096]{C13} | [5.9%]{C13} |
| No parent born in Sweden | [−0.002]{C13} | [−0.001]{C13} | [−0.546]{C13} | [−0.2%]{C13} |

:::check
The two rows are like a lesson on the two ingredients. Explain why one contributes something and the other one nothing.
+++
Poor mental health has the strongest link of all characteristics: 33 percentage points more children without a certificate. It is only somewhat more frequent in poorer families, so the contribution stays small: 0.137 × −0.096 = −0.013, or 6 per cent of −0.224. Children without a parent born in Sweden live far more often in poorer families. But at the same income, education of the parents and so on, they finish school as often as others. A tall rectangle without width has no area.
:::

## Do the numbers fit together? {#fit}

[All characteristics together make up 79 per cent, 39 of them the income of the parents. The rest is 21 per cent.]{C14 C15} With income in the model, the explainer promised a rest close to zero. Something seems wrong, and another table of the article helps. [In the five income groups, from the poorest to the richest, 38.6, 29.9, 24.0, 21.5 and 16.8 per cent of the children had no certificate, 25.7 per cent of all.]{C19}

:::check
Estimate the concentration index from these five shares, as if the groups had the same size. Their weights are −0.8, −0.4, 0, 0.4 and 0.8. What do you notice?
+++
−0.8 × 38.6 − 0.4 × 29.9 + 0.4 × 21.5 + 0.8 × 16.8 = −20.8. Divided by 5, this is −4.2, and divided by the mean of 26.2 it is −0.16. Differences within the five groups add a little, but not enough for −0.224.
:::

For outcomes of yes or no, [Wagstaff's version](primer:concentration-index#versions) of the index divides the usual one by 1 minus the mean. Here this is 0.743, and −0.16 becomes about −0.22. So the article most likely prints this version as the index, while its contributions are products of the usual kind, such as 0.137 × −0.096. In the usual version, the index is about −0.166, and all contributions are a third larger:

| | As printed | In one version |
| :-- | --: | --: |
| Income of the parents | [39%]{C14} | [52%]{C20} |
| Education of the parents | [18%]{C14} | [25%]{C20} |
| Number of brothers and sisters | [8%]{C14} | [10%]{C20} |
| Mental health of the child | [6%]{C14} | [8%]{C20} |
| All others | [8%]{C14} | [11%]{C20} |
| **Rest** | [**21%**]{C14} | [**−6%**]{C20} |

Now the rest is close to zero, as expected. The right column and its reason are our calculation. The article does not say which version it prints.

## Read it like a reviewer {#reading}

:::check
[The authors conclude that the inequality would largely disappear if all children had the same characteristics, and they call mental health a central target for making it smaller. In another place, they write that they did not study whether poor mental health causes trouble at school.]{C16} What do you write to them?
+++
The first two sentences are forecasts, and the third one takes away their ground. Half of the contributions belong to the income of the parents, which also ranks the families. That inequality along incomes goes along with income is no discovery. The coefficient of 0.33 is an association: trouble at school can also be a reason for a prescription. And better treatment would change the average, while a contribution assumes that the total stays and only the spread becomes even.
:::

## What the numbers support, and what stays open {#limits}

- **A pattern among all children born in Sweden in 1991.** Children who came to the country later are missing, so the row on the origin of the parents says nothing about them. The study covers a whole year of births, so chance plays a small role for the index. For the contributions, the article gives no intervals.
- **Who is missing.** The poorest of the five groups has 20,881 children, the richest 24,702. The article does not say why the groups differ in size.
- **The measure of health.** A prescription needs a doctor. Children without a diagnosis count as healthy, and access to care can differ between families.
- **The model.** The authors used points from a probit model and do not say how they calculated them. If they belong to an average person, even the contribution of a whole variable depends on the category that was left out.
