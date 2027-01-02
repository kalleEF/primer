## Misunderstandings

- **"The family has more money, so it is richer."** Let the learner say how many single persons the household counts for, and what each of them could buy alone.
- **"1,429 euros is what each member receives."** Ask what each of the four would have if they moved into four flats: 750 euros. 1,429 is the income with which a person living alone would live about as well.
- **"The modified OECD scale is the right one."** It is a convention {C29}. Ask what it assumes about sharing, and what the two extremes assume.
- **"The lowest fifth has become smaller."** Ask how many of 1,000 people belong to it, in a rich and in a poor town. The share below 60 per cent of the median can change {C7}.
- **"The rule decides how unequal health is."** Ask for the gap within each age group of the invented country: 4 and 10 points under both rules. With a quarter of older people, both rules give 5.5 points at the same age. In the practice, the range shrinks from 22 to less than 4 points.
- **"With a larger scale, the gap always shrinks."** Ask for an outcome that is frequent in families. In the toy example, exhaustion moves the other way.
- **"Health differs more per 1,000 euros, so the link is stronger."** Let the learner divide all incomes by two and look at the number {C9}.
- **"People without an answer are poor."** Ask how one could find out. In the practice, they are 3 years younger on average and dissatisfied with their health less often. Their income stays unknown.

## Other explanations

- **A shared flat.** One heating bill for two people, but two plates on the table. The scale is the average of both.
- **A queue.** Everybody in the country stands in a queue by income. A rule decides where families enter it. The people behind and in front of them move as well.
- **From the figure.** The flat line is the person alone. Each crossing is a point at which two households change places.
- **Backwards.** To live like a person alone on 1,900 euros, a family of four needs 1,900 × 2.1 = 3,990 euros.

## Toy example

`adult` and `child` are what each further adult and each child counts for. `pension` and `family` are the incomes of the older person alone and of the family. `rise` is the rise of all incomes in per cent, and `stated` the per cent of older people alone who answer. `outcome` is 0 for poor health and 1 for exhaustion.

Experiments: 1. A child counts 0.5 in place of 0.3: the family falls from 1,143 to 960 euros and takes the last place. The gap in poor health turns from 26 to −2, and the one in exhaustion from −14 to +6. 2. All incomes rise by 20 per cent: the line moves from 1,080 to 1,296 euros, and 20 per cent stay below it. 3. Half of the older people alone do not answer: the gap in poor health falls from 26 to 13.6 points.

Challenges, with a solution each: a pension of 1,080 euros or more. Each further adult counts 0.9 or more. The family has 3,990 euros.

If the learner asks why the bars jump: each kind of household is alike in this town, so a whole fifth changes at once. In real data the change is smooth.

## Real-world example

The groups are per cent of the median, and not fifths. So they differ in size, and the outer ones could be empty. The article counts everybody from 15 on as 0.5, Eurostat from 14 on.

A life expectancy is built from risks at each age. So the trap of the explainer, older people who move between the ends of the row, cannot change it.

If the learner reads "8.6 years less because of poverty", ask for the two directions, and for how long people stay in a group. If the learner asks why men differ more than women, say that the article describes this and does not explain it.

## Quiz

- **Q1:** the child of 15 counts 0.5. If 1,750 comes out, all three children were counted with 0.3.
- **Q3:** the median is the income of the person in the middle. It does not move if only the top changes.
- **Q4:** if 1,260 comes out, the learner took the mean.
- **Q7:** a good answer names wealth or the owned flat, and one more measure. "Income is useless" goes too far {C14}.
- **Q8:** the direction of the error follows from the people who are missing. It is too small without ill people with little money or healthy people with much, and too large without healthy people with little, such as students. Accept a direction if the answer names such people, and also the answer that it stays open without knowledge about the 240.
- **Q11:** two weighted averages, then their difference.
- **Q17:** the average of two gaps, weighted with the sizes of the age groups. If 8 comes out, the sizes were left out.

## R practice

- **The guided result:** among all ages 27.0, 19.9, 15.6 and 5.5 points (total, root, modified, per head), at the same age 13.8, 16.4, 15.2 and 13.0. The rest of the range was age.
- **older:** 12.7 points by total income and 19.2 per head, among people aged 65 or older. The difference of 6.5 points has an interval from about −4 to 17, so the order is open. In the highest fifth of total income, they live in households of more than four people on average, so much of this income is not theirs alone.
- **risk:** with the modified scale, the line stands at 1,050 zloty, with the square root at 1,212. Older people alone below the line: 14.8 per cent (about 13 to 18) and 25.7. Their own income is the same under both rules. The median moves, because all larger households are divided by less.
- **missing:** 9.4 per cent of the people, 5.7 points less often dissatisfied, limits about −8.6 and −2.7. They are 45 years old on average, the others 48. They differ a little with every seed.
- **The objects:** `people` (28,772 rows), `home`, `known` (26,380 rows), `places`, the functions `fifth_of()`, `who()`, `rates_of()`, `gaps_of()` and `new_sample()`, `rules`, `rates`, `gaps`, `ids`, `draws`.
- **Own data:** the script stops if a name is wrong, if weights are not positive, if a household has no adult, or if an age group has nobody in an outer fifth. It cannot notice codes for missing answers, or an income per year in some rows.

## Limits

The primer turns the money of a household into a position. It does not ask whether income harms or protects health, nor how unequal incomes affect a whole society. Building an index of wealth from belongings is a topic of its own. For groups below the median in years of life, see the real-world example. For all other measures of social position, the [overview](primer:measures-of-social-position) helps.
