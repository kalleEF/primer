## Worse in every group {#question}

A country sorts its adults by their highest certificate. Thirty years later, it does so again. All numbers are invented.

| | Share, then | Poor health, then | Share, now | Poor health, now |
| :-- | --: | --: | --: | --: |
| No certificate | 50% | 32.5% | 20% | 37.0% |
| School certificate | 40% | 19.0% | 50% | 26.5% |
| Degree | 10% | 11.5% | 30% | 14.5% |
| **All** | **100%** | **25.0%** | **100%** | **25.0%** |

:::check
Poor health has become more frequent in all three groups. In the country as a whole, nothing has changed. Is there a mistake in the table?
+++
No. Check the last row: 0.20 × 37.0 + 0.50 × 26.5 + 0.30 × 14.5 = 25.0. People have moved between the groups. Those who used to leave school without a certificate and now get one are in worse health than the old group with a certificate, and in better health than those who stay behind. Their move makes both groups look worse, although nobody's health has changed.
:::

## A frightening headline {#motivation}

Education is the measure of social position that is asked most easily. Nearly everybody can answer, and the answer stays the same from young adulthood on. This is why so many studies compare people by their certificates, and why one trap in this measure has travelled far.

Jay Olshansky and colleagues (2012) wrote that the least educated white people in the United States were losing years of life. [Within 18 years, life expectancy without a high school diploma had fallen by 5.3 years among women and by 3.4 years among men.]{C1} Such losses are known from wars and collapsing states, and newspapers around the world took up the story.

John Bound and colleagues (2015) looked at the group behind the number. [Among the white women who died around 1990, those without a diploma had been the lowest 55 per cent of their generations. Around 2008, they were the lowest 37 per cent.]{C2} The team then compared the lowest quarter of each birth cohort in both years. [For women, a loss of 3.9 years shrank to 1.2 years. For men, a loss of 2.2 years became a gain of 0.4.]{C3} Something was going wrong for people with low positions, but the catastrophe was largely a matter of measurement.

This primer shows how to measure education so that this does not happen to you. You will turn answers on school and training into categories, and see what a count of school years assumes. Then you will rank people within their generation, and see what this can and cannot repair.

## From answers to categories {#categories}

:::skip
Skip this section if you can say at which ISCED level a dual vocational training, a master craftsman's certificate and a bachelor's degree stand.
:::

A questionnaire usually asks two things: the highest certificate from school, and the highest one from training or university. Both together give the level of education. [For comparisons between countries, the levels follow the international classification ISCED, which counts the highest qualification that a person has obtained.]{C4} [Germany sorts its certificates like this:]{C5}

| ISCED level | Examples from Germany | Group |
| :-- | :-- | :-- |
| 1 to 2 | Hauptschule or Realschule, no vocational training | low |
| 3 to 4 | dual vocational training, Abitur, nursing school | medium |
| 5 to 8 | bachelor, master, doctorate, and also Meister, Techniker and kindergarten teachers | high |

[Eurostat publishes the three groups low, medium and high.]{C6} They look the same everywhere, but their size differs a lot. [In 2025, 43 per cent of the people aged 25 to 74 in Portugal had low education, and 4 per cent in Lithuania.]{C7} A gap between low and high education compares almost half of the people with the top in one country, and a small group on the edge with the top in the other.

The boundaries are decisions as well. A master craftsman with a workshop and a judge stand in the same group. And the rules can change: [in 2014, the certificates of the higher technical colleges in Austria moved from the medium to the high group.]{C8} Nobody had learned anything new that year.

:::check
A German survey asks only for the highest school certificate. A woman ticks "Realschule". She is a trained nurse and later became a midwife with a bachelor's degree. In which group does she end up, and where does she belong?
+++
With the school certificate alone, she lands in the low group. With her training as a nurse, she would be medium, and with the bachelor's degree, she belongs to the high group. Germany gives a large part of its qualifications outside school. A measure from the school certificate alone misses them, and studies that do so should say it.
:::

## Years or certificates {#years}

:::skip
Skip this section if you can name the assumption behind a coefficient "per year of school".
:::

Many studies use the years of school in place of categories. One number per person is convenient: a regression gives a single slope, "per year of education". This slope makes a strong assumption. It says that each year goes along with the same difference in health, the step from 8 to 9 years as much as the step from 12 to 13.

Is this so? Jennifer Montez and colleagues (2012) compared 13 forms with data on a million adults in the United States. [In the form that fitted best, mortality fell slowly with each year up to the eleventh, dropped by a step with the high school diploma, and fell faster with each year after it.]{C9} So both sides have a point: years go along with better health, and so does the certificate itself.

Two more traps wait in the years. [If somebody repeats a class, this year counts like every other one.]{C10} And the years that a certificate takes have changed over time. For Germany, it is safer to assign standard years to each certificate, or to keep the categories.

:::check
In a regression, smoking falls by 3 percentage points per year of school. According to this model, how do people with 9 and with 13 years differ? What would you look at before you report it?
+++
By 4 × 3 = 12 percentage points. Before reporting it, look at the share of smokers for each year or each certificate. If it falls by a step at one certificate and hardly between them, the straight line describes neither side well.
:::

## A certificate in its generation {#cohort}

:::skip
Skip this section if you can place a certificate in the ranking of a birth cohort, and calculate the gap from bottom to top.
:::

Now back to the first table. The figure shows what lies behind it. All people stand in a row, from the lowest to the highest starting position. The dark line gives the frequency of poor health at each place, and it is the same in both years: 40 per cent at the bottom, 10 per cent at the top. The bars are the three groups. Their width is the share of the people, their height the average of the group.

![Two panels with the same falling line of poor health, from 40 per cent at the bottom to 10 per cent at the top. Then: a wide bar without a certificate up to place 50 with 32.5 per cent, a bar with a school certificate up to place 90 with 19 per cent, and a narrow bar with a degree with 11.5 per cent. Now: the bars end at 20 and 70, and their heights are 37, 26.5 and 14.5 per cent.](figures/groups.svg)

Only the boundaries have moved. More school places have pulled people from the first group into the second and from the second into the third. In a society where more and more people get certificates, each of them stands for another part of the generation.

The remedy is to use the place in place of the name. Take the share of each group in the same birth cohort, and give the group the middle of its range:

| Now | Range of places | Middle | Poor health |
| :-- | :-- | --: | --: |
| No certificate | 0 to 20 | 0.10 | 37.0% |
| School certificate | 20 to 70 | 0.45 | 26.5% |
| Degree | 70 to 100 | 0.85 | 14.5% |

From 0.10 to 0.85, poor health falls by 22.5 points. For the whole way from 0 to 1, this makes 22.5 ÷ 0.75 = 30 points. For the first year, the same calculation gives 21 ÷ 0.70 = 30 points. By certificates, the gap has grown from 21 to 22.5 points. From the bottom to the top, it is as large as before. With more than two groups, a regression on the middles does this step. It is the [slope index of inequality](primer:slope-and-relative-index-of-inequality), here with ranks inside each birth cohort.

Why the birth cohort, and not everybody in the survey? In a survey of all adults, many people without a certificate are simply older. Older people have fewer certificates, and they are ill more often for reasons of their own. [In the EU, 28 per cent of the people aged 55 to 74 had low education in 2025, and 17 per cent of those aged 25 to 54.]{C7}

:::check
In a cohort, 30 per cent have low, 50 per cent medium and 20 per cent high education. Smoking is at 40, 30 and 20 per cent. How large is the gap from the bottom to the top, calculated from the lowest and the highest group?
+++
The middles are 0.15 and 0.90. Between them, smoking falls by 20 points over 0.75 of the way. From bottom to top, this makes 20 ÷ 0.75 = 26.7 points.
:::

## What a rank cannot repair {#limits}

:::skip
Skip this section if you can name two things that change with a certificate while the ranks stay the same.
:::

With ranks, two years can be compared on the same footing. [Bound and colleagues recommend them, because the group without a diploma is another and more vulnerable part of the population each year.]{C26} Inequality does not vanish by this. [Arun Hendi and colleagues (2021) compared fifths of education in place of certificates. Between the 1980s and the 2000s, the difference in life expectancy between the top and the bottom fifth of white Americans grew by about three years.]{C25} Ranks also have limits, and three of them deserve a thought.

- **The people behind a rank change as well.** [Françoise Renard and colleagues (2019) point out that the lowest group has become more alike and more negatively selected. A ranking takes the smaller size into account, but not this change.]{C11}
- **A certificate may also have a value of its own.** Reading, calculating and knowledge about the body can be useful whatever the others have learned. If everybody learns more, nobody's rank changes, so a ranking cannot show such progress. Look at the average of the whole population beside it.
- **Expansion can change the labour market.** [Olof Östergren and colleagues (2017) found larger relative inequalities in mortality where fewer people had low education, in 18 European populations. They discuss two reasons: another composition of the groups, and people with little education who are pushed out of jobs.]{C12} The second one is a real disadvantage, and no artefact.

So show both views: the gap between certificates with the size of the groups beside it, and the gap from bottom to top within the cohort. If both grow, inequality has grown. If only the first one does, look at the sizes before you write a headline.

:::pitfall "Health is getting worse among people with low education"
Ask first who these people are, then and now. A sentence such as "people without a certificate, 10 per cent of the men today and 14 per cent ten years ago" costs one line and prevents the misunderstanding.
:::

## Who, when and whose {#who}

:::skip
Skip this section if you can say from which age on you would use people's own education, and what you do about missing answers.
:::

Whichever form you choose, three practical decisions remain before the analysis.

**When?** Many people finish their education in their mid-twenties or later. [Studies of adults therefore often begin at the age of 25.]{C13} Younger people without a degree may be on their way to one.

**Whose?** For children, studies take the education of the parents. [The Robert Koch Institute uses the parent with the higher level.]{C14} For adults, their own education describes the person, and that of the partner adds something about the household.

**Who is missing?** Education is asked easily, yet some answers are missing, and they are no random part. [In earlier Belgian censuses, people with a low level were less inclined to state it. In 2011, the level of new migrants was unknown.]{C15} Certificates from abroad need a category of their own or a careful translation.

If the data come from a survey, gaps and slopes are uncertain, and even more so are their changes over time. The practice calculates intervals for both.

## In short {#summary}

| Decision | Advice |
| :-- | :-- |
| Question | highest certificate from school and from training |
| Categories | ISCED levels, in three or more groups, with their sizes in the table |
| Years | only if the outcome changes evenly from year to year |
| Comparison over time or between generations | rank within the birth cohort, beside the certificates |
| Age | from 25 or 30 on; for children, the parents |

A sentence for a report: "Between the two surveys, the gap in smoking between men with low and with high education grew by 6 points. The share of men with low education fell from 14 to 10 per cent. From the bottom to the top of the ranking within birth cohorts, the gap changed by 1 point only. Both changes have wide intervals."
