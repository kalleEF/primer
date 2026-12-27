How many deaths would be prevented if everyone followed advice on healthy food? And what does an authority ask of trials that adjust for covariates? Both answers compare two worlds with the same people. The first comes from cohorts, the second from official advice. The second part is optional.

## Dietary goals and deaths {#diet}

[The American Heart Association set eight dietary goals for 2020. Chiu and colleagues studied the six about foods: plenty of fruit and vegetables, whole grains, fish, and nuts, seeds and legumes, few sugar-sweetened drinks, and little processed meat. The goals on salt and saturated fat were left out.]{C31} How many deaths would these six prevent? [The authors used three US cohorts: the Health Professionals Follow-up Study (HPFS, men), the Nurses' Health Study (NHS) and the Nurses' Health Study II (NHS II, younger women). Nobody had diabetes, cardiovascular disease or cancer at the start.]{C30}

[In one world, everyone reaches the six goals for 20 years. In the other, everyone eats as usual]{C31}, so some of the goals are reached there as well.

| [Risk of death within 20 years]{C32} | Usual diet | Six goals | Difference in points (95% interval) | Ratio |
| :-- | --: | --: | --: | --: |
| [Men (HPFS), 32,685 people, aged 57 on average]{C30} | 25.8% | 21.9% | −3.9 (−4.9 to −3.2) | 0.85 |
| [Women (NHS), 60,635 people, aged 52]{C30} | 12.6% | 10.0% | −2.6 (−3.1 to −1.8) | 0.79 |
| [Women (NHS II), 72,091 people, aged 40]{C30} | 2.5% | 2.1% | −0.35 (−0.56 to −0.09) | 0.86 |

The article calculated the last two columns with unrounded risks.

:::check
How many deaths would the goals prevent among 1,000 men? The ratio is nearly the same in the younger women. Is the benefit the same as well?
+++
258 − 219 = 39 deaths fewer among 1,000 men, if the result is an effect. Among 1,000 younger women, there are 3 or 4 fewer: a similar ratio, applied to a much smaller risk. A report that gives only the ratio hides this. With both risks, the reader sees the two answers. Both hold for health professionals, whose risks may differ from those of other people.
:::

**Where are the four steps?** Over 20 years, diet, weight and illness influence each other. [So the authors used the parametric g-formula for exposures that change over time:]{C31}

1. **Model:** one for death, and one for each confounder that changes.
2. **Copy:** the diet is set to the goals, or left as usual.
3. **Predict:** a simulation of 20 years takes the place of one prediction.
4. **Average and compare:** two risks, their difference and their ratio.

## Is it an effect? {#effect}

[The authors name their assumptions: no unmeasured confounding, no bias through people who drop out, no measurement error, and correct models.]{C35} Two of them can be probed:

- **Models.** [With the usual diet, the models give 25.8, 12.6 and 2.5 per cent. In the cohorts, 24.9, 11.8 and 2.3 per cent had died. The authors see no sign of a grossly wrong model.]{C33} Still, the gaps are 0.9, 0.8 and 0.2 points. They do not carry over to the effects one to one, because the same models predict both worlds. For the younger women, however, the gap of 0.2 points is more than half as large as the effect of 0.35. This effect needs most care.
- **Unmeasured confounding.** [Diet should not influence deaths from injuries and poisoning. For these deaths, the differences were close to zero. The authors call this reassuring and no proof.]{C35} Such a check can raise an alarm. It cannot show that nothing is missing.

:::check
[Nobody in the cohorts reached the goals throughout the 20 years.]{C34} Which condition does this touch? Where do the numbers for this world come from?
+++
Positivity. Nobody has lived in the world with these goals for 20 years. The models put it together from shorter periods and from people who reached some of the goals. The result is right if the pieces fit together in this way. [In each period, close to half of the people would have had to change their diet to stay on the goals.]{C34} The further a world lies from the observed one, the more rests on the models.
:::

:::check
A newspaper writes: "Healthy eating saves 39 in 1,000 lives." Write one or two sentences that the study supports.
+++
For example: "If 1,000 healthy men in health professions, aged 57 on average, had kept to six dietary goals in place of their usual diet, an estimated 39 fewer of them (32 to 49) would have died within 20 years. This assumes that diet was measured well, the models are right, no important confounder is missing and the people who dropped out do not distort the result." The two sentences name the people, the two worlds, the period, the interval and the four assumptions.
:::

## Optional, 5 minutes: what an authority asks of trials {#trial}

[In a randomised trial, chance prevents confounding. Covariates that predict the outcome serve another purpose there: they make the estimate more precise.]{C37} [The guidance of the FDA from May 2023 describes g-computation for such trials, with the steps of the explainer. Sponsors should state in advance whether they estimate the effect for the whole trial population or among similar patients.]{C36}

Why does this choice matter? [The guidance explains it with the invented drug from the explainer. With the biomarker, 80.0 against 33.3 per cent have success, without it 25.0 against 4.0 per cent.]{C13} If half of the patients have the biomarker, the difference for everyone is 33.8 points.

:::check
Suppose that only one patient in five of a hospital has the biomarker. Which rates of success do you expect with and without the drug, and which difference?
+++
With the drug, 0.2 × 80.0 + 0.8 × 25.0 = 36.0 per cent. Without it, 0.2 × 33.3 + 0.8 × 4.0 = 9.9 per cent. The difference is 26.1 points.

This assumes the same rates in each group as in the example. The average is lower than 33.8, because fewer patients belong to the group with the large difference. An average belongs to the people over whom it was taken, so a new population needs a new average, with its own shares.
:::

## What carries each result {#compare}

| | Dietary goals | Randomised trials |
| :-- | :-- | :-- |
| Confounding | adjusted for what was measured | prevented by randomisation |
| Positivity | nobody kept to the six goals for 20 years | given by the design |
| Defined exposure | many diets reach the same goals | fixed by the protocol |
| A wrong model | biases the result | [should do little harm: the FDA asks for methods that need hardly more assumptions than a comparison without covariates]{C38} |
