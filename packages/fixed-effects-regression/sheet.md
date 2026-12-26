## Question

Does the outcome of a person, town or hospital change when its own exposure changes?

## You need

Several rows for each unit (years of a town, children of a family), with the outcome, the exposure and the confounders that change within units. [Units whose exposure never changes add nothing if only units have fixed effects.]{C6}

## You get

One slope: the change in the outcome when the exposure is higher by 1, [compared within units]{C1}.

## Another method

[Constant characteristics, such as sex, get no estimate]{C17}: [the within-between model gives one slope within and one between units.]{C23} [Random effects with one slope need both to be equal]{C16}, as in a randomised trial. [If policies start at different times and their effects change over the years, the model below is biased]{C12}: use newer methods for difference in differences.

## Formula

$$y_{it} = \alpha_i + \gamma_t + \beta x_{it} + u_{it}$$

$y_{it}$ is the outcome of unit $i$ in year $t$, $x_{it}$ its exposure, $\beta$ the slope and $u_{it}$ the rest. [The intercept $\alpha_i$ takes out everything about the unit that stays the same, measured or not]{C2}, as long as its influence stays the same. [The intercept $\gamma_t$ takes out what changes in all units in the same way.]{C11} [Without $\gamma_t$, subtracting the mean of each unit from $y$ and $x$ gives the same slope.]{C3}

## In R

```r
# dt: data.table, nothing missing, one row per unit and year, with the columns
# unit, year, outcome, exposure, confounder
library(fixest)
# Fixed effects stand after the bar. cluster: years of a unit belong together
model <- feols(outcome ~ exposure + confounder | unit + year, data = dt,
  cluster = ~unit)
model
# Typical change: spread of the exposure without both sets of fixed effects. For
# an exposure of 0 and 1, take the whole step: typical <- 1
typical <- sd(resid(feols(exposure ~ 1 | unit + year, data = dt)))
# Change in the outcome for the typical change, with its interval
coef(model)[["exposure"]] * typical
confint(model)["exposure", ] * typical
# Jackknife for few units: loop in the script for own data (practice)
```

## Reading the result

Compare a unit with itself: "in years with more cycle lanes than usual, a town has fewer injured cyclists than usual, after taking out what changed in all towns". [Describe a change that is typical within units]{C13}, and for a yes/no exposure the whole step. The slope is an effect only if [nothing else that matters changes along with the exposure, past outcomes do not influence it, and past exposure does not act on later outcomes]{C4}. Effects for years also need [units that would otherwise all have changed in the same way (common trends)]{C32}. [A simple regression mixes the comparisons between and within units]{C5}, so its slope can have the other sign.

## Typical mistakes

- Trusting fixed effects with everything. [Confounders stay if they, or their influence, change over time]{C7 C10}, and [so does reverse causality]{C8}.
- Adjusting for what follows from the exposure. [This takes away a part of the effect.]{C54}
- [Treating the years of a unit as independent.]{C14} Cluster the standard errors by unit, and [with few units, or a few that dominate, add a jackknife]{C15 C55}.
- Choosing with the Hausman test. [It only compares the slopes within and between units.]{C19}

## In a paper

We regressed the outcome on the exposure, with one set of intercepts for units and one for years (two-way fixed effects), adjusted for confounders that change over time. Standard errors are clustered by unit. We report the difference, with its 95 per cent confidence interval, for one standard deviation of the exposure after both sets of fixed effects were taken out.

## References

S4 S5 S6 S14
