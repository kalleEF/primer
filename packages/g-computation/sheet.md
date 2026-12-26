## Question

What would the average outcome be if everyone were exposed, and what if nobody were?

## You need

One row per person with the outcome, the exposure and all confounders, and a model of the outcome. [At every level of the confounders, there have to be people with and without the exposure.]{C17}

## You get

The average outcome or risk in both worlds, [for everyone (ATE), for the exposed (ATT) or for the unexposed (ATU)]{C4}, and from both a difference, a ratio or an odds ratio.

## Another method

[Inverse probability weighting models who is exposed. A large difference between both results is a warning.]{C21} [Doubly robust methods combine the two models and need only one of them to be right.]{C22} [Ordinary regression fails if confounders change over time and depend on earlier exposure]{C23}, and so do these four steps. Such data need the g-formula for exposures that change over time.

## Formula

$$\hat{E}[Y^{a}] = \frac{1}{n}\sum_{i=1}^{n} \hat{m}(a, L_i)$$

$\hat{E}[Y^{a}]$ is the average outcome if all have the exposure $a$. $\hat{m}(a, L_i)$ is the prediction of the model for person $i$, with the exposure set to $a$ and the person's own confounders $L_i$. The effect compares $a = 1$ with $a = 0$. For the effect in the exposed, the sum runs over the exposed people only, and $n$ is their number.

## In R

```r
# dt: data.table, nothing missing. Exposure and outcome are 0 or 1. An outcome
# in numbers needs gaussian in place of binomial (no ratio if it can be below 0)
# 1. Model with all confounders (here age, sex), plausible curves and products
model <- glm(outcome ~ exposure * age + I(age^2) + sex, binomial, data = dt)
# 2. Two copies of the data: everybody exposed, nobody exposed
all_exposed <- copy(dt)[, exposure := 1]
none_exposed <- copy(dt)[, exposure := 0]
# 3. Each person's risk in both worlds
dt[, risk_1 := predict(model, all_exposed, type = "response")]
dt[, risk_0 := predict(model, none_exposed, type = "response")]
# 4. Average and compare. For the exposed only: dt[exposure == 1, .(...)]
effect <- dt[, .(risk_1 = mean(risk_1), risk_0 = mean(risk_0))]
effect[, `:=`(difference = risk_1 - risk_0, ratio = risk_1 / risk_0)]
effect[]
# Interval: 1,000 samples, all steps (loop: script for own data, practice), or
# avg_comparisons(model, variables = "exposure"), marginaleffects (delta method)
```

## Reading the result

Name both averages and the people they stand for. [The difference counts the cases that are due to the exposure, the ratio says how many times higher the risk is.]{C48} [It is an effect only if no confounder is missing, the exposure is well defined and the model is right.]{C16} In a logistic model without products, exp(coefficient) is the odds ratio among similar people (conditional). [The one from the two averages (marginal) lies closer to 1]{C14}, also without confounding. With a product, as above, the coefficient belongs to people whose confounder is 0.

## Typical mistakes

- Predicting for the average person. [This describes one stratum, and the mean of all predictions describes the population.]{C15}
- Averaging log odds. `predict()` returns risks only with `type = "response"`.
- Trusting numbers for combinations in which nobody was exposed. [The model extrapolates there.]{C18}
- Adjusting for something that the exposure itself has changed.
- Repeating only the last step in the bootstrap. [The complete procedure belongs in each sample.]{C20}

## In a paper

By g-computation, we estimated the risk of the outcome with and without the exposure, their difference and their ratio. A logistic model contained the exposure, sex, age, age squared, and the product of exposure and age. We assume that sex and age cover all confounding. We predicted both risks for each person and averaged them over all participants. The 95 per cent confidence intervals come from 1,000 bootstrap samples, each repeating all steps. In a second analysis, we used inverse probability weighting.

## References

S1 S2 S7
