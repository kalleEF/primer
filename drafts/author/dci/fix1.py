import sys, re; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/decomposing-the-concentration-index/"
edit(D + "explainer.md", [
 ("The European office of the WHO asked this question for 34 countries. [It split income-related inequality in self-rated health among five conditions of life. Income security and social protection made up 35 per cent of it, living conditions such as housing 29 per cent, social and human capital 19, health services 10, and work 7 per cent.]{C1} Such numbers draw attention, because they seem to say where a government should begin.",
  "The European Health Equity Status Report of the WHO asked this question for 34 countries. [It split income-related inequality in self-rated health among five conditions of life. Income security and social protection made up 35 per cent, living conditions such as housing 29 per cent, social and human capital 19, health services 10, and work 7 per cent.]{C1} Such numbers draw attention, because they seem to say where a government should begin. Look at them once more: they add up to 100, and the largest share belongs to income itself. You will soon see why both should make a reader careful."),
 ("A characteristic can only contribute to the inequality in health if two things are true.", "Pain can only be more frequent among poorer people by way of a characteristic if two things are true."),
 ("Without low education, there would be 10 × 0.36 = 3.6 points less pain in this model. This is 36 per cent of all pain. For no job, it is 20 × 0.12 = 2.4 points, or 24 per cent.", "In this model, 10 × 0.36 = 3.6 of the 10 points of pain belong to low education. This is 36 per cent of all pain. For no job, it is 20 × 0.12 = 2.4 points, or 24 per cent."),
 ("something that is common among poor people and has no link with pain.", "something that is common among poorer people and has no link with pain."),
 ("Skip this section if you can calculate a contribution from a coefficient, two means and a concentration index.\n:::\n\n|", "Skip this section if you can calculate a contribution from a coefficient, two means and a concentration index.\n:::\n\nThe sides of both rectangles come from four numbers: the coefficient, the mean of the characteristic, its own index, and the mean of the outcome.\n\n|"),
 (":::formal In general\nWith the regression", "This primer uses the usual, relative index. For an outcome of yes or no, the primer on the [concentration index](primer:concentration-index#bounded) shows other versions. Each of them multiplies the index and all contributions by the same number, so the contributions in per cent stay the same. This only holds if the index and the contributions come from the same version. The real-world example shows what happens otherwise.\n\n:::formal In general\nWith the regression"),
 ("In a third of the households, somebody smokes indoors (mean 0.30). The children there have asthma 6 percentage points more often.", "Of 100 children, 30 live in a household in which somebody smokes indoors (mean 0.30). These children have asthma 6 percentage points more often."),
 ("For a variable with several categories, add up the rows. In a Swedish study of mental health, [the ages 45 to 64 had a contribution of 14 per cent, and the ages from 65 on one of minus 16 per cent.]{C4} Together, age contributed about nothing. The article counted only the first row and named age among the important factors.\n\n[For outcomes of yes or no, many studies use probit models. Then the contributions depend on the category that is left out, which a linear model avoids.]{C5}",
  "For a variable with several categories, add up the rows. Each row compares one category with the one that is left out. With another category left out, every row changes, and only the sum has a meaning of its own.\n\nGladys Amroussia and colleagues (2017) studied mental health in northern Sweden. [The ages 45 to 64 had a contribution of 14 per cent, and the ages from 65 on one of minus 16 per cent.]{C4} Together, age contributed about nothing. The article counted only the first row and named age among the important factors.\n\nWhich regression fits an outcome of yes or no? Vasoontara Yiengprugsawan and colleagues (2010) compared three. [With a probit model, even the sum of a variable depends on the category that is left out. This does not happen with a linear model, but the authors reject it as well, because it ignores that the outcome is yes or no. They recommend a binomial model with an identity link.]{C5} Many studies still use the linear model, and so does the practice. With its data, both of the last two models give education 42 per cent of the index.\n\n:::check\nA table lists contributions to the inequality in smoking by type of household: single +12 per cent, single parent +5, couple with children −14. Couples without children are left out. What do you write about the type of household?\n+++\nAs a whole, it goes along with 3 per cent of the inequality. The 12 per cent for single people compare them with couples without children only. With another category left out, this row would have another value, and the sum would still be 3.\n:::"),
 ("[The rest becomes zero, and nothing has been explained. The method has only found that inequality along the ranking goes along with the ranking.]{C6} With income in place of the rank, almost the same happens.\n\nSo look for income in the table before you read \"the model accounts for 90 per cent\". Its contribution is the part of the inequality for which the study has no other name.",
  "[The rest becomes zero, and nothing has been explained. The method has only found that inequality along the ranking goes along with the ranking.]{C6} With income in place of the rank, almost the same happens.\n\nSo look for income in the table before you read \"the model accounts for 90 per cent\". Its contribution contains the part of the inequality for which the study has no other name, and a piece of the characteristics that go along with income. The five shares of the WHO report add up to 100, and one of them is income security. Its text does not say where a rest went.\n\nHow should a report handle this? [Roselinde Kessels and Guido Erreygers (2016) call it misleading to put the ranking variable into the regression.]{C6} Yet it is common. [The handbook of the World Bank adds that the rest should be close to zero if the model is a good one]{C18}, which rewards exactly this trick. This primer advises to leave income out, or to show both versions, and to treat a large rest as an open question.\n\n:::check\nA table on tooth decay shows: income 58 per cent, education of the parents 21, sweets 11, place of residence 6, rest 4. The families were ranked by income. What have the authors found out?\n+++\nThat 38 per cent of the inequality go along with education, sweets and place of residence among families with the same income. The 58 per cent and the small rest follow from the method: income describes the change along the ranking by income. Without income, the rest would be larger, and the other three would take over some of the 58 per cent.\n:::"),
 ("How much can this matter? Researchers in Lund compared two methods with data on Swedish twins. [In the usual decomposition, education contributed 28 per cent to the inequality in health. With another method that also lets the ranking change, its contribution was close to zero. Within pairs of twins, neither method found one.]{C9}",
  "How much can this change a result? Gawain Heckley, Ulf-Göran Gerdtham and Gustav Kjellsson (2016) compared two methods with data on Swedish twins. [In the usual decomposition, education contributed 28 per cent to the inequality in health. A second method, which also lets the ranking change, found no clear link between years of schooling and the index. Within pairs of twins, neither method found one.]{C9} These are the results of one study, and \"no clear link\" is no proof that there is none."),
 (":::pitfall The word \"determinant\"\nMany articles write that determinants \"explain\" the inequality. Write \"goes along with\", and add the other characteristics of the model. Another list of characteristics gives other contributions.\n:::",
  ":::pitfall The word \"determinant\"\nMany articles write that determinants \"explain\" the inequality. Write \"goes along with\", and add the other characteristics of the model. Another list of characteristics gives other contributions.\n:::\n\n**The numbers are estimates.** Coefficients, means and indices come from a sample, so each contribution needs an interval. Percentages are the least certain, above all if the index itself is small, because it stands in the denominator. In the practice, education goes along with 75 per cent of the inequality in smoking, and the interval reaches from about 59 to 104. The bootstrap repeats the whole calculation with new samples of people, and the practice shows how."),
])
open(D + "case.md", "w").write('''## Question and data {#data}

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

[All characteristics together make up 79 per cent, 39 of them the income of the parents. The rest is 21 per cent.]{C14} With income in the model, the explainer promised a rest close to zero. Something seems wrong, and another table of the article helps. [In the five income groups, from the poorest to the richest, 38.6, 29.9, 24.0, 21.5 and 16.8 per cent of the children had no certificate, 25.7 per cent of all.]{C15}

:::check
Estimate the concentration index from these five shares, as if the groups had the same size. Their weights are −0.8, −0.4, 0, 0.4 and 0.8. What do you notice?
+++
−0.8 × 38.6 − 0.4 × 29.9 + 0.4 × 21.5 + 0.8 × 16.8 = −20.8. Divided by 5, this is −4.2, and divided by the mean of 26.2 it is −0.16. Differences within the five groups add a little, but not enough for −0.224.
:::

For outcomes of yes or no, one version of the index divides by 1 minus the mean. Here this is 0.743, and −0.16 becomes about −0.22. So the article most likely prints this version as the index, while its contributions are products of the usual kind, such as 0.137 × −0.096. In the usual version, the index is about −0.166, and all contributions are a third larger:

| | As printed | In one version |
| :-- | --: | --: |
| Income of the parents | [39%]{C14} | [52%]{C16} |
| Education of the parents | [18%]{C14} | [25%]{C16} |
| Number of brothers and sisters | [8%]{C14} | [10%]{C16} |
| Mental health of the child | [6%]{C14} | [8%]{C16} |
| All others | [8%]{C14} | [11%]{C16} |
| **Rest** | [**21%**]{C14} | [**−6%**]{C16} |

Now the rest is close to zero, as expected. The right column and its reason are our calculation. The article does not say which version it prints.

## Read it like a reviewer {#reading}

:::check
[The authors conclude that the inequality would largely disappear if all children had the same characteristics, and they call mental health a central target for making it smaller. In another place, they write that they did not study whether poor mental health causes trouble at school.]{C17} What do you write to them?
+++
The first two sentences are forecasts, and the third one takes away their ground. Half of the contributions belong to the income of the parents, which also ranks the families. That inequality along incomes goes along with income is no discovery. The coefficient of 0.33 is an association: trouble at school can also be a reason for a prescription. And better treatment would change the average, while a contribution assumes that the total stays and only the spread becomes even.
:::

## What the numbers support, and what stays open {#limits}

- **A pattern among all children born in 1991.** The study covers a whole year of births, so chance plays a small role for the index. For the contributions, the article gives no intervals.
- **Who is missing.** The poorest of the five groups has 20,881 children, the richest 24,702. The article does not say why the groups differ in size.
- **The measure of health.** A prescription needs a doctor. Children without a diagnosis count as healthy, and access to care can differ between families.
- **The model.** The authors used a probit model. With it, even the contribution of a whole variable depends on the categories that were left out.
''')
