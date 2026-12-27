## Question

Does the outcome of a person, town or hospital change when its own exposure changes?

## You need

Several rows for each unit (years of a town, children of a family): the outcome, the exposure, and confounders that change within units. [Units whose exposure never changes add nothing if only units have fixed effects.]{C6}

## You get

One slope: the change in the outcome when the exposure is 1 higher, [compared within units]{C1}.

## Another method

[Constant characteristics, such as sex, get no estimate]{C17}: [the within-between model has one slope within and one between units.]{C23} [Random effects with one slope need both to be equal]{C16}, as in a trial. [If policies start at different times and their effects change over the years]{C12}: newer methods for difference in differences.

## Formula

$$y_{it} = \alpha_i + \gamma_t + \beta x_{it} + \delta z_{it} + u_{it}$$

$y_{it}$ is the outcome of unit $i$ in year $t$, $x_{it}$ its exposure with the slope $\beta$, $z_{it}$ a changing confounder with the slope $\delta$, and $u_{it}$ the rest. [The intercept $\alpha_i$ takes out everything about the unit that stays the same, measured or not]{C2}, as long as its influence stays the same. [The intercept $\gamma_t$ takes out what changes in all units in the same way.]{C11} [In a model without year effects, subtracting the mean of each unit from all variables gives the same slope.]{C3}

## In R

```r
# dt: a data.table (setDT(dt) makes one), one row per unit and year, nothing
# missing. Columns: unit, year, outcome, exposure, confounder
library(data.table); library(fixest)
f <- outcome ~ exposure + confounder | unit + year  # after the bar: effects
model <- feols(f, data = dt, cluster = ~unit)  # years of a unit belong together
model
# Typical change: spread of the exposure without both sets of effects. For an
# exposure of 0 and 1, take the whole step: typical <- 1
typical <- sd(resid(feols(exposure ~ 1 | unit + year, data = dt)))
slope <- coef(model)[["exposure"]]
slope * typical
confint(model)["exposure", ] * typical
# Fewer than about 50 units, or a few that dominate: jackknife. Leave out one
# unit after the other. The scatter of the slopes gives another standard error.
# Trust neither if a policy starts in very few units, or in nearly all at once
units <- unique(dt$unit)
slopes <- sapply(units, function(u) {
  coef(feols(f, data = dt[unit != u], notes = FALSE))[["exposure"]]
})
n <- length(units)
jackknife <- sqrt((n - 1) / n * sum((slopes - slope)^2))
(slope + c(-1, 1) * qt(0.975, n - 1) * jackknife) * typical
```

## Reading the result

Compare a unit with itself: "in years with more cycle lanes than usual, a town has fewer injured cyclists than usual, after taking out what changed in all towns". [Describe a change that is typical within units]{C13}, and for a yes/no exposure the whole step. The slope is an effect only if [nothing else that matters changes along with the exposure, past outcomes do not influence it, and past exposure does not act on later outcomes]{C4}. Effects for years also need [units that would otherwise all have changed in the same way (common trends)]{C32}. [A simple regression mixes the comparisons between and within units]{C5}, so its slope can have the other sign.

## Typical mistakes

- Trusting fixed effects with everything. [Confounders stay if they, or their influence, change over time]{C7 C10}, and [so does reverse causality]{C8}.
- Adjusting for what follows from the exposure. [This takes away a part of the effect.]{C54}
- [Treating the years of a unit as independent.]{C14} Cluster by unit. [With few units (limits of 20 to 50 are common), or a few that dominate, add a jackknife.]{C15 C55}
- Choosing with the Hausman test. [It only compares the slopes within and between units.]{C19}

## In a paper

We regressed the outcome on the exposure, with one set of intercepts for units and one for years (two-way fixed effects), adjusted for confounders that change over time. Standard errors are clustered by unit. We report the difference, with its 95 per cent confidence interval, for one standard deviation of the exposure after both sets of fixed effects were taken out [yes/no exposure: for the whole step].

## References

S4 S5 S6 S14
