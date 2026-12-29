## Misunderstandings

- **"The family has more money, so it is richer."** Let the learner say how many single persons the household counts for, and what each of them could buy alone.
- **"1,429 euros is what each member receives."** Nobody receives this sum. It is the income with which a person living alone would live about as well.
- **"The modified OECD scale is the right one."** It is a convention {C5}. Ask what it assumes about sharing, and what the two extremes assume.
- **"The lowest fifth has become smaller."** It always holds 20 per cent of the people. The share below 60 per cent of the median can change {C7}.
- **"With a larger scale, the gap always shrinks."** It depends on the outcome. In the toy example, exhaustion moves the other way.
- **"Health differs more per 1,000 euros, so the link is stronger."** Let the learner divide all incomes by two and look at the number {C9}.
- **"People without an answer are poor."** In the practice, they are younger, live in larger households, and are a little more satisfied with their health.

## Other explanations

- **A shared flat.** One heating bill for two people, but two plates on the table. The scale is the average of both.
- **A queue.** Everybody in the country stands in a queue by income. A rule decides where families enter it. The people behind and in front of them move as well.
- **From the figure.** The flat line is the person alone. Each crossing is a point at which two households change places.
- **Backwards.** To live like a person alone on 1,900 euros, a family of four needs 1,900 × 2.1 = 3,990 euros.

## Toy example

The state holds what each further adult and each child counts for (`adult`, `child`), the income of the older person alone and of the family (`pension`, `family`), the rise of all incomes in per cent (`rise`), the per cent of older people alone who answer (`stated`), and `outcome` (0 poor health, 1 exhaustion).

Experiments: 1. A child counts 0.5 in place of 0.3: the family falls from 1,095 to 920 euros and takes the last place, and the gap in exhaustion turns from −14 to +6. 2. All incomes rise by 20 per cent: the line moves from 1,080 to 1,296 euros, and 20 per cent stay below it. 3. Half of the older people alone do not answer: the gap in poor health falls from 26 to 13.6 points.

Challenges, with a solution each: a pension of 1,080 euros or more. A child counts 0.35 or more, with 0.5 for adults. The family has 3,990 euros.

If the learner asks why the bars jump: each kind of household is alike in this town, so a whole fifth changes at once. In real data the change is smooth.

## Real-world example

The groups are per cent of the median, and not fifths. So they differ in size, and all of them could be empty except the middle ones. The article counts everybody from 15 on as 0.5, Eurostat from 14 on.

If the learner reads "8.6 years less because of poverty", ask for the two directions, and for how long people stay in a group. If the learner asks why men differ more than women, say that the article describes this and does not explain it.

## Quiz

- **Q1:** the child of 15 counts 0.5. If 1,750 comes out, all three children were counted with 0.3.
- **Q3:** the median is the income of the person in the middle. It does not move if only the top changes.
- **Q4:** if 1,260 comes out, the learner took the mean.
- **Q7:** a good answer names wealth or the owned flat, and one more measure. "Income is useless" goes too far {C14}.
- **Q8:** the direction of the error stays open without knowledge about the 240 people.
- **Q11:** two weighted averages, then their difference.

## R practice

- **by-age:** 7.6 points from 25 to 64, and 13.5 from 65 on. Both are larger than the 4.0 of everybody, because older people stand in the upper fifths more often if income is counted per head.
- **risk:** the line stands at 1,050 zloty. Below it are 16.3 per cent of all, 18.2 of the children and 11.7 of the people aged 65 or older. If the line is far off, `known` was not sorted by `modified` first.
- **missing:** 9.4 per cent of the people, 3.5 points less dissatisfied, limits about −5.7 and −1.3. They differ a little with every seed.
- **The objects:** `people` (28,772 rows), `home`, `known` (26,380 rows), `places`, the functions `fifth_of()`, `who()`, `rates_of()` and `new_sample()`, `rules`, `rates`, `gaps`, `ids`, `draws`.
- **Own data:** the script stops if a name is wrong, if weights are not positive, or if a household has no adult. It cannot notice codes for missing answers, or an income per year in some rows.

## Limits

The primer turns the money of a household into a position. It does not ask whether income harms or protects health, nor how unequal incomes affect a whole society. Building an index of wealth from belongings is a topic of its own. For groups below the median in years of life, see the real-world example. For all other measures of social position, the [overview](primer:measures-of-social-position) helps.
