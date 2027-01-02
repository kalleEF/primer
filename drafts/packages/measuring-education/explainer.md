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
No. Check the last row: 0.20 × 37.0 + 0.50 × 26.5 + 0.30 × 14.5 = 25.0. People have moved between the groups. Those who used to leave school without a certificate and now get one are in worse health than the old members of the second group, and in better health than those who stay behind. Their move makes both groups look worse. One step higher, the same happens with the degree. Nobody's health has changed.
:::

[Epidemiologists know this effect from the stages of cancer. They call it the *Will Rogers phenomenon*: people are sorted anew, the averages of the groups change, and no single person fares better or worse.]{C27}

## A frightening headline {#motivation}

Education is the measure of social position that is asked most easily. Nearly everybody can answer, and the answer hardly changes after young adulthood. So many studies compare people by their certificates. [Which measure fits which question](primer:measures-of-social-position) is the subject of the overview. Here, it is about building this one well, and about a trap that has made headlines.

Jay Olshansky and colleagues (2012) wrote that white people without a high school diploma were losing years of life in the United States. [Between 1990 and 2008, their life expectancy at the age of 25 fell by 5.3 years among women and by 3.4 years among men.]{C1}

John Bound and colleagues (2015) looked at the group behind the number. [Among the white women who died around 1990, those without a diploma had been the lowest 55 per cent of their generations. Around 2008, they were the lowest 37 per cent.]{C2} So the team also compared the lowest quarter of each birth cohort. They counted the years that people can expect to live between the ages of 25 and 85. [From 1990 to 2010, these fell by 3.9 for women without a diploma, and by 1.2 for women in the lowest quarter. For men, they fell by 2.2 without a diploma and rose by 0.4 in the lowest quarter.]{C3}

So measurement was a part of it. But a quarter is a broad group. [Paul Novosad and colleagues (2022) looked at the lowest tenth. Among white women from 25 to 69, its mortality rose by 77 per cent or more from the early 1990s to 2018. Among the 35 per cent who stand next above this tenth, it rose by 21 per cent at most.]{C28}

This primer shows how to measure education so that you see both: the trap and the real change.

## From answers to categories {#categories}

:::skip
Skip this section if you can say in which of the groups low, medium and high a dual vocational training, a master craftsman's certificate and a bachelor's degree stand.
:::

Everything begins with the questions. A questionnaire usually asks for the highest certificate from school, and for the highest one from training or university. Both together give the level of education. [For comparisons between countries, the levels follow the International Standard Classification of Education (ISCED). It counts the highest qualification that somebody holds.]{C4} [Germany sorts its certificates like this:]{C5}

| ISCED level | Examples from Germany | Group |
| :-- | :-- | :-- |
| 0 to 2 | no certificate, Hauptschule or Realschule, no vocational training | low |
| 3 to 4 | dual vocational training, Abitur, nursing school | medium |
| 5 to 8 | bachelor, master, doctorate, and also Meister, Techniker and kindergarten teachers | high |

[Eurostat publishes the three groups low, medium and high.]{C6} They look the same everywhere, but their size differs a lot. [In 2025, 43 per cent of the people aged 25 to 74 in Portugal had low education, and 4 per cent in Lithuania.]{C7} In one country, a gap between low and high education compares almost half of the people with the top, in the other one a small group on the edge.

The borders between the groups are decisions as well. A master craftsman with a workshop and a judge stand in the same group. And the rules can change: [in 2014, the certificates of the higher technical colleges in Austria moved from the medium to the high group.]{C8} Nobody had learned anything new that year.

The medium group is broad. [In the EU, 44 per cent of the people aged 25 to 74 stood in it in 2025.]{C7} [The surveys of the Robert Koch Institute use another classification, CASMIN. Its nine levels combine the certificate from school with the training.]{C29} So it can tell a nurse with Realschule from a nurse with the Abitur.

:::check
A German survey asks only for the highest school certificate. A woman ticks "Realschule". She is a trained nurse and later became a midwife with a bachelor's degree. In which group does she end up, and where does she belong?
+++
With the school certificate alone, she lands in the low group. With her training as a nurse, she would be medium, and with the bachelor's degree, she belongs to the high group. Germany gives a large part of its qualifications outside school. A measure from the school certificate alone misses them.
:::

## Years or certificates {#years}

:::skip
Skip this section if you can name the assumption behind a coefficient "per year of school", and turn a certificate into years.
:::

Categories give several numbers, one for each comparison. Many studies want a single one and use the years of school. A regression then gives one slope, "per year of education". This slope makes a strong assumption. It says that each year goes along with the same difference in health, the step from 8 to 9 years as much as the step from 12 to 13.

Is this so? Jennifer Montez and colleagues (2012) tried 13 ways to describe how mortality falls with education, with data on a million adults in the United States. [In the one that fitted best, mortality fell slowly with each year up to the eleventh, dropped by a step with the high school diploma, and fell faster with each year after it.]{C9} So both sides have a point: years go along with better health, and so does the certificate itself.

[If somebody repeats a class, this year counts like every other one.]{C10} For this reason, and because many surveys never ask for years, studies often give each certificate the years that it normally takes.

:::example A list of standard years
An invented rule: Hauptschule 9 years, Realschule 10, Abitur 13. A vocational training adds 3, a degree 5.

An electrician with Realschule gets 10 + 3 = **13 years**. A man with the Abitur who never finished his studies gets **13 years** as well. A teacher gets 13 + 5 = **18 years**.

The list decides who counts as equal, so it belongs in the paper.
:::

:::check
A study uses this list, and smoking falls by 3 percentage points per year. According to the model, how far apart are a teacher and a hairdresser who has Hauptschule and a vocational training? What would you look at before you report it?
+++
The hairdresser gets 9 + 3 = 12 years, the teacher 18. This makes 6 × 3 = 18 percentage points. Before reporting it, look at the share of smokers for each certificate. If it falls by a step at one certificate and hardly between the others, the straight line describes neither side well.
:::

## A certificate in its generation {#cohort}

:::skip
Skip this section if you can place three certificates in the ranking of a birth cohort, calculate the difference from the bottom to the top, and say which group makes a gap grow.
:::

Now you can build categories and years. Neither of them protects you from the trap of the first table. The figure shows what lies behind it. All adults stand in a row, sorted by education. A place in this row is a number from 0 (the least) to 1 (the most). The dark line gives the frequency of poor health at each place. We assume that it is the same in both years: 40 per cent at the bottom, 10 per cent at the top. The bars are the three groups. Their width is the share of the people, their height the average of the group.

![Two drawings, one above the other, with the same falling line of poor health, from 40 per cent at the bottom of the row to 10 per cent at the top. Then: a wide bar without a certificate up to the place 0.5 with 32.5 per cent, a bar with a school certificate up to 0.9 with 19 per cent, and a narrow bar with a degree with 11.5 per cent. Now: the bars end at 0.2 and 0.7, and their heights are 37, 26.5 and 14.5 per cent.](figures/groups.svg)

Only the borders have moved. More school places have brought people from the first group into the second, and from the second into the third. So each certificate stands for another part of the country than before.

The remedy is to compare places in the row, whatever the certificate is called. Everybody in a group gets the middle of its range. [Arun Hendi and colleagues (2021) do the same for Finland and the United States: a group from 0.56 to 0.77 stands at the halfway point, 0.67.]{C30}

| Now | Range | Place | Poor health |
| :-- | :-- | --: | --: |
| No certificate | 0 to 0.20 | 0.10 | 37.0% |
| School certificate | 0.20 to 0.70 | 0.45 | 26.5% |
| Degree | 0.70 to 1 | 0.85 | 14.5% |

From 0.10 to 0.85, poor health falls by 22.5 points over 0.75 of the row. For the whole row, this makes 22.5 ÷ 0.75 = **30 points**. In the first year, the outer groups stood at 0.25 and 0.95. There, the same calculation gives 21 ÷ 0.70 = **30 points**. So the gap between certificates has grown from 21 to 22.5 points, and the difference from the bottom to the top has not changed. Nobody stands exactly at 0 or at 1. The number describes the whole row, as if the line went on to both ends. It is an estimate, and it can be compared between years.

Why has the gap grown at all? Many would say that the lowest group has become smaller. But the highest group has become larger, and this brings its average closer to the others. What counts is the group in between. It has grown from 40 to 50 per cent of the people, and so the two outer groups stand further apart.

The difference from the bottom to the top is the [slope index of inequality](primer:slope-and-relative-index-of-inequality). With more than two groups, a regression draws the line through all of them, and each group counts by its size. This works well as long as health falls evenly along the row. If a small group stands far off the line, the regression hardly notices it. Then the calculation with the two outer groups gives another answer, and only the values of all levels tell the story. The practice has such a case. Mortality is another one. [In Finland and the United States, it fell steeply at the bottom of the row and ever more slowly towards the top, over four decades.]{C35} A curve then fits better than a line. The primer on the slope and relative index shows [how to draw one](primer:slope-and-relative-index-of-inequality#model).

So far, the row held all adults. A study ranks people within their birth cohort, and this place is called the *education rank*. In a ranking of all ages, many people at the bottom are simply older. (Whoever ranks all ages together has to [hold age constant in a model](primer:measures-of-social-position#compare).) [In the EU, 28 per cent of the people aged 55 to 74 had low education in 2025, and 17 per cent of those aged 25 to 54.]{C7} And older people are ill more often for reasons of their own.

:::example One certificate, two places
In an invented survey, 30 per cent of the people born around 1950 have no certificate, and 8 per cent of those born around 1985. All of them tick the same box.

The older ones get the rank 0.30 ÷ 2 = **0.15**, the younger ones 0.08 ÷ 2 = **0.04**.
:::

:::check
In a cohort, 30 per cent have low, 50 per cent medium and 20 per cent high education. Smoking is at 40, 30 and 20 per cent. How large is the difference from the bottom to the top, calculated from the lowest and the highest group?
+++
The ranks are 0.15 and 0.90. Between them, smoking falls by 20 points over 0.75 of the row. From the bottom to the top, this makes 20 ÷ 0.75 = 26.7 points.
:::

## What a rank cannot repair {#limits}

:::skip
Skip this section if you can say what a ranking assumes about health and certificates, and what it hides if everybody learns more.
:::

Does everybody use ranks, then? No, and for good reasons. Our calculation rests on the assumption behind the figure: health belongs to the place in the row, and only the borders have moved.

The opposite is possible as well. Perhaps health belongs to the certificate. Reading, calculating and knowledge about the body can be useful whatever the others have learned. Then more certificates are progress, and a ranking hides it: if everybody learns more, nobody's place changes. The literature has both views.

- **For ranks.** [Hendi and colleagues ask studies of trends to take the changing sizes into account. With fifths of education (five groups of equal size along the row), the difference in life expectancy among white Americans grew less than by certificates. It still grew by about three years between the 1980s and the 2000s.]{C25}
- **Against ranks.** [Françoise Renard and colleagues (2019) warn against indices from ranks if the sizes change over time. In one of their calculations, mortality stays the same at each level, and more people reach the highest one. The difference from the bottom to the top hardly moves, but the value at the bottom divided by the one at the top rises from 2.9 to 3.8, as if inequality had grown. If the sizes change in another way, the difference grows as well. They recommend to compare levels and to describe their sizes.]{C31}

No table of certificates can decide between the two. Two further limits hold for both.

- **The people behind a rank change.** [Renard and colleagues point out in another article (2019) that the lowest group has become more alike and more negatively selected, and that ranks do not repair this.]{C11} Suppose that many used to leave school because their family needed the wages, and that today most who leave early were ill as children. Then the lowest tenth of today consists of other people than the lowest tenth of then.
- **More certificates can change the labour market.** [Olof Östergren and colleagues (2017) found larger relative inequalities in mortality where fewer people had low education, in 18 European populations. They discuss two reasons: another composition of the groups, and people with little education who are pushed out of jobs.]{C12} The second one is a real disadvantage.

So show three things side by side: the values of the levels with their sizes, the difference from the bottom to the top within the cohort, and the average of the whole population.

:::check
Two countries report on asthma. In both, the gap between low and high education has grown from 6 to 9 points. From the bottom to the top, the difference grew from 10 to 14 points in country A, and it stayed at 10 in country B. What do you write about each?
+++
In A, inequality has grown in both views, so the sizes of the groups are not enough as a reason. In B, the growth may go back to the borders between the groups. Show the sizes, and look at each level before you write this: if one small group has fallen behind, the line from the bottom to the top hardly notices it. Both sentences need intervals.
:::

:::pitfall "Health is getting worse among people with low education"
Ask first who these people are, then and now. A sentence such as "people without a certificate, 8 per cent of the adults today and 17 per cent twenty years ago" costs one line and prevents the misunderstanding.
:::

## Who, when and whose {#who}

:::skip
Skip this section if you can say from which age on you would use people's own education, and what you do about missing answers.
:::

Whichever form you choose, four practical decisions remain before the analysis.

**When?** Many people finish their education in their mid-twenties or later. [Studies of adults therefore often begin at the age of 25.]{C13}

**Whose?** For children, studies take the education of the parents. [The Robert Koch Institute uses the parent with the higher level.]{C14}

**Women and men together?** In many generations, women and men left school with different certificates. If you analyse them separately, rank them separately as well.

**Who is missing?** Some answers are missing, and they are no random part. [In earlier Belgian censuses, people with a low level were less inclined to state it. In 2011, the level of new migrants was unknown.]{C15} The real-world example shows what a few missing answers can do to a trend. So report how many they are and how healthy these people are. Then repeat the analysis with all of them in the lowest group. Certificates from abroad need a category of their own or a careful translation.

## In short {#summary}

| Decision | Advice |
| :-- | :-- |
| Question | highest certificate from school and from training |
| Categories | ISCED levels, in three or more groups, with their sizes in the table |
| Years | only if the outcome changes evenly from year to year, with the list of standard years |
| Comparison over time or between generations | values of all levels, rank within the birth cohort, average of all |
| Age | from 25 on; for children, the parents |

A sentence for a report, with invented numbers: "The gap in obesity between women with low and with high education grew by 5 points (95 per cent interval 1 to 9). The share with low education fell from 30 to 16 per cent. From the bottom to the top of the ranking within birth cohorts, the difference grew by 2 points (−3 to 7)."
