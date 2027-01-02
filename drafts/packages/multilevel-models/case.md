## The question {#question}

Many children in England gain too much weight while they are at primary school. Some schools seem to do better than others. If this were true, money for prevention could go to the "hot spots", and the others could learn from the "cold spots". An earlier study of 35 schools in Leeds had suggested just that. Andrew Williams and colleagues put the idea to a harder test. They published the result in 2014.

## What they did {#design}

To see whether schools stand out, one needs the weight of many children. In England, a national programme weighs and measures them at the age of 4 to 5 and again at 10 to 11. [The authors used five years of it: 57,976 children in 300 primary schools in the county of Devon.]{C10} The outcome is the body mass index in comparison with children of the same age and sex, in standard deviations.

For each year separately, they ranked the schools in three ways:

1. **Observed:** by the average of their pupils.
2. **Expected:** by the distance from what one would expect from the ethnicity of the children and the deprivation of their neighbourhoods. A multilevel model with schools and neighbourhoods gave this distance.
3. **Value added:** by the difference in this distance between the oldest and the youngest pupils.

Then came the decisive step. If a school does something to the weight of its pupils, it should stand at a similar place next year. So the authors compared the rankings of five years with each other.

## What they found {#results}

The first number already gives a warning. [The intraclass correlation of the schools was between 0.005 and 0.021 in the five years.]{C11} At most 2 per cent of the differences in weight lay between schools.

And the rankings jumped. [The agreement between the observed rankings of two years, on a scale on which 1 is full agreement, was between 0.10 and 0.23. For value added, it was between −0.06 and 0.10.]{C12} One of the schools in the article stood on place 2 of the observed ranking in the first year and on place 158 in the next.

The authors also cut each ranking into five equal groups. [The agreement of the groups over the years, beyond what chance alone would give, was 0.06 on a scale up to 1.]{C13} The article translates this into "only around 5% of the schools remained in the same" fifth. Read this sentence with care. The number 0.06 is no share of schools. It says that the fifths of the five years agree hardly better than if they had been drawn by lot.

::: check
Schools that stand high in one year and low in the next: is this a sign that they changed their programme?
+++
Probably not. With so little variation between schools, most of the distance of a school from the average is chance, and chance does not repeat itself. A school at the top in one year is expected to stand much closer to the middle in the next, even if nothing has changed.
:::

## How stable could a ranking be at best? {#reliability}

Is 0.10 to 0.23 a bad result, or is it what such a small variation allows? We can calculate what to expect. In the first year, there were 10,376 children in 290 schools, about 36 per school, and the intraclass correlation was 0.019. The [weight](primer:multilevel-models#shrinkage) of a school's average is then

$$\frac{0.019}{0.019 + 0.981/36} = 0.41.$$

In the fourth year, the most favourable one, it is 0.47, in the last year 0.16. [So at best, 16 to 47 per cent of the differences between the observed averages of a year were true differences between schools. The rest was chance.]{C14}

The weight is also the correlation that we would expect between the averages of two years. If the true differences had stayed the same, we would expect about 0.4 for most pairs of years. The observed agreement of 0.10 to 0.23 is lower. So besides chance, even the small true differences seem to change from year to year.

::: check
A county has the same differences between schools, but 400 children per school. What would the weight be with an intraclass correlation of 0.019, and what would it mean?
+++
0.019 ÷ (0.019 + 0.981 ÷ 400) = 0.89. Then the averages would be reliable, and the ranking of the schools fairly stable. But the differences would be just as small as before. A stable ranking of tiny differences is still a ranking of tiny differences.
:::

## What the authors conclude {#conclusion}

All this left little room for hot spots. [The authors conclude that single primary schools hardly differ in what they do to the weight of their pupils. Rankings are no reliable way to find schools that need money, and prevention has to reach beyond the school gates.]{C15}

The first two points follow from the numbers. The third one needs a second look. A small variation **between** schools does not show that schools cannot do anything. It shows that they did not differ much between 2006 and 2011. If all of them had offered an hour of sport each day, every child might have weighed less, and the intraclass correlation would still be 2 per cent. To learn what a programme can do, you need a trial in which some schools have it and others do not.

There are limits, too. The youngest and the oldest pupils of a year are different children, so "value added" compares two generations of pupils. And one county in the south-west of England is not the whole country.

## What to take from it {#lessons}

- Look at the variation between places before you rank them. If it is small, the ranking is mostly chance.
- Ask for the same ranking in another year. This is the simplest test, and most league tables never face it.
- "The places do not differ" and "the places do not matter" are two different sentences.

A fair sentence for a report would be: "Between 2006 and 2011, about 2 per cent of the differences in body mass index among pupils in Devon lay between schools. Rankings of the schools changed strongly from year to year, so they cannot show where help is needed."
