## Whose money is it? {#motivation}

Social epidemiology often compares the health of people with little and with much money. [For Germany, Thomas Lampert and colleagues (2019) estimated that men in the lowest of five income groups live 8.6 years less than men in the highest. Among women, the difference is 4.4 years.]{C1} Such numbers look simple: sort people by income, then compare their lives.

The sorting is the difficult part. A person who lives alone has 1,500 euros a month, and a couple with two children has 3,000 euros. Who has the lower income? The family has twice the money, and four people live on it. Surveys mostly ask for the income of a household, while health belongs to persons. So a rule has to turn the money of a household into the position of everybody in it.

The most common rule in Europe places the family below the person who lives alone. Another one, used as well, places them side by side. These rules decide who stands at the bottom of a society. They can also change how unequal health looks, and you will see when they do.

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

:::skip
Skip this section if you can calculate the equivalised income of a couple with a child of 15 and one of 7, with the modified OECD scale and with the square root.
:::

Two adults do not need two flats, two fridges and twice the heating. They need more than one person, but less than double. An *equivalence scale* puts this into numbers. [The modified OECD scale counts the first adult as 1.0, each further person aged 14 or older as 0.5, and each child under 14 as 0.3. The income is divided by the sum, and every member of the household gets the result.]{C3} The sum is called the *needs* of the household, and the result the *equivalised income*.

:::example The family and the person living alone
The needs of the couple with two small children are 1.0 + 0.5 + 0.3 + 0.3 = 2.1. Its 3,000 euros become an equivalised income of 3,000 ÷ 2.1 = 1,429 euros. The person who lives alone counts 1.0 and stays at 1,500 euros.

In words: the family lives about as well as a person alone would live on 1,429 euros. So each member of the family stands a little lower, although the household has twice the money.
:::

Where do 0.5 and 0.3 come from? [Such scales rest on research about what households buy. In the end, they are conventions.]{C29} Behind them stand two extremes. If a household could share everything, a second person would cost nothing, and total income would be the right measure. If nothing could be shared, each person would need the same as the first, and income per head would be right. Heating is close to the first extreme, and food to the second.

Another rule in frequent use divides by the square root of the number of people. The table shows the needs of three households under each rule:

| | Total | Square root | Modified OECD | Per head |
| :-- | --: | --: | --: | --: |
| One adult | [1]{C4} | [1]{C4} | [1]{C4} | [1]{C4} |
| Two adults | [1]{C4} | [1.4]{C4} | [1.5]{C4} | [2]{C4} |
| Two adults, two children | [1]{C4} | [2.0]{C4} | [2.1]{C4} | [4]{C4} |

:::check
A couple without children has 2,700 euros. Calculate the equivalised income with the modified OECD scale, with the square root and per head. Where does the couple stand in comparison with the person living alone on 1,500 euros?
+++
With the modified scale, it is 2,700 ÷ 1.5 = 1,800 euros, and with the square root 2,700 ÷ √2 = 1,909 euros (√2 is 1.414). So the couple stands higher. Per head, it is 2,700 ÷ 2 = 1,350 euros, and the couple stands lower. The order of two households can depend on the rule alone.
:::

The figure shows the same for three households. Each line is one household, and its points are the income under the four rules. The line of the person living alone is flat, because one person counts 1 under every rule. The lines of the couple and of the family fall from left to right and cross the flat line.

![Equivalised income of three households under four rules. The person alone stays at 1,500 euros. The couple has 2,700 euros in total, 1,909 with the square root, 1,800 with the modified OECD scale and 1,350 per head. The family has 3,000 in total, 1,500 with the square root, 1,429 with the modified OECD scale and 750 per head.](figures/rules.svg)

Which rule is right? [No single standard has emerged. The handbook of the Canberra Group (2011), written for statistical offices, adds that the OECD recommends no scale for general use, and that the choice affects comparisons of poverty and inequality.]{C5} So choose the rule before you see the results, name it, and repeat the analysis with a second one.

:::formal The rules as formulas
Let $Y$ be the disposable income of the household, $A$ the number of people aged 14 or older, $K$ the number of children under 14, and $n = A + K$.

$$e_\text{modified} = \frac{Y}{1 + 0.5\,(A - 1) + 0.3\,K} \qquad e_\text{root} = \frac{Y}{\sqrt{n}}$$

$e$ is the equivalised income of each member. The total income, the square root and the income per head are three cases of one formula, $Y / n^\theta$, with $\theta = 0$, $0.5$ and $1$. The larger $\theta$, the less a household is assumed to share. The modified scale is no case of it, because it counts adults and children differently.
:::

## From euros to a position {#position}

:::skip
Skip this section if you can say why the share of people below 60 per cent of the median can be zero, and the lowest fifth cannot.
:::

Now every person has an income that can be compared. Three ways lead from here to a position.

**Fifths.** Sort all people by equivalised income and cut the row into five equal parts. [Persons are counted, so a family of four counts four times.]{C6} The [concentration index](primer:concentration-index) uses the same row without cutting it.

**Distance from the middle.** The median is the income of the person in the middle of the row. [In the European Union, people with less than 60 per cent of the median count as at risk of poverty.]{C7} With a median of 1,900 euros, the line is at 1,140 euros. The lowest fifth always holds 20 per cent of the people. The group below this line can be larger or smaller.

**The amount.** A model can also take the euros themselves. Then think about the shape of the link. 200 euros more are a large step at 900 euros and a small one at 6,000. Health often changes in the same way: fast at low incomes, slowly at high ones. [In Sweden, Johan Rehnberg and Johan Fritzell (2016) followed 801,017 people. Mortality was lower at higher incomes, and the curve became flatter towards the top.]{C8} Many models therefore use the logarithm of income, which counts per cent in place of euros.

:::pitfall Per 1,000 euros
[Sakari Karvonen and colleagues (2021) tried 121 scales on data from Finland. The more each further household member counted, the more health differed per 1,000 euros of income.]{C9} One reason is plain arithmetic. If all incomes are divided by two, the same difference in health belongs to half as many euros, so the number per 1,000 euros doubles. Compare scales by fifths, or by per cent of income.
:::

:::check
A report says: "In our town, 20 per cent of the people belong to the lowest income fifth. This is alarming." Another says: "In our town, 20 per cent of the people have less than 60 per cent of the median." Which sentence tells you something?
+++
The second one. The lowest fifth holds 20 per cent of the people in every town, rich or poor, by construction. The share below 60 per cent of the median could be 5 or 30 per cent.
:::

## Who stands at the bottom? {#bottom}

:::skip
Skip this section if you can say who enters the lowest fifth when a study moves from total income to income per head, and calculate the gap at the same age from the gaps of two age groups.
:::

With every rule, somebody has to take the last places, and two kinds of households change places with the rule. [Karvonen and colleagues (2021) give their median incomes in Finland. People aged 65 or older who lived alone had 17,700 euros a year, and 6 per cent of them were in very good health. Couples with two children had 60,700 euros in total, and 31 per cent were in very good health.]{C32} If total income sorts the row, the older people stand far below the families and fill the lowest fifth. Per head, the families have 60,700 ÷ 4 = 15,200 euros, less than the older people. So they move down there, and they are the healthier group.

What does this do to a gap in health? Here is an invented country:

| | Lowest fifth | Highest fifth |
| :-- | --: | --: |
| Poor health, people under 65 | 10% | 6% |
| Poor health, people from 65 on | 40% | 30% |
| Share of people from 65 on, sorted by total income | 60% | 10% |
| Share of people from 65 on, sorted by income per head | 10% | 40% |

With total income, 0.60 × 40 + 0.40 × 10 = 28.0 per cent of the lowest fifth are in poor health. In the highest fifth, it is 0.10 × 30 + 0.90 × 6 = 8.4 per cent. The gap is **19.6 points**. With income per head, the same calculation gives 13.0 and 15.6 per cent, and a gap of **−2.6 points**. Health seems to be a little worse at the top.

Now look at the first two rows again. They hold under both rules. Among people under 65, the gap is 4 points, and from 65 on it is 10 points. The rule has moved older people from one end of the row to the other, and with them went their illnesses. In this country, the whole change from one rule to the other is age. To take age out, average the two gaps with the size of both groups. If a quarter of the people are 65 or older, the gap at the same age is 0.75 × 4 + 0.25 × 10 = **5.5 points**, under both rules.

This is [age standardisation](primer:age-standardisation). Real fifths differ in more than age, so some difference between the rules can remain. The practice shows how much it is in a Polish survey.

What do studies find? [In the Finnish data, it hardly changed the health of each income fifth whether the team took the old or the modified OECD scale or the square root. In the lowest fifth, 7 to 8 per cent were in bad or very bad health with every scale.]{C28} These three scales lie close together: [a couple with two children needs 2.7, 2.1 or 2.0 times as much as one adult. With total income and income per head, the two extremes, it is 1 and 4.]{C4}

:::check
A study uses income per head and finds hardly any difference in health between the lowest and the highest fifth. The authors conclude: "Income is not linked with health in this country." What would you ask them?
+++
Who is in the lowest fifth, and how old they are. Per head, large households with children end up there, and children and young parents are mostly healthy. Older people who live alone move up. Ask for the result among people of similar age, and for a second scale. If all ages are thrown together, a link that exists within each age group can disappear.
:::

## What one number leaves out {#limits}

:::skip
Skip this section if you can name four things about a person's money that the income of the household last month does not show.
:::

The rule is settled, and everybody has a place. The number still hides five things.

**Who decides about the money.** [The calculation assumes that everybody in the household shares equally, and the handbook of the Canberra Group admits that this may not be entirely true.]{C10} Often one person answers for all. [In a study in Malawi, husbands and wives were asked about the wife's income. They gave the same answer in 6 per cent of the households, report Laura Howe and colleagues (2012).]{C11} If money inside the family matters for your question, ask each adult.

**The time.** [A full year covers the seasons, while the last month is easier to remember and fits the date of the interview.]{C12} A bad month can push somebody down for a while. A low position over many years is something else. One interview cannot tell them apart, and several years of a panel can.

**Wealth.** Two pensioners with 1,300 euros each live differently if one of them owns the flat. [Ilias Kyriopoulos and colleagues (2024) hold that wealth reflects financial security better than income, above all among older people.]{C13} [The Canberra Group holds that for most people, nothing matters as much for their economic well-being as the income of the household.]{C14} Both can be right, for different ages. In a study of older people, ask at least whether they own their home.

**Errors in the answers.** [In Austria, Stefan Angel and colleagues (2018) could compare interviews with registers. People with low incomes tended to state more than the registers hold, and people with high incomes less.]{C30} This blurs the fifths from both ends. [With registers, 2.5 to 3 points more people were at risk of poverty than the 12.2 per cent from the interviews of 2010.]{C15} Registers help if you can link them, but [they have limits of their own]{C33}.

**The other direction.** [Health has an influence on income as well.]{C27} [After a diagnosis of cancer, incomes from work in Germany fell by 26 to 28 per cent within the year, as Diego Hernandez and Michael Schlander (2021) found.]{C16} So a gap in health between income groups describes a link in both directions. It does not tell what more money would do for health. Income from the years before the illness helps to sort this out.

:::check
A study asks 75-year-olds about their income of the last month and compares their health by fifths. Which of the five points would worry you most, and what would you add to the questionnaire?
+++
Wealth is a strong candidate. Most people of this age live on a pension, and a paid-off flat or savings make a large difference that the income does not show. One question on the home and one on savings help. The other direction is another good answer: an early retirement because of illness lowers the pension for life. Then ask for the reason and the year of retirement.
:::

## People who do not answer {#missing}

:::skip
Skip this section if you can name three ways to deal with people who do not state their income, and what each one assumes.
:::

Some people are missing from the row altogether, because not everybody wants to state an income. If you leave these people out, you assume that they resemble all others. This can be wrong at both ends, among people with very little and with very much money.

There are two other ways. You can show them as a group of their own, with their health beside the five fifths. This assumes nothing, but the fifths stay incomplete. Or you can estimate their income from their education, job and household. [The Robert Koch Institute does this in its health surveys.]{C17} This way assumes that people with the same education, job and household have similar incomes, whether they answer or not. One estimate for each person also looks more certain than it is, so papers use several (*multiple imputation*).

Many surveys ask for a range, such as 2,000 to 2,500 euros. Taking the middle of it is simple, but it puts many people on the same euro. [The Robert Koch Institute spreads them over the range with random values.]{C31} The highest range has no upper end, so it needs a value that you choose and report.

:::check
In a survey, 9 per cent do not state their income. In this group, 30 per cent are in poor health. Among all others, it is 14 per cent. The analysis leaves the 9 per cent out. What happens to the share in poor health, and what may happen to the gap between the fifths?
+++
With everybody, it is 0.09 × 30 + 0.91 × 14 = 15.4 per cent. Without them, it is 14 per cent, so the country looks healthier. The gap between the fifths depends on the incomes that these people have. If many of them stand at the bottom, the lowest fifth looks healthier than it is, and the gap looks smaller.
:::

## In a report {#report}

A reader can only judge an income gradient if the text answers six questions: whose income, before or after tax, for which time, with which scale, at which ages, and what happened to missing answers. Two sentences and a number are enough. This example is invented:

"We divided the net household income of the last month by the modified OECD scale and formed fifths of all persons. The 8 per cent without a stated income are shown as a separate group. At the same age, poor health was 9 points more frequent in the lowest than in the highest fifth (95 per cent interval 6 to 12), and 8 points with the square root scale."

Education asks for other decisions. They are the topic of [measuring education](primer:measuring-education).
