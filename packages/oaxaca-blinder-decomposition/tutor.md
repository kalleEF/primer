## Misunderstandings

- **"The composition part is what would disappear with equal incomes."** Ask what else would have to stay the same. Then ask whether illness could lower the income {C11}.
- **"The remaining part is discrimination."** Let the learner name three characteristics that are missing in the model {C12}.
- **"Income works against the couples, because its row in the remaining part is negative."** Count the income from 2,200 euros on: the row becomes zero {C7}.
- **"The contribution of income is a fact about income."** In the primer, it falls from 6.0 to 4.8 when a second variable joins. Ask why.
- **"The average coefficient is the correct one."** Each choice belongs to a question. Let the learner say the question for 7.2 and for 4.8.
- **"Equal incomes close the gap by the composition part."** With the line of the single parents, 2.8 points remain, and not 4.0. The first experiment shows the same with other numbers.
- **"No remaining part, no difference."** Lines can cross. The third experiment shows it.

## Other explanations

- **A trip in two stages.** First, single parents walk along their own path to the income of the couples. Then they change to the path of the couples. The heights of both stages add up to the gap.
- **An exchange of characteristics.** Give one group the average characteristics of the other in its own regression. The mean that comes out usually lies between the two real means, and it separates the parts. If both parts have different signs, it lies outside.
- **With Kitagawa.** Shares become means, rates become coefficients. If all variables are groups, both calculations are the same {C4}.
- **A bill.** The composition part is a bill with one line for each article. The remaining part is the difference that the bill does not account for. Its rows depend on how you label the articles.

## Toy example

The state holds the average incomes in 1,000 euros (`xS` single parents, `xC` couples), the score of each line at 2,000 euros (`hS`, `hC`) and the points per 1,000 euros (`bS`, `bC`). `ref` is 0 for the average coefficient, 1 for the single parents and 2 for the couples. `zero` is the income from which the counting starts.

The start shows the families of the explainer. Experiments: 1. Two other groups, 54.4 and 65.8 points. With 1,200 euros and their own line, couples reach 61.6, and 7.2 points remain, more than the remaining part of 4.4. 2. The same groups: counting from 1,500 euros changes only the rows, level from 12.0 to 6.0, slope from −7.6 to −1.6. 3. The lines cross at 2,200 euros. The remaining part is 0, and at 1,000 euros the groups are 7.2 points apart.

Challenges, with a solution each: count from 2.2. A slope of 9 for single parents with their coefficient (composition 10.8 against 4.8). Couples with 1,400 euros (gap 4.4, composition −1.0, remaining +5.4).

## Real-world example

The usual error is to read 65 per cent as a share of all distress. It is a share of 14.4 points. The second error is to take the minus sign of education as "education protects unemployed women". The sign comes from a product: the difference in education, which the article shows for women and men together only, and a coefficient that lets less education go along with less reported distress.

The coefficients come from a pooled model. The authors write that it was a model "as an additional variable", which most likely means that the group was in it {C22}. The article prints its results as log odds. The numbers fit shares of people, such as 0.286 and 0.142, and the primer reads them so. If the learner has the article open, mention this.

If the learner asks for a better design: follow people from before they lose their job, and compare their distress before and after with people who kept theirs. The primer on [fixed effects regression](primer:fixed-effects-regression) shows how.

## Quiz

- **Q2:** if 9 comes out, the learner stopped at the whole gap. If 6 comes out, only the levels were compared.
- **Q5:** the point is that both are right, and that neither row should be reported.
- **Q6:** ask what the coefficient of income compares, once education is in the model.
- **Q8:** a wrong sign is common. More sleep goes along with less pain.
- **Q9:** a good letter asks for the other versions and for the reason of the choice.
- **Q10:** accept any two assumptions that a change of jobs would need.

## R practice

- **category:** the blank of the levels is `"high", "medium", "low"`. The sums use the column `composition`. Both are 0.034. In the remaining part, the level falls from 2.63 to 2.22, and the rows of education change their signs.
- **borrowed-means:** `sum(mean_2 * coefficient_1)` gives 1.82. The means of the employed meet the coefficients of the unemployed. The real mean of the unemployed is 2.33, so the difference of 0.51 is the composition part with their coefficients.
- **women:** composition +0.17 (about 0.10 to 0.24), remaining +0.17 (about 0.00 to 0.30). The variable work contributes most, +0.15 for its two rows together. If the learner reads `workother` or `workunemployed` alone, let them leave out another category: the rows change, and the sum stays.
- **intervals:** the limits differ a little with every seed. The checks allow for it.
- **If `split_gap()` stops with "A category is missing in one of the groups",** the two regressions have different columns. Join categories, or leave the variable out. Without this check, `merge()` would drop the row, and both parts would no longer add up to the gap.
- **Own data:** text columns become categories. The first one in the alphabet is left out.

## Limits

The primer covers two groups, one outcome and linear regression. For logistic regression, the contributions need further rules. Gaps at other points than the mean, such as the highest tenth, need other methods. Whether a change of a characteristic would close a gap is a causal question, and the overview "Causal questions in social epidemiology" starts there. The families are invented.
