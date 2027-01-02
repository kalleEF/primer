## Which hospital is the best? {#motivation}

In the United States, insurers would like to pay hospitals by results. Jacob Greenberg and colleagues (2021) tested this idea with operations on the spine. For every year from 2010 to 2017, they calculated how often serious complications followed in each hospital, and put the hospitals in order. [For operations on the neck, the measure separated true differences from chance badly: on a scale from 0 (only chance) to 1 (no chance), it reached 0.04 to 0.28, depending on the year. The places in the ranking changed so much from year to year that the authors advise against using it for payment.]{C1}

The same question returns wherever people share a place. In social epidemiology, we want to know whether health differs between neighbourhoods, schools or regions, and which of them need help. Three things go wrong if we just compare averages. Small places land at both ends of every ranking. Nobody knows whether the differences are large or small compared with those among neighbours. And intervals come out too narrow, because people from the same place resemble each other.

A **multilevel model** deals with all three. It looks at people and places at the same time. This primer explains its two ideas, the split of the variation and the pull towards the average. Other primers build on them, for example to compare many combinations of social groups, or to ask what a place does to health.

## Two kinds of differences {#variation}

The model begins with a question that no ranking answers: how much do places differ at all? Take blood pressure in a city with many neighbourhoods. People differ for two reasons that we can separate. Some neighbourhoods have a higher average than others: this is the variation **between** places. And within each neighbourhood, people differ from their own average: this is the variation **within** places. As variances, the two parts add up to the whole.

::: example A city in numbers
Between the neighbourhoods, averages vary with a standard deviation of 4 mmHg, so the variance between is 4² = 16. Within the neighbourhoods, people vary with a standard deviation of 12 mmHg, so the variance within is 12² = 144. Together, this makes 160. The places hold 16 ÷ 160 = **10 per cent** of the variation, the people in them 90 per cent.
:::

[This share is called the **intraclass correlation**: the variance between divided by the sum of both variances.]{C2} The name comes from a second meaning. [The number is also the correlation that we expect between two people from the same place.]{C2} With 10 per cent, two neighbours resemble each other a little more than two strangers.

The figure shows two cities with the same total variation. Each dot is a person, each short bar the average of a neighbourhood, and the dashed line the average of the city. In the first city, the places hold 5 per cent of the variation, in the second one 50 per cent.

![Two cities with twelve places each and dots for people. In the first city, the averages of the places lie close together, and the dots overlap widely. In the second one, the averages lie far apart, and the dots of many places hardly overlap.](figures/two_cities.svg)

How large is it in real life? Juan Merlo and colleagues (2016) looked at 43,291 patients of general practitioners in Malmö in Sweden and at the 218 neighbourhoods in which they lived. [Among people of the same age, sex and income, the intraclass correlation was 1 per cent for the use of psychotropic drugs. For the choice between a private and a public general practitioner, it was close to 60 per cent.]{C3} So the address says next to nothing about who takes such drugs, and a great deal about who sees a private doctor. (Both outcomes are yes or no. The share is then calculated on another scale, see the last section.)

::: check
In a study on the weight of schoolchildren, the intraclass correlation of the schools is 2 per cent. A newspaper writes: "Schools have no influence on weight." What does the number say, and what does it leave open?
+++
It says that 2 per cent of the differences in weight lie between schools. So knowing the school tells you very little about the weight of a child. It leaves open what schools could do. If all schools offer equally little sport, they do not differ, and the share is small, although more sport might help everywhere.
:::

## What the average of a small place is worth {#shrinkage}

Once we know how much places differ, we can come back to the ranking. A neighbourhood with four people in the survey has an average blood pressure of 150, the whole city one of 130. Is this neighbourhood really so high?

Part of the distance is chance. The average of only four people wavers a lot. The model asks how much of the distance to expect from chance and how much from true differences between places, and keeps only the second part. [The share that is kept is called the shrinkage factor, or weight: the variance between places, divided by the sum of this variance and the variance within places divided by the number of people.]{C4}

::: example Two neighbourhoods
The average of the city is 130, the variance between places 16, the variance within places 144.

- **Four people, observed average 150.** Chance: 144 ÷ 4 = 36. Weight: 16 ÷ (16 + 36) = 0.308. Of the 20 mmHg above the city, 0.308 × 20 = 6.2 are kept. The estimate is **136.2**.
- **81 people, observed average 138.** Chance: 144 ÷ 81 = 1.78. Weight: 16 ÷ (16 + 1.78) = 0.900. Of the 8 mmHg above the city, 0.900 × 8 = 7.2 are kept. The estimate is **137.2**.

In the table of averages, the small neighbourhood stands far ahead. In the model, the large one does.
:::

This pull towards the average is called **shrinkage**. It feels like cheating at first, because the four people really had 150. But the question is about the neighbourhood and not about these four. A second survey with four other people would probably find a lower average, as with every extreme result that partly came from chance. The best guess for a place combines what its own people say with what the other places teach about how much places differ.

[The pull is strong if a place has few people, if people within places differ a lot, and if places differ little.]{C4} It is weak in the opposite case. With no people at all from a place, the best guess is the average of all.

::: pitfall Fair to the group, hard on the special case
[Shrinkage makes the estimates better on average over all places.]{C21} For a single one, it can be wrong. A small village with a real problem is pulled towards the average like any other. So a low estimate for a small place means "we cannot tell yet" and never "there is no problem".
:::

::: check
Two regions have the same observed average and the same number of people. After the model, one stands closer to the average than the other. How can this be, if both belong to different countries that were analysed separately?
+++
The weight also contains the variance between places. In a country whose regions differ little, an unusual average is more likely to be chance, so the pull is stronger. The estimate for a region depends on how much all other regions differ.
:::

## Why the intervals change {#intervals}

The third problem of the opening was the interval. People from the same place are partly copies of each other. So a sample of 1,000 people from 40 places tells less than 1,000 people from everywhere. The **design effect** says how much less: [1 plus the number of people per place minus 1, times the intraclass correlation. Dividing the number of people by it gives the effective sample size.]{C5}

With 25 people from each of 40 places and an intraclass correlation of 10 per cent, the design effect is 1 + 24 × 0.10 = 3.4. For everything that belongs to a place, such as its deprivation, the 1,000 people are worth 1,000 ÷ 3.4 = **294** independent people. Intervals become wider by the square root of 3.4, or 1.8 times.

Leaving out the places can therefore mislead badly. [In a teaching example of the University of Bristol, pupils in girls' schools did better than those in mixed schools by 0.24 standard deviations. In the ordinary regression, the standard error is 0.034. In the multilevel model, it is 0.117, more than three times as large.]{C6}

For characteristics of people, the picture is different. If women and men live in the same places, they are compared there. The differences between places drop out of this comparison, and the interval can even become a little narrower. You will see both in the practice.

There is a trap in the other direction, too. [Merlo and colleagues (2018) point out a paradox: the less a place says about health, the sooner a small link with one of its characteristics becomes statistically clear.]{C7} With an intraclass correlation of 1 per cent, the intervals for deprivation are narrow, and a tiny difference becomes "significant". So report the intraclass correlation beside every result on places.

::: check
A trial compares 10 schools with a new sports programme with 10 schools without it, 60 children in each. The authors analyse 1,200 children as if they were independent. What happens to their interval, and what would help more: 60 children more in each school, or 20 more schools?
+++
The programme belongs to the school, so the children of a school count as partly the same information. The interval is too narrow. More schools help more. Further children in the same schools add little, because they resemble those who are already there.
:::

## The model {#model}

::: skip
Skip this section if you can write down a regression with a random intercept and say what each part means.
:::

All of this fits into one equation. A multilevel model is a regression with one more piece. For person $i$ in place $j$:

$$y_{ij} = \beta_0 + \beta_1\, \text{age}_{ij} + \beta_2\, \text{deprivation}_j + u_j + e_{ij}$$

- $\beta_0$, $\beta_1$ and $\beta_2$ are read as in every regression. Age has the index $ij$, because it differs from person to person. Deprivation has only $j$, because everybody in a place shares it.
- $u_j$ is the level of the place: how far it lies above or below what age and deprivation predict. The model sees these levels as draws from a normal distribution around zero and estimates their variance. They are called [random effects](primer:fixed-effects-regression#choose), and this version has a **random intercept**.
- $e_{ij}$ is what is left for each person.

With characteristics in the model, the variances describe what is left between places and within them. If deprivation goes along with a part of the differences between places, the variance of $u_j$ falls.

A further step lets a coefficient differ between places as well, for example because age goes along with blood pressure more closely in some of them. This is a random slope.

The places can be schools, hospitals, countries, or the same person at several times. The model needs enough of them. With five countries, nobody can say how much countries differ in general, just as nobody would estimate a standard deviation from five people. Then give each country a level of its own, as in the next section.

::: check
A model for the reading scores of pupils holds no characteristics. The variance between schools is 12, the variance within them 108. Now the age of the pupils enters. The variance within falls to 90, and the one between stays at 12. What happens to the intraclass correlation? Have the schools become more important?
+++
It rises from 12 ÷ 120 = 10 per cent to 12 ÷ 102 = 11.8 per cent. The schools differ exactly as much as before. Age has gone along with a part of the differences among pupils, so less is left there, and the same 12 are a larger part of the rest. So compare the variances of two models beside the shares.
:::

## Random or fixed levels? {#choose}

::: skip
Skip this section if you can say what fixed levels remove, and why they leave no room for characteristics of places.
:::

The model draws the levels of the places from one distribution. You could also give each place a level of its own with [fixed effects](primer:fixed-effects-regression). Which one fits follows from the question.

| Question | Random levels | Fixed levels |
| :-- | :-- | :-- |
| How much do places differ? | Yes, as a variance | Only place by place |
| What goes along with characteristics of the place? | [Yes]{C8} | [No, they cannot be told apart from the levels]{C8} |
| How do small places stand? | Better guess through shrinkage | Raw averages |
| What about unmeasured differences between places that go along with the exposure? | They can distort the result | They drop out |

The last row is the price. The model with random levels treats them as unrelated to the exposure. If you compare smokers and others, and places with many smokers also have other problems, a part of these problems ends up in the coefficient. The primer on fixed effects shows this, and a way to have both.

## In a report {#report}

Whichever levels you choose, a reader has to see them. Name the levels and their numbers: how many people in how many places, and the smallest and largest place. Give both variances or the intraclass correlation, first without and then with characteristics in the model. All of these are estimates from a sample, so the intraclass correlation needs an interval like any other number. The practice shows how to get it. Show rankings only with intervals, and say that the estimates are shrunken.

[In R, the function lme of the package nlme fits such models.]{C18} The package lme4 does so, too.

For yes/no outcomes, such as smoking, there are logistic multilevel models. [Their intraclass correlation is mostly calculated on another scale. A median odds ratio translates the variance between places into an odds ratio.]{C9} The ideas of this primer stay the same.

::: formal Where the weight comes from
Let $\bar y_j$ be the observed average of $n_j$ people, $\mu$ the overall average, $\tau^2$ the variance between places and $\sigma^2$ the variance within them. We look for the number $w$ that makes the guess $\mu + w\,(\bar y_j - \mu)$ best on average.

The observed distance consists of a true part with variance $\tau^2$ and a chance part with variance $\sigma^2/n_j$. The expected squared error of the guess is

$$(1 - w)^2\, \tau^2 + w^2\, \sigma^2/n_j.$$

It is smallest for

$$w_j = \frac{\tau^2}{\tau^2 + \sigma^2/n_j}.$$

With $n_j = 1$, this is the intraclass correlation. The weight is also called reliability, because it is the correlation that we would expect between the averages of two independent samples of $n_j$ people from the same places.
:::
