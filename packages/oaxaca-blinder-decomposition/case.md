## Question and data {#data}

Unemployed people report mental distress more often than employed ones. Is this about money, about lost contacts, or about something else? Anna Brydsten and colleagues (2018) asked this in northern Sweden. [They used a health survey from 2014 with 10,407 people aged 16 to 65 who had work or were looking for it, 7.7 per cent of them unemployed.]{C17} [Distress means three or more of twelve signs in the GHQ-12, a short questionnaire on mental health.]{C15}

They split the gap between unemployed and employed people with a version of the Oaxaca-Blinder decomposition for outcomes of yes or no, separately for women and men and for three ages. The coefficients came from a pooled regression of both groups.

## Published numbers {#numbers}

The result for women aged 40 to 65 (their Table 4):

| | Unemployed | Employed | Gap |
| :-- | --: | --: | --: |
| Women with distress | [28.6%]{C18} | [14.2%]{C18} | [14.4 points]{C18} |

Contributions to the composition part, in percentage points:

| Group of characteristics | Contribution |
| :-- | --: |
| Education, partner and occupational class | [−3.3]{C19} |
| Income, savings at hand, trouble paying bills | [+5.4]{C19} |
| Support, trust in others, social life | [+5.5]{C19} |
| Trust in health care and unemployment benefits | [+1.7]{C19} |
| **Composition part** | [**9.3**]{C19} |
| **Remaining part** | [**5.1**]{C19} |

The article heads these columns with "log odds" and prints 0.286, 0.142 and so on. Log odds are the logarithm of share ÷ (1 − share), so the way back is exp(0.286) ÷ (1 + exp(0.286)) = 0.57. This would mean that 57 per cent of the women are in distress, so the numbers can only be shares. Read tables with such a test in mind.

## Read it like a reviewer {#reading}

About 65 per cent of the gap goes along with the characteristics. The rows show where to look. Money and contacts contribute about the same.

:::check
The explainer warned of pooled regressions. What do you have to find out about this one, and why?
+++
Whether it contained a variable for the group. Without it, money and contacts would take over a piece of the gap, and the 65 per cent would be too high. [The authors describe a pooled model "as an additional variable"]{C22}, which most likely means that the group was in it. A clear sentence in the methods would have spared the reader this guess.
:::

:::check
The first row is negative. Its largest part is education with −1.8 points. At this age, more of the unemployed had a low education. What does the minus sign say?
+++
The row is a product: the difference in education between the two groups, times the coefficient. The article shows the education of the unemployed for women and men together, and it is lower. If this also holds for women, the minus sign means that women with less education report distress less often in this model, at the same income, support and so on. Then their lower education makes the gap smaller than it could be. With the same education in both groups, the gap would be about 1.8 points larger. The text of the article says the opposite, that education was "increasing the health gap". In such a case, trust the arithmetic of the table. The row does not say that education harms anybody. It describes who reports distress among people with the same money and contacts.
:::

:::check
A newspaper writes: "Two thirds of the distress of unemployed women are caused by a lack of money and friends." Name two mistakes.
+++
First, the 65 per cent belong to the gap of 14.4 points, and not to all distress of the unemployed, which is 28.6 per cent. Second, the analysis shows no cause. All questions were asked at the same time. Women in distress may see their bills and their friends in a darker light, or lose contacts and jobs because of their distress.
:::

The groups differ a lot. [Among men aged 26 to 39, the composition part was 92 per cent of the gap, among women of this age 42 per cent.]{C20} The groups of the unemployed are small, though: behind the table above stand [at most 172 unemployed women, and fewer after people with missing answers were left out.]{C23} Differences of this kind need intervals before anybody builds a story on them, and the article gives none.

## What the numbers support, and what stays open {#limits}

- **A pattern worth following.** Trouble paying bills is the largest single contribution among women of this age, with 3.6 of the 14.4 points. Trust in others follows with 2.8. [The article marks these two as different from zero, together with education, sports events and trust in health care. Savings at hand, with 1.5 points, are not among them.]{C19}
- **Consequences among the characteristics.** Losing a job lowers the income. The contribution of money therefore contains a way in which unemployment works. It is no sign that the unemployed were different from the start.
- **Who answered.** [About half of the invited people took part, and people with missing answers were left out.]{C21} If distressed people without work answered less often, the gap is too small.
- **One point in time.** [The authors name the two directions between unemployment and health as a limit of their data.]{C21} A decomposition cannot separate them.
- **The label "unexplained".** The authors mention that the remaining part can be read as unequal treatment if nothing is missing in the model. Nobody can check this condition with the data.
