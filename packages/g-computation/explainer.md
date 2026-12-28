A town pays nurses to visit older people at home, so that fewer of them end up in hospital. After a year, the council looks at 1,000 residents. Of the 400 who were visited, 26 per cent had been admitted, and of the 600 others 18 per cent. A councillor wants to stop the visits. Would you agree?

The nurses went to people in poor health first. So the table also shows health:

| Health at the start | Visited | Visited: admitted | Not visited | Not visited: admitted |
| :-- | --: | --: | --: | --: |
| Good (600 people) | 120 | 5% | 480 | 10% |
| Poor (400 people) | 280 | 35% | 120 | 50% |
| All | 400 | 26% | 600 | 18% |

## Why ask what would have happened? {#motivation}

The question of the council is typical of public health. What would happen if a programme ended, if nobody smoked, if everybody ate as recommended? The answer matters before money is spent, and nobody can observe it, because each person lives in one world only. All we see are people with the programme and other people without it, and the two groups usually differ in more than the programme.

The usual tool for such data is a regression that adjusts for these differences. It returns one number for the visits, often an odds ratio such as 0.5. A council can do little with this number. It wants to know how many admissions there would be with the visits, and how many without them.

G-computation uses the same regression and goes one step further: it lets the model describe both worlds and compares them. [James Robins laid the ground for this in 1986, when he extended the old idea of standardisation.]{C25} Today, [the US authority for medicines describes the method in its advice on trials]{C36}, and researchers use it to ask, for example, [how many deaths a healthier diet would prevent.]{C30 C31}

The method cannot work miracles. If an important difference between the groups was never measured, the result is wrong, however careful the calculation is. For differences that nobody has measured but that stay the same over the years, [fixed effects regression](primer:fixed-effects-regression) can help. With the numbers of the town, you will now carry out the four steps by hand, find out whose effect the council needs, and see what has to hold before a result may be called an effect.

## Two worlds {#idea}

:::skip
Skip this section if you can say what the average effect of a programme means in terms of two worlds with the same people.
:::

Look at the table of the town once more. In good and in poor health, the visited do better. Over all 1,000 people, the visited do worse, because 280 of these 400 were in poor health. The simple comparison mixes the visits with the health of the people who got them. This is confounding.

Do the visits work? [Think of two worlds with the same 1,000 people: in one, everyone is visited, in the other, nobody is. The difference between the two is the average effect of the visits.]{C1} Each person lives in only one of them. G-computation uses a model to describe both.

## Four steps {#steps}

:::skip
Skip this section if you can name the four steps and carry them out for a small table with two groups by hand.
:::

How do we get from the table to these two worlds? G-computation takes four steps:

1. **Model.** [Describe how the outcome depends on the exposure and the confounders.]{C2} In our town, the four percentages for good and poor health are the model.
2. **Copy.** Take the data of all 1,000 people twice. In one copy, set everyone to visited, in the other nobody. Leave everything else as it is.
3. **Predict.** [Let the model give every person a risk in both copies.]{C2}
4. **Average and compare.** [Take the mean of each copy, then the difference or the ratio of the two means.]{C2}

:::example Both worlds of the town
The model gives each person two risks, also for the observed world. For example:

| Health | In reality | Risk with visits | Risk without |
| :-- | :-- | --: | --: |
| poor | visited | 35% | 50% |
| good | not visited | 5% | 10% |

- **Visits for everyone:** 600 people with 5 per cent and 400 with 35 per cent make 30 + 140 = 170 admissions, or 17 per cent.
- **Visits for nobody:** 600 people with 10 and 400 with 50 per cent make 60 + 200 = 260 admissions, or 26 per cent.
- **Difference:** 17 − 26 = −9 percentage points. If health is the only confounder, visits for everyone would prevent 90 admissions among 1,000 people.
:::

In the figure, the height of a block is the risk, its width the share of people, and the black line the average.

![Four columns with blocks. Observed: among the visited, 70 per cent are in poor health, among the others 20 per cent, and the averages are 26 and 18 per cent. On the right, the same 1,000 people twice, both times with 40 per cent in poor health: 17 per cent with visits for everyone, 26 per cent with visits for nobody.](figures/worlds.svg)

The sign has turned round. (That 26 per cent appears twice is a coincidence.) Both worlds contain the same people, so their health can no longer explain the difference. [This is standardisation, as in age-standardised rates, with the study population itself as the standard.]{C3}

:::check
The nurses ask what their work has done for the 400 people they visited, 120 in good and 280 in poor health. Calculate the difference for them.
+++
With visits, 6 + 98 = 104 of them were admitted, 26 per cent, as observed. Without visits, the model predicts 12 + 140 = 152 admissions, 38 per cent. The difference is −12 points.

The benefit is larger than the 9 points for everyone, because visits help more in poor health (15 points) than in good health (5 points), and most of the visited were in poor health.
:::

## Whose effect? {#whose}

:::skip
Skip this section if you know what ATE, ATT and ATU average over, and which question each of them answers.
:::

The nurses want to know what they have achieved among the 400 people they visited. Somebody else in the council would like to extend the visits to the 600 others. Both ask about the effect of the visits, and each of them for other people. An average needs a population, and the question decides which one. ATE means average treatment effect, ATT the effect in the treated, ATU in the untreated.

| Averaged over | Question that it answers | Our town |
| :-- | :-- | --: |
| everyone (ATE) | What if all were visited, compared with nobody? | −9 |
| [the exposed (ATT)]{C4} | [What has the programme done for those it reached?]{C5} | −12 |
| [the unexposed (ATU)]{C4} | [What would it bring to reach the others too?]{C5} | −7 |

The councillor wants to know whether to stop the visits. Which row of the table answers this? Decide now. The answer stands at the end, in "Back to the council".

[The three averages agree if the difference is the same at every level of the confounders, or if both groups have the same mix.]{C6} A linear model without products assumes the first.

:::formal The g-formula (optional, 3 minutes)
$A$ is the exposure (1 visited, 0 not), $L$ the confounder (health), and $Y$ the outcome (1 admitted, 0 not). $Y^{a}$ is the outcome that a person would have with the exposure $a$. [If the conditions below hold,]{C7}

$$E[Y^{a}] = \sum_{l} E[Y \mid A = a, L = l]\; P(L = l)$$

$E$ is a mean, here a risk. $E[Y \mid A = a, L = l]$ is the risk among people with exposure $a$ and health $l$. $P(L = l)$ is the share of all people with health $l$. For visits to everyone, this gives 0.05 × 0.6 + 0.35 × 0.4 = 0.17.

With several confounders, nobody lists all their combinations. [Averaging the predictions over the $n$ people of the study gives the same weights]{C8}, because frequent combinations occur often among them:

$$\hat{E}[Y^{a}] = \frac{1}{n} \sum_{i=1}^{n} \hat{m}(a, L_i)$$

$\hat{m}(a, L_i)$ is the prediction of the model for person $i$, with the exposure set to $a$ and the person's own confounders $L_i$. For the effect in the exposed, the sum runs over the exposed people only and is divided by their number.

The rest of this box uses three conditions that "What has to hold" explains, so read it afterwards. Why does the first formula give the mean of the world with exposure $a$? This mean is the average of $E[Y^{a} \mid L = l]$ over all levels of $L$. Exchangeability allows us to add the condition $A = a$, and consistency turns $Y^{a}$ into $Y$. Positivity makes sure that each of these means exists.
:::

## Why a model? {#model}

:::skip
Skip this section if you can say what a regression adds to a table of groups, and which variables belong into the model.
:::

So far, four percentages did the work of a model. In real studies, people differ in far more than good or poor health. One confounder with two levels fits into a table. [The practice adjusts for nine, among them age, weight and years of smoking. They form millions of combinations, and most contain nobody.]{C9} A regression fills the gaps: it assumes a shape, such as a curve for age, and learns from similar people.

Which variables belong in it? Confounders: they influence the outcome and go along with the exposure. Other causes of the outcome help too: [in a simulation study, models with all of them did best.]{C26} Leave out what the exposure itself changes, such as health after the visits. [If you know that a variable reaches the outcome only through the exposure, leave it out too: it can worsen bias from missing confounders. If unsure about this, keep it.]{C50} The distance to the nurses' office stays out, if it only decides who gets visits.

[Texts use several names for the method: g-computation, (parametric) g-formula, and marginal or regression standardisation.]{C10}

## What the coefficient says {#coefficient}

:::skip
Skip this section if you can say when the coefficient of a regression equals the average effect, why the odds ratio of a population differs from the one in a logistic model, and which measure a decision needs.
:::

If there is a regression anyway, why not report its coefficient? Because it often answers another question. Only in the first row of this table is the coefficient of the exposure the result of g-computation:

| Model | Coefficient of the exposure | G-computation |
| :-- | :-- | :-- |
| Linear | [difference in means between people with the same confounders]{C11} | [the same number]{C11} |
| Linear, with a product of exposure and confounder | difference for people whose confounder is 0 (good health: −5) | [average difference in the population]{C11} (−5 − 10 × 0.4 = −9) |
| Logistic | log odds ratio among people with the same confounders | two risks, and from them any measure for the population |

In the second row, −10 is the additional difference in poor health, and 0.4 the share of these people. [The FDA, the US authority for medicines, explains the last row with an invented drug that has the same odds ratio in both halves of a population:]{C13}

| | Success with the drug | With placebo | Odds ratio | Difference |
| :-- | --: | --: | --: | --: |
| [With a biomarker]{C13} | 80.0% | 33.3% | 8.0 | 46.7 |
| Without it | 25.0% | 4.0% | 8.0 | 21.0 |

:::check
For everyone, average the risks of both halves: 52.5 per cent with the drug, 18.7 with placebo. Is the odds ratio 8.0 again, higher or lower?
+++
Lower: (52.5 / 47.5) / (18.7 / 81.3) = 4.8, although nothing is confounded. G-computation averages risks and forms the odds afterwards. With the drug, the odds of the average risk are 1.1, while the odds of the two halves, 4.0 and 0.33, are 2.2 on average. The difference is 33.8 points, the average of 46.7 and 21.0.
:::

[Odds ratios and hazard ratios have this property, and they are called non-collapsible. Risk differences and risk ratios are collapsible.]{C12} So one study can report 8.0, another 4.8, and both are right. [The first is conditional, among similar people, the second marginal, for the population. Experts disagree on which of them a study should report.]{C14}

**Which measure fits?** [The difference says how many cases a programme would prevent, the risk ratio how many times higher or lower the risk is.]{C48} A decision on a programme needs the difference. [Compare conditional odds ratios only between models with the same variables: a further cause of the outcome changes them without any confounding. Marginal ones can be compared if the populations are alike and each model covers the confounding.]{C52}

:::check
A logistic model of the home visits gives an odds ratio of 0.5. The report says: "Visits halve the risk of admission." What is wrong, and what would you calculate?
+++
Half the odds is half the risk only if the risk is small. At a risk of 50 per cent, the odds are 1. Half of them are 0.5, which is a risk of 0.5 / (1 + 0.5) = 33 per cent.

Calculate both risks for the population with g-computation.
:::

:::pitfall The average person
Some software predicts with every confounder set to its mean. In our town, this person has 0.4 poor health, and nobody is like that. [Such a prediction describes one invented stratum. The average of all predictions describes the population.]{C15} A logistic model with one odds ratio for both groups gives this person a risk of 12 per cent with visits, and the population 17 per cent. In a linear model without curves or products of confounders, both agree.
:::

## What has to hold {#conditions}

:::skip
Skip this section if you can explain exchangeability, positivity and consistency with an example, and say which of them the data can show and what a model does for a group in which nobody was exposed.
:::

The four steps give a number for any data, also for bad ones. G-computation is arithmetic. [Its result is an effect only under conditions:]{C16}

| Condition | In our town | Can the data show it? |
| :-- | :-- | :-- |
| No unmeasured confounding (exchangeability) | among people with the same health, those with and without visits are alike | no: knowledge of the field has to say what is missing, such as living alone |
| [People with and without the exposure at every level (positivity)]{C17} | visited and other people in good and in poor health | partly: count them |
| A defined exposure (consistency) | "visited" means the same for all, such as once a month | no: the protocol has to say |
| A correct model | the model fits the link between health, visits and risk | partly: compare predictions with observed outcomes |

[The variables also have to be measured correctly, and the visits to one person must not change the risk of another.]{C16}

:::check
In another town, nobody in good health is visited. Yet the logistic model predicts their risk with visits. Where does this number come from, and what would you do?
+++
From the people in poor health. The model takes over their odds ratio, and no data can contradict it. [This is extrapolation, and the result is right only if the extrapolation is.]{C18}

[One way out is to limit the question to people in poor health, for whom both groups exist.]{C19} The effect in the visited needs no such guess: all of them are in poor health.
:::

## How certain is the result? {#uncertainty}

:::skip
Skip this section if you can describe how a bootstrap leads to an interval for the difference between two averaged predictions.
:::

A council should also know how far chance could have moved the result. A regression gives no standard error for the average of the predictions. [The usual way is the bootstrap: draw as many people as the study has, with replacement, repeat all four steps, and do this about 1,000 times. The standard deviation of the results is the standard error. An alternative is the delta method, a formula that derives the standard error from the uncertainty of the coefficients.]{C20} The 95 per cent interval is the result plus and minus 1.96 standard errors, or the middle 95 per cent of the 1,000 results. It covers chance only.

## A second opinion {#neighbours}

:::skip
Skip this section if you can say how inverse probability weighting answers the same question, and what it means if both methods disagree.
:::

Would another method come to the same result? This is worth knowing before a decision rests on it. [Inverse probability weighting answers the same question with another model: it describes who gets the exposure. Each person then counts with a weight, 1 divided by the probability of the exposure that they really had, so rare cases count more. If the two results differ strongly, this is a warning that a model may be wrong]{C21}, or that a few people have very large weights. [Doubly robust methods combine the two models and need only one of them to be right.]{C22}

:::formal Weights in our town (optional, 1 minute)
In good health, 20 per cent were visited. Each of these 120 people counts 1 / 0.2 = 5 times, so together they stand for all 600. In poor health, 70 per cent were visited. Each of these 280 counts 1 / 0.7 = 1.43 times, and they stand for all 400. The weighted average of the visited is 17 per cent, as in the world with visits for everyone. The others have weights of 1.25 and 3.33 and arrive at 26 per cent.
:::

:::formal If the exposure changes over time (optional, 1 minute)
Health after the first visits is a result of these visits and a reason for the next ones. [Ordinary regression then fails: with health in the model, a part of the effect disappears, and without it, health confounds the later visits.]{C23} [For such cases, James Robins extended standardisation in 1986.]{C25} The follow-up topics lead there.
:::

## Back to the council {#summary}

The councillor compared a group mostly in poor health with one mostly in good health. Stopping the visits concerns the 400 people who have them now: 12 points, or 48 more admissions a year, if health is the only confounder. Visits for the 600 others would prevent 42 more (7 points). A methods section could say:

"We estimated the risk of admission within a year with and without visits, for the people who are visited now and for the others. A logistic model contained visits, health and their product. We predicted both risks for each person and averaged them within the two groups. The 95 per cent intervals come from 1,000 bootstrap samples, each with all steps. In a second analysis, we used inverse probability weighting."

Five questions for your own study:

1. Which two worlds do you compare, and for whom? [It helps to describe the trial that you would run]{C27}, and [the guideline TARGET says how to report it.]{C49}
2. Which confounders are in the model, and which are missing?
3. Are there people with and without the exposure at every level?
4. Do you report both risks, and which measure do you form?
5. Do the intervals repeat all steps, and what does a second method say?
