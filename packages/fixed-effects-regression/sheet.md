## Question

Does the outcome of a person, town or hospital change when its own exposure changes?

## You need

Several years for each unit, with the outcome, the exposure and the confounders that change over time. [Units whose exposure never changes add nothing if only units have fixed effects.]{C6}

## You get

One slope: the change in the outcome that goes along with one unit more of the exposure, [compared within units]{C1}.

## Another method

[For something that never changes, such as sex, fixed effects give no estimate.]{C17} [The within-between model gives one slope within and one between units.]{C23} [If a policy starts at different times and its effect changes over the years, the two-way estimate is biased.]{C12} Then you need newer methods for difference in differences.

## Formula

$$y_{it} = \alpha_i + \gamma_t + \beta x_{it} + u_{it}$$

$y_{it}$ is the outcome of unit $i$ in year $t$, $x_{it}$ its exposure, $\beta$ the slope and $u_{it}$ the rest. [The intercept $\alpha_i$ takes out everything about the unit that stays the same, measured or not.]{C2} [The intercept $\gamma_t$ takes out what changes in all units in the same way.]{C11} [Without $\gamma_t$, subtracting the mean of each unit from $y$ and $x$ gives the same slope.]{C3}

## In R

```r
# dt: one row per unit and year, with unit, year, outcome, exposure, confounder
library(fixest)
model <- feols(outcome ~ exposure + confounder | unit + year, data = dt,
  cluster = ~unit)
model
confint(model)
# What is left of the exposure after both sets of fixed effects are taken out
left <- resid(feols(exposure ~ 1 | unit + year, data = dt))
# Change in the outcome for a typical change of the exposure
typical <- coef(model)[["exposure"]] * sd(left)
typical
```

## Reading the result

Compare a unit with itself: "in years with more lanes than usual, a town has fewer injured cyclists than usual". [Describe a change that is typical within units. One standard deviation of all values can lie far beyond it.]{C13} The slope is an effect only if [nothing else that matters changes along with the exposure, and past outcomes do not influence it]{C4}. A model with years also needs [units that would otherwise all have changed in the same way]{C32}.

## Typical mistakes

- Trusting fixed effects with everything. [Confounders that change over time stay]{C7}, and [so does reverse causality]{C8}.
- Adjusting for what follows from the exposure. [This takes away a part of the effect.]{C54}
- [Treating the years of a unit as independent.]{C14} Cluster the standard errors by unit, and [be careful with few units]{C15}.
- Writing only "fixed effects". Name the sets, such as towns and years.

## In a paper

We regressed the outcome on the exposure, with one set of intercepts for units and one for years (two-way fixed effects), adjusted for confounders that change over time. The standard errors are clustered by unit. We report the difference for one standard deviation of the exposure after both sets of fixed effects were taken out.

## References

S4 S5 S6 S14
