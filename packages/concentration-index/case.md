Do richer people use more health care than poorer people with the same need? [The OECD compared income groups in 33 EU and OECD countries, mainly with the European Health Interview Survey of 2014.]{C29} Its report *Health for Everyone?* appeared in 2019, and chapter 3 rests on the concentration index. You will recalculate some of its results and test what depends on the chosen version.

## The question and the data {#question}

Every outcome in this example is a yes/no question: did a person see a specialist within 12 months, or take part in screening within the recommended period? The report treats two kinds of care differently. [For doctor visits and hospital stays, it adjusts for differences in health need and uses the standard index C. For preventive services, it uses unadjusted shares and the generalised index, abbreviated GCI.]{C30}

## Seeing a specialist {#specialists}

| [Per cent by income fifth]{C32} | Poorest | 2nd | 3rd | 4th | Richest | Published C |
| :-- | --: | --: | --: | --: | --: | --: |
| Germany | 60 | 62 | 66 | 66 | 69 | 0.029 |
| Poland | 44 | 51 | 56 | 57 | 67 | 0.075 |

You can check these values with the weights −0.8, −0.4, 0, 0.4 and 0.8. For Germany, the weighted average is (−48 − 24.8 + 0 + 26.4 + 55.2) / 5 = 1.76 points, and the mean of the five shares is 64.6 per cent. This gives C = 1.76 / 64.6 = 0.027. For Poland, the same steps give 0.076. The published values were calculated from individual people and unrounded data, so small differences are expected.

Both values are positive: at the same need, people with higher incomes are more likely to see a specialist, and the gradient is steeper in Poland. [The report found this advantage in 29 of 32 countries. A study for the year 2000 had found it in all OECD countries with data.]{C40}

## Who is more unequal in cancer screening? {#screening}

| [Colorectal screening, per cent]{C33} | Poorest fifth | Mean | Richest fifth | Published GCI |
| :-- | --: | --: | --: | --: |
| France | 53 | 64 | 67 | 0.025 |
| Poland | 16 | 20 | 23 | 0.013 |

[The report explains its choice: the generalised index ranks countries in the same way whether one measures who was screened or who was not. It adds that at equal relative inequality, the country with more users counts as more unequal.]{C31}

By this index, France is more unequal. The published numbers are enough to calculate the other views:

| [View]{C34} | Calculation | France | Poland | More unequal |
| :-- | :-- | --: | --: | :-- |
| C of the screened | GCI / μ | 0.039 | 0.065 | Poland |
| C of the unscreened | −GCI / (1 − μ) | −0.069 | −0.016 | France |
| Erreygers, E | 4 × GCI | 0.100 | 0.052 | France |
| Wagstaff, W | GCI / (μ(1 − μ)) | 0.109 | 0.081 | France |

The group values show why. Between the poorest and the richest fifth lie 14 points in France and 7 points in Poland. Compared with a mean of 20 per cent, the 7 points in Poland weigh more than the 14 points in France do compared with 64 per cent. If you look at the people without screening, the picture turns round again, because fewer people in France go without it.

Each row answers a legitimate question. "France is more unequal than Poland" is incomplete until the view is named.

:::check
Which single pair of numbers tells you fastest that the ranking of France and Poland depends on a value judgement?
+++
C of the screened and C of the unscreened. They point to different countries. [If both had pointed to the same country, the absolute view would have agreed as well.]{C26}
:::

## High in Spain, low in Sweden {#signs}

| [Colorectal screening, per cent]{C35} | Poorest fifth | Mean | Richest fifth | Published GCI |
| :-- | --: | --: | --: | --: |
| Spain | 19 | 26 | 35 | 0.028 |
| Sweden | 43 | 25 | 22 | −0.025 |

[The report describes the inequality as high in Spain and low in Sweden. It had sorted the countries into three groups by the value of the index.]{C36} In this order, a negative value counts as low. Yet the poorest fifth in Sweden was screened about twice as often as the richest fifth, and the two indices are almost equal in size.

The wording contains a second judgement: only an advantage of richer people counts as inequality. There can be good reasons for this view. Readers can only discuss it if the report says so. "Pro-rich in Spain, pro-poor in Sweden" would describe the table.

## What the report supports, and what stays open {#limits}

**Independent of the version.** [In 18 of 32 countries, people with higher incomes have a significant advantage in colorectal screening. In 12 there is no significant difference, and in Sweden and the United Kingdom the distribution favours people with lower incomes.]{C37} As long as the same people are counted, the sign is the same in every version, so the direction does not depend on the choice.

**Dependent on the version.** Rankings of countries, and labels such as high or low.

**The policy message.** [The report advises judging coverage and inequality together, because raising a low coverage can be more urgent than reducing inequality. Its example is Estonia, with little inequality and very low coverage.]{C38} For France and Poland this advice matters as well: the poorest fifth in France reaches a higher share than the richest fifth in Poland.

**Causes.** An index measures the gradient and leaves its causes open. [A study of 96,883 women in 28 European countries, with data from the same European survey, looked at types of screening programmes. For cervical screening, the gradients by income and education were smaller in countries whose programme covers the whole country than in countries where screening is left to women and their physicians.]{C39} This fits the idea that organised invitations help. Other differences between the countries could also explain it, because the study observed them at one point in time.
