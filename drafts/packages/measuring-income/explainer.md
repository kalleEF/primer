## Whose money is it? {#motivation}

Social epidemiology often compares the health of people with little and with much money. [For Germany, Thomas Lampert and colleagues (2019) estimated that men in the lowest of five income groups live 8.6 years less than men in the highest. Among women, the difference is 4.4 years.]{C1} Such numbers look simple: sort people by income, then compare their lives.

The sorting is the difficult part. A person who lives alone has 1,500 euros a month, and a couple with two children has 3,000 euros. Who has the lower income? The family has twice the money, and four people live on it. Surveys mostly ask for the income of a household, while health belongs to persons. So a rule has to turn the money of a household into the position of everybody in it.

The most common rule in Europe places the family below the person who lives alone. Another one, used as well, places them side by side. These rules decide who stands at the bottom of a society, and with it how unequal health looks.

This primer follows the money from the household to the position of a person. Then it asks what the number leaves out. How income compares with education and occupation is a topic of the overview on [measures of social position](primer:measures-of-social-position).

## What counts as income? {#what}

:::skip
Skip this section if you can say what disposable household income is, and when you would take a person's own wage.
:::

People receive money from many sources: wages, a business, pensions, child benefit, rent, interest. They also pay taxes and social contributions. [Disposable income is what remains: everything that all members of the household receive, minus taxes and social contributions.]{C2} This is the money that people can spend, so most studies of health and living conditions use it.

Why the household? People who live together usually share a kitchen, a heating bill, and a good part of their money. A father who stays at home with his children has no wage of his own. This does not make him the poorest person in town.

The wage of a person is still useful for another question. It says something about the position on the labour market, and about the money that somebody controls alone. Choose the measure by what you want to describe:

| Measure | What it describes |
| :-- | :-- |
| Own wage | A person's position on the labour market |
| Disposable household income | What a household can spend |
| Equivalised disposable income | The standard of living of each member |

The third row needs a new idea, because households differ in size.

## One household, one common measure {#scale}

Two adults do not need two flats, two fridges and twice the heating. They need more than one person, but less than double. An *equivalence scale* puts this into numbers. [The modified OECD scale counts the first adult as 1.0, each further person aged 14 or older as 0.5, and each child under 14 as 0.3. The income is divided by the sum, and every member of the household gets the result.]{C3}

:::example The family and the person living alone
The couple with two small children counts 1.0 + 0.5 + 0.3 + 0.3 = 2.1. Its 3,000 euros become 3,000 ÷ 2.1 = 1,429 euros. The person who lives alone counts 1.0 and stays at 1,500 euros.

In words: the family lives about as well as a person alone would live on 1,429 euros. So each member of the family stands a little lower, although the household has twice the money.
:::

Where do 0.5 and 0.3 come from? They are a convention. Behind them stand two extremes. If a household could share everything, a second person would cost nothing, and total income would be the right measure. If nothing could be shared, each person would need the same as the first, and income per head would be right. Heating is close to the first extreme, and food to the second.

A third rule in frequent use divides by the square root of the number of people. The table shows how many single persons each household counts for:

| | Total | Square root | Modified OECD | Per head |
| :-- | --: | --: | --: | --: |
| One adult | [1]{C4} | [1]{C4} | [1]{C4} | [1]{C4} |
| Two adults | [1]{C4} | [1.4]{C4} | [1.5]{C4} | [2]{C4} |
| Two adults, two children | [1]{C4} | [2.0]{C4} | [2.1]{C4} | [4]{C4} |

:::check
A couple without children has 2,700 euros. Calculate the equivalised income with the modified OECD scale and per head. Where does the couple stand in comparison with the person living alone on 1,500 euros?
+++
With the modified scale: 2,700 ÷ 1.5 = 1,800 euros, so the couple stands higher. Per head: 2,700 ÷ 2 = 1,350 euros, so it stands lower. The order of two households can depend on the rule alone.
:::

The figure shows the same for three households. Each line is one household, and its points are the income under the four rules. The line of the person living alone is flat, because one person counts 1 under every rule. The lines of the couple and of the family fall from left to right and cross the flat line.

![Income of three households under four rules. The person alone stays at 1,500 euros. The couple has 2,700 euros in total, 1,909 with the square root, 1,800 with the modified OECD scale and 1,350 per head. The family has 3,000 in total, 1,500 with the square root, 1,429 with the modified OECD scale and 750 per head.](figures/rules.svg)

Which rule is right? [No single standard has emerged. The handbook of the Canberra Group (2011), written for statistical offices, adds that the OECD recommends no scale for general use, and that the choice affects comparisons of poverty and inequality.]{C5} So choose the rule before you see the results, name it, and repeat the analysis with a second one.

:::formal The rules as formulas
Let $Y$ be the disposable income of the household, $A$ the number of people aged 14 or older, $K$ the number of children under 14, and $n = A + K$.

$$e_\\text{modified} = \\frac{Y}{1 + 0.5\\,(A - 1) + 0.3\\,K} \\qquad e_\\text{root} = \\frac{Y}{\\sqrt{n}}$$

The total income, the square root and the income per head belong to one family, $Y / n^\\theta$, with $\\theta = 0$, $0.5$ and $1$. The larger $\\theta$, the less a household is assumed to share.
:::

## From euros to a position {#position}

Now every person has an income that can be compared. Three ways lead from here to a position.

**Fifths.** Sort all people by equivalised income and cut the row into five equal parts. [Persons are counted, so a family of four counts four times.]{C6} The [concentration index](primer:concentration-index) uses the same row without cutting it.

**Distance from the middle.** The median is the income of the person in the middle of the row. [In the European Union, people with less than 60 per cent of the median count as at risk of poverty.]{C7} With a median of 1,900 euros, the line is at 1,140 euros. The lowest fifth always holds 20 per cent of the people. The group below this line can be larger or smaller.

**The amount.** A model can also take the euros themselves. Then the form needs a thought. An extra 200 euros change a life on 900 euros more than a life on 6,000 euros. [In Sweden, Johan Rehnberg and Johan Fritzell (2016) followed 801,017 people. Mortality was lower at higher incomes, and the curve became flatter towards the top.]{C8} Many models therefore use the logarithm of income, which counts per cent in place of euros.

:::pitfall Per 1,000 euros
[Sakari Karvonen and colleagues (2021) tried 121 scales on data from Finland. The more each further household member counted, the more health differed per 1,000 euros of income.]{C9} One reason is plain arithmetic. If all incomes are divided by two, the same difference in health belongs to half as many euros, so the number per 1,000 euros doubles. Compare scales by fifths, or by per cent of income.
:::

:::check
A report says: "In our town, 20 per cent of the people belong to the lowest income fifth. This is alarming." Another says: "In our town, 20 per cent of the people have less than 60 per cent of the median." Which sentence tells you something?
+++
The second one. The lowest fifth holds 20 per cent of the people in every town, rich or poor, by construction. The share below 60 per cent of the median could be 5 or 30 per cent.
:::

## Who stands at the bottom? {#bottom}

The rule matters most for the lowest group. Think of a town in which two kinds of people have little money. Older people who live alone have low pensions, and many of them are ill. Families with children have more money in total, and most of their members are healthy.

If you sort by total income, the older people who live alone fill the lowest fifth. Say 30 per cent of them are in poor health, and 10 per cent of the highest fifth. The gap from the lowest to the highest fifth is 20 points. If you sort by income per head, the families move to the bottom. With 12 per cent in poor health, the gap shrinks to 2 points.

Nobody has become richer or healthier in between. The rule has changed who is compared. Real fifths are mixtures, so real changes are smaller, and in the practice you will see how large they are in a Polish survey.

:::check
A study uses income per head and finds hardly any difference in health between the lowest and the highest fifth. The authors conclude: "Income is not linked with health in this country." What would you ask them?
+++
Who is in the lowest fifth. Per head, large households with children end up there, and children and young parents are mostly healthy. Older people who live alone move up. Ask for the result with a second scale, and for people of similar age. The comparison of age groups may hide a link that exists within each of them.
:::

## What one number leaves out {#limits}

:::skip
Skip this section if you can name four things about a person's money that the income of the household last month does not show.
:::

**Who decides about the money.** [The calculation assumes that everybody in the household shares equally, and the handbook of the Canberra Group admits that this may not be entirely true.]{C10} Often one person answers for all. [In a study in Malawi, husbands and wives gave the same income of the wife in 6 per cent of the households.]{C11}

**The time.** [A full year covers the seasons, while the last month is easier to remember and fits the date of the interview.]{C12} A bad month can push somebody down for a while. A low position over many years is something else, and one interview cannot tell them apart.

**Wealth.** Two pensioners with 1,300 euros each live differently if one of them owns the flat. [Ilias Kyriopoulos and colleagues (2024) hold that wealth reflects financial security better than income, above all among older people.]{C13} [For the Canberra Group, income is the most important determinant of economic well-being for most people.]{C14} Both can be right, for different ages.

**What people do not say.** [In Austria, incomes from interviews could be replaced by incomes from registers. In 2010, the share at risk of poverty was 12.2 per cent with the interviews, and 2.5 to 3 points higher with the registers, write Stefan Angel and colleagues (2018).]{C15}

**The other direction.** [Health has an influence on income as well.]{C27} [After a diagnosis of cancer, incomes from work in Germany fell by 26 to 28 per cent within the year, as Diego Hernandez and Michael Schlander (2021) found.]{C16} So a gap in health between income groups describes a link in both directions. It does not tell what more money would do for health.

## People who do not answer {#missing}

Income is a private matter, and some people keep it to themselves. If you leave them out, you assume that they resemble all others. This can be wrong at both ends, among people with very little and with very much money.

There are three ways to deal with them. You can leave them out and say how many they are. You can show them as a group of their own, with their health beside the five fifths. Or you can estimate their income from their education, job and household. [The Robert Koch Institute does this in its health surveys.]{C17}

:::check
In a survey, 9 per cent do not state their income. In this group, 30 per cent are in poor health. Among all others, it is 14 per cent. The analysis leaves the 9 per cent out. What happens to the share in poor health, and what may happen to the gap between the fifths?
+++
With everybody, it is 0.09 × 30 + 0.91 × 14 = 15.4 per cent. Without them, it is 14 per cent, so the country looks healthier. The gap between the fifths depends on the incomes that these people have. If many of them stand at the bottom, the lowest fifth looks healthier than it is, and the gap looks smaller.
:::

## In a report {#report}

A reader can only judge an income gradient if the text answers five questions: whose income, before or after tax, for which time, with which scale, and what happened to missing answers. One sentence is enough:

"We used the net household income of the last month, divided by the modified OECD scale, formed fifths of all persons, and repeated the analysis with the square root scale. The 8 per cent without a stated income are shown as a separate group."

Education asks for other decisions. They are the topic of [measuring education](primer:measuring-education).
