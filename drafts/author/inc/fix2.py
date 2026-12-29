import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
P = "/home/claude/work/v16/draft/measuring-income/practice/"
edit(P + "practice.Rmd", [
 ("[The Social Diagnosis is a panel study of households in Poland with eight rounds between 2000 and 2015.]{.C24}", "[The Social Diagnosis is a panel study of households in Poland with eight rounds between 2000 and 2015.]{.C25}"),
 ("[net income of the household in the last month]{.C25}, in zloty.", "[net income of the household in the last month]{.C26}, in zloty."),
 ("In the lowest fifth, 19.2 per cent are dissatisfied with their health, in the highest 8.0 per cent. The gap is 11.2 percentage points.", "In the lowest fifth, 19.3 per cent are dissatisfied with their health, in the highest 7.9 per cent. The gap is 11.4 percentage points."),
 ("The same people, on the same day, with the same answers: the gap is 19.7, 14.8, 11.2 or 4.4 points. The order is the expected one. A study that names its rule in no place leaves its readers without the most important information.", "The same people with the same answers: the gap is 19.7, 14.8, 11.4 or 4.0 points. The order is the expected one. If a study does not name its rule, its readers cannot judge its gap."),
 ("Both intervals nearly touch. A colleague says: \"So the difference between the two rules could be chance.\" What does the third column say?", "Both intervals overlap. A colleague says: \"So the difference between the two rules could be chance.\" What does the third column say?"),
 ("The difference of 3.6 points has an interval of its own, from about 2.6 to 4.8. It is far from 0. Another sample would show a similar difference.", "The difference of 3.5 points has an interval of its own, from about 2.5 to 4.8. It is far from 0, so another sample would probably show a similar difference."),
 ("Per head, the gap is only 4.4 points. Is income per head really so weakly linked with health?", "Per head, the gap is only 4.0 points. Is income per head really so weakly linked with health?"),
])
D = "/home/claude/work/v16/draft/measuring-income/"
edit(D + "explainer.md", [("[After a diagnosis of cancer, incomes from work", "[Health has an influence on income as well.]{C27} [After a diagnosis of cancer, incomes from work"), ("Illness can lower income. [Health has", "[Health has")])
open(D + "sheet.md", "w").write(r'''## Question

How do people with little and with much money differ in health, if households of different size are made comparable?

## You need

The disposable income of the household, the number of its members aged 14 or older and under 14, an outcome for each person, and weights if there are any. Members of one household need a common number.

## You get

An income that counts for each member, fifths of people, the gap in the outcome between the lowest and the highest fifth, and the same gap under a second rule.

## Another method

Without cutting the row into fifths: the [concentration index](primer:concentration-index). For poverty: the share of people [below 60 per cent of the median]{C7}.

## Formula

$$e_\text{modified} = \frac{Y}{1 + 0.5\,(A - 1) + 0.3\,K} \qquad e_\text{root} = \frac{Y}{\sqrt{A + K}}$$

$Y$ disposable income of the household, $A$ members aged 14 or older, $K$ children under 14.

## In R

```r
# dt: one row per person. household, income (net, of the whole household), adults
# (14 or older), children (under 14), outcome (0/1 or a number), weight
library(data.table)
dt <- dt[!is.na(income)]  # report how many people this leaves out
dt[, modified := round(income / (1 + 0.5 * (adults - 1) + 0.3 * children), 2)]
dt[, root := round(income / sqrt(adults + children), 2)]
gap <- function(d, rule) {
  # Place in the row of all people. Equal incomes share the middle of their range
  row <- data.table(x = d[[rule]], w = d$weight)[, .(w = sum(w)), keyby = x]
  row[, place := (cumsum(w) - w / 2) / sum(w)]
  p <- row$place[match(d[[rule]], row$x)]
  # Weighted mean of the outcome in the lowest minus the highest fifth
  m <- function(k) weighted.mean(d$outcome[k], d$weight[k], na.rm = TRUE)
  m(p <= 0.2) - m(p > 0.8)
}
both <- function(d) c(modified = gap(d, "modified"), root = gap(d, "root"))
both(dt)
# Intervals from 500 new samples of whole households
ids <- unique(dt$household)
setkey(dt, household)
draws <- replicate(500, both(dt[.(sample(ids, replace = TRUE)),
  allow.cartesian = TRUE]))
apply(draws, 1, quantile, c(0.025, 0.975))
```

## Reading the result

"In the lowest income fifth, [outcome] is *modified* points more frequent than in the highest. With the square root in place of the modified OECD scale, the gap is *root* points."

## Typical mistakes

- [Naming no scale, or choosing it after a look at the results.]{C5}
- Counting households in place of people when the fifths are formed.
- [Comparing numbers per 1,000 euros between two scales.]{C9}
- Leaving out people without a stated income in silence.
- [Reading the gap as what more money would do: health has an influence on income as well.]{C27}

## In a paper

We used the disposable income of the household, divided by the modified OECD scale, and formed fifths of all persons. The [N] per cent without a stated income are described separately. We report the difference between the lowest and the highest fifth with intervals from a bootstrap of households (500 samples), and repeated the analysis with the square root scale.

## References

S1 S2 S4
''')
open(P + "sheet_test.R", "w").write('''# Test of the R lines on the cheat sheet: dissatisfaction with health in Poland, round of 2015

## ---- before ----
library(data.table)

# The people of the practice under the names that the lines expect
dt <- fread("data/households.csv")[, .(household, income, adults, children,
  outcome = dissatisfied, weight)]

## ---- after ----
# Second calculation in base R: the weight of all people with less money, plus half of the weight
# of those with the same income
second <- as.data.frame(dt)
gap_again <- function(x) {
  at <- tapply(second$weight, x, sum)
  below <- c(0, cumsum(at)[-length(at)])
  place <- ((below + at / 2) / sum(at))[as.character(x)]

  # Differences of two group means as the coefficient of a regression
  ends <- place <= 0.2 | place > 0.8
  low <- as.numeric(place[ends] <= 0.2)
  coef(lm(outcome ~ low, data = second[ends, ], weights = second$weight[ends]))[["low"]]
}

# The lines of the sheet against the second calculation
result <- both(dt)
results <- data.table(
  quantity = c("gap with the modified scale", "gap with the square root"),
  # From the lines of the cheat sheet
  value = unname(result),
  # From the second calculation
  expected = c(gap_again(second$modified), gap_again(second$root))
)
''')
open(D + "tutor.md", "w").write('''## Misunderstandings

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
''')
