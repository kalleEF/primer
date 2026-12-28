## Do cycle lanes hurt cyclists? {#question}

A region has data from three towns over three years (invented numbers): protected cycle lanes in km, and injured cyclists, both per 10,000 residents.

| Town | Lanes, years 1 to 3 | Injured, years 1 to 3 | Mean lanes | Mean injured |
| :-- | :-- | :-- | --: | --: |
| A | 1, 1, 1 | 8, 8, 8 | 1 | 8 |
| B | 3, 4, 5 | 14, 12, 10 | 4 | 12 |
| C | 5, 7, 9 | 20, 16, 12 | 7 | 16 |

A regression line through all nine points rises: 0.81 more injured cyclists for each further kilometre. Should the region stop building? Note what you would tell the council.

## Why compare a town with itself? {#motivation}

Does a higher tax on alcohol save lives on the roads? Does losing a job make people ill? Do cycle lanes protect cyclists? For many questions of this kind, nobody can run a trial, and we have to learn from places and people as they are. They differ in so many ways at once that a simple comparison is hard to read. A state with a high tax on alcohol may also have other roads, other laws and other habits than a state with a low one.

One way out is to measure these differences and put them into a model, as the primer on [g-computation](primer:g-computation) shows. This can work for every confounder that somebody has recorded. The habits of a town or the character of a person are rarely among them.

If the same units are observed several times, there is another way: compare each of them with itself. Whatever influences a town in the same way every year cannot explain why its numbers change from one year to the next. Fixed effects regression builds on this idea. [It removes the influence of everything that stays the same, whether anybody has measured it or not.]{C2} There are many such data: [most US studies in a review on alcohol taxes and crashes followed the same states over the years, with fixed or with random effects]{C40}, and [researchers from Finland followed the same people to study unemployment and health.]{C24}

The method has its price. It says nothing about differences that never change, and it does not help if something else changes at the same time. With the three towns, you will now calculate the estimate yourself. Then you can say which confounders it removes in a study and which remain, and when random effects are the better choice.

## Two comparisons in one table {#two-comparisons}

:::skip
Skip this section if you can say how a comparison between units and one within units can have opposite signs, and which of the two fixed effects use.
:::

Back to the three towns. Their table answers two questions.

- **Between towns:** do towns with more lanes have more injured cyclists? From A to C, the mean of the lanes rises by 6 and the mean of the injured by 8. The slope is 8 / 6 = 1.33.
- **Within towns:** does a town have more injured cyclists in years in which it has more lanes? In B and C, the number falls by 2 for each new kilometre.

![Two panels. Left, the nine observations: town C has the most lanes and the most injured cyclists, town A the fewest of both, and inside B and C the line falls. A dashed line through all points rises by 0.81 per kilometre. Right, the deviations from the mean of each town: all points lie on one falling line with a slope of −2.](figures/within.svg)

Many people cycle in town C, which can explain its many lanes and its many injuries at once. A comparison between towns mixes the lanes with everything else in which towns differ. A comparison within a town holds this constant if it stays the same over the years.

[Fixed effects regression uses only the comparison within units.]{C1} A unit can be a town, a person or a hospital with several years, or a family with several children.

## The within estimate, step by step {#within}

:::skip
Skip this section if you can calculate a slope from three towns with three years each after subtracting the mean of each town.
:::

How do we get the comparison within towns out of the table? Three steps are enough:

1. Calculate the mean of each town, for the lanes and for the injured.
2. Subtract it from the values of this town.
3. Put a regression line through the deviations.

:::example The three towns
| Town, year | Lanes minus mean | Injured minus mean | Product | Square of lanes |
| :-- | :-- | :-- | --: | --: |
| B, 1 | 3 − 4 = −1 | 14 − 12 = 2 | −2 | 1 |
| B, 3 | 5 − 4 = 1 | 10 − 12 = −2 | −2 | 1 |
| C, 1 | 5 − 7 = −2 | 20 − 16 = 4 | −8 | 4 |
| C, 3 | 9 − 7 = 2 | 12 − 16 = −4 | −8 | 4 |
| Sum | | | −20 | 10 |

All other deviations are 0. The slope is the sum of the products divided by the sum of the squares: −20 / 10 = −2.
:::

In words: with one kilometre more than its average, a town has 2 injured cyclists fewer than its average.

:::check
Town D has 10 km of lanes in all three years, and 25, 19 and 22 injured cyclists. How does the estimate change when you add D?

+++

It stays at −2. The lanes of D never change, so its deviations are 0, and it adds 0 to both sums. [With fixed effects for units alone, units whose exposure stays the same contribute nothing.]{C6}
:::

## The model {#model}

:::skip
Skip this section if you can write down the model with an intercept for each unit, and name three ways to the same slope.
:::

Articles write the same idea as a regression model. This form is worth knowing, because it shows what the method takes out:

$$y_{it} = \alpha_i + \beta x_{it} + u_{it}$$

Here, $y_{it}$ is the outcome of unit $i$ in year $t$ and $x_{it}$ its exposure. The fixed effect $\alpha_i$ is an intercept for each unit. It contains everything about the unit that stays the same, measured or not. $\beta$ is the slope that all units share, and $u_{it}$ is the rest.

[Subtracting the means (the within estimator), adding an indicator variable for each unit (dummy variable regression), and calling a command for fixed effects, such as feols() in R, give the same $\beta$.]{C3}

:::formal Why subtracting the means works (optional, 3 minutes)
Average the model over the years of one unit. A bar marks a mean:

$$\bar y_i = \alpha_i + \beta \bar x_i + \bar u_i$$

$\alpha_i$ is its own mean, because it is the same in each year. Now subtract this equation from the model:

$$y_{it} - \bar y_i = \beta (x_{it} - \bar x_i) + (u_{it} - \bar u_i)$$

$\alpha_i$ has gone, and with it everything that is constant about the unit. Least squares on what is left gives

$$\hat\beta = \frac{\sum_{it} (x_{it} - \bar x_i)(y_{it} - \bar y_i)}{\sum_{it} (x_{it} - \bar x_i)^2}$$

This is the calculation from the example. A unit with large deviations in its exposure has more weight in both sums.
:::

## Why the simple regression rises {#pooled}

:::skip
Skip this section if you can explain the slope of a simple regression as a weighted average of two comparisons.
:::

One puzzle is left from the beginning: the line through all nine points rises, although the numbers fall in both towns that build. The simple regression, often called pooled, uses both comparisons at once, and [its slope is their weighted average.]{C5} The weights follow from where the exposure varies. The squared deviations of the lanes from their overall mean, 4 km, add up to 64. The differences between towns make up 3 years × (9 + 0 + 9) = 54, and the changes within them 10:

$$\tfrac{54}{64} \times 1.33 + \tfrac{10}{64} \times (-2) = 0.81$$

So the simple regression mainly shows how the towns differ.

## What goes, what stays {#removed}

:::skip
Skip this section if you can name four problems that fixed effects for units leave in the estimate, and say which variables belong into the model.
:::

Does the comparison within towns solve the problem of confounding? For a part of it, yes. Fixed effects remove a confounder if both it and its influence stay the same.

| In our region | Does a fixed effect for each town remove it? |
| :-- | :-- |
| Hills, or a habit of cycling that stays the same | [Yes, also if nobody has measured it.]{C2} |
| Hills that matter less since e-bikes have spread | [No. The hills are constant, their influence is not.]{C10} |
| A lower speed limit, introduced in the years of building | [No. It changes within the town, along with the lanes.]{C7} |
| Lanes that are built because many cyclists were injured the year before | [No. The outcome influences the exposure (reverse causality).]{C8} |
| Lengths of lanes that are recorded inaccurately | [No. Random errors usually weigh more heavily than in the simple regression.]{C9} |

The estimate is an effect of the lanes only under strict exogeneity: [nothing else that matters for the outcome changes in step with the exposure, past outcomes do not influence the exposure, and past exposure does not act on later outcomes.]{C4} [In long studies, fewer things stay constant.]{C10}

[Put into the model what changes along with the exposure and influences the outcome. Leave out what follows from the exposure: it carries a part of the effect.]{C54}

:::check
A study follows people for five years, with a fixed effect for each, and asks whether depressive symptoms increase when income falls. Which of these are removed: poverty in childhood, genetic risk, an accident during the study?

+++

Childhood poverty and genetic risk, if their influence on the symptoms stays the same. An accident in one of the years can lower income and mood together. It stays a confounder and belongs in the model.
:::

## Years that hit every town {#years}

:::skip
Skip this section if you know what fixed effects for years take out, what common trends are, and which limits remain with both sets.
:::

Some changes reach all towns at the same time, such as a hot summer, a new law or a fashion. Suppose e-bikes spread, and every town has 3 more injured cyclists per 10,000 with each year. The deviations of the injured are −1 and 1 in B, 1 and −1 in C. The products add up to 2 − 4 = −2, and the estimate is −2 / 10 = −0.2, although the lanes work as before. Lanes and e-bikes grow over the same years, so the lanes get the blame.

A second set of fixed effects solves this, one for each year:

$$y_{it} = \alpha_i + \gamma_t + \beta x_{it} + u_{it}$$

[The year effect $\gamma_t$ takes out what changes in all units in the same way.]{C11} In a complete table, you also subtract the mean of each year. With both sets, called two-way fixed effects, the estimate is −2 again. Now town A is useful: it builds nothing and shows what a year does without new lanes. [This works if, without new lanes, all towns would have changed in the same way (common or parallel trends), and if the effect of a kilometre stays the same over the years.]{C32}

:::formal The calculation with both sets (optional, 2 minutes)
With the e-bikes, and without the means of the towns, the injured are −3, 0, 3 in A, −1, 0, 1 in B, and 1, 0, −1 in C. The means of the three years are −1, 0 and 1. Subtract them as well, and do the same with the lanes:

| Town | Lanes, what is left | Injured, what is left | Products | Squares of lanes |
| :-- | :-- | :-- | --: | --: |
| A | 1, 0, −1 | −2, 0, 2 | −4 | 2 |
| B | 0, 0, 0 | 0, 0, 0 | 0 | 0 |
| C | −1, 0, 1 | 2, 0, −2 | −4 | 2 |
| Sum | | | −8 | 4 |

The slope is −8 / 4 = −2. Town A, which builds nothing, now counts as much as C. Nothing is left in B, because B builds as much as the average town.
:::

In the simplest case, a policy starts in one of two groups between two periods. [Two-way fixed effects then give the difference in differences: the change in this group minus the change in the other.]{C22}

Three limits remain:

- A lower speed limit only in the towns that build stays in the estimate.
- [If a policy starts in different years and its effect grows with time, units that started earlier also serve as a comparison, and the estimate can mislead.]{C12}
- [If units get different amounts, such as 1 or 2 km a year, common trends are not enough: towns that build more may also gain more from each kilometre.]{C46}

## Reading the coefficient {#reading}

:::skip
Skip this section if you can choose a typical change of the exposure, and say why standard errors are clustered by unit and when a jackknife is needed.
:::

The result is a single number, −2 in our three towns. Three questions show what it says, and for whom.

**Who changes?** With town effects, the result describes units whose exposure changes: B, and above all C. The slope rests on the squared deviations of the lanes, and C holds 8 of their sum of 10. Whether A would benefit in the same way is an assumption. With year effects as well, A counts too.

**How large is a realistic change?** The standard deviation of the lanes is 2.8 km over all nine values, 1.1 km for the deviations from the town means, and 0.7 km if the means of the years are taken out as well. [A change by one overall standard deviation often lies far beyond what units go through. Describe the effect for a change that is typical after the fixed effects of your model are taken out.]{C13}

**How certain is it?** The less the exposure changes within units, the wider the interval. Years of a unit resemble each other. [Ordinary standard errors ignore this and can be far too small. Standard errors that are clustered by unit treat all years of a town as one block.]{C14} [They need many units, and none that dominates. Authors name limits between 20 and 50, and newer work trusts no fixed number.]{C15} [With few or unequal units, leave out one after the other and estimate again each time. The scatter of these slopes gives a standard error that is usually more reliable (jackknife). Its interval still misses the truth too often if a policy starts in very few units, such as 2 of 16 regions.]{C55} [With effects for years, the same holds if the policy starts in nearly all of them at the same time, such as 14 of 16.]{C57} In both cases, the result rests on two regions.

:::check
"In a model with fixed effects for 300 people and for years, one more hour of sleep per night goes along with 0.4 fewer symptoms (95% CI 0.1 to 0.7)." The standard deviation of sleep is 1.2 hours overall and 0.5 after the fixed effects are taken out. What does the study compare, and which change would you describe?

+++

It compares people with themselves, in years with more and with less sleep than usual, after taking out what changed for everyone. A typical change, half an hour, goes along with 0.5 × 0.4 = 0.2 fewer symptoms (0.05 to 0.35).
:::

## Fixed, random, or both? {#choose}

:::skip
Skip this section if you can say when fixed effects, random effects and the within-between model fit, which slopes each reports, and what the Hausman test examines.
:::

In articles with repeated measurements, you will also meet a second family of models. A random effects model gives each unit its own intercept as well. [It treats these intercepts as random draws from one distribution.]{C47} If they have nothing to do with the exposure, the comparison between units may count too. The interval becomes narrower, and constant characteristics fit into the model.

In our three towns, the slope is 1.33 between the towns and −2 within them, and the simple regression weights both by the variation of the lanes: 0.81. A random effects model with one slope averages them as well, but [the more certain comparison counts more.]{C47} Within the towns, nothing scatters. With the slope of −2 that all towns share, their lines begin at 10, 20 and 30 injured cyclists for 0 km of lanes. The model takes these differences for chance, so for it, a comparison between three towns is uncertain and counts for almost nothing here. Random effects would also give −2. In real data, both comparisons scatter, and the slope lies somewhere between them.

| Model | Uses | When it fits |
| :-- | :-- | :-- |
| Fixed effects | the comparison within units | You ask about changes, and units differ in ways that nobody measured. |
| Random effects, one slope | both comparisons, averaged | [The slopes within and between units agree]{C16}, as when chance decides about the exposure. |
| Within-between model | both, with a slope for each | You also ask how units differ, or about something constant. |

[Effects of characteristics that never change, such as the distance to the sea, cannot be estimated with fixed effects for units.]{C17} The third model can. [It is a random effects model with two variables, the deviation from the mean of each unit and this mean:]{C23}

$$y_{it} = \mu + \beta_W\,(x_{it} - \bar x_i) + \beta_B\,\bar x_i + \alpha_i + u_{it}$$

$\mu$ is the intercept that all units share, and $\alpha_i$ is now the deviation of a unit from the line between the units, a random draw. For the towns, $\beta_W$ is −2 and $\beta_B$ is 1.33. [In a linear model, its within slope equals the one from fixed effects, if all variables that change are split in this way.]{C18} Its slope between units stays open to confounding.

[The Hausman test, which is often used to choose a model, examines whether the slopes within and between units differ. It cannot make this choice]{C19}, which depends on your question.

:::check
Which model fits? (1) Chance gives each of 300 patients one of two diets, and their weight is measured every month. (2) Does mood improve in years with more sleep? (3) Do women and men differ in blood pressure, and does it change when somebody moves to a cooler region?

+++

1. Random effects: the diet never changes within a patient, and chance has made the patients comparable.
2. Fixed effects are enough, because only changes within people matter.
3. The within-between model: the recorded sex is the same in all years of a person, and the place changes with the move.
:::

:::formal A dispute and a confusing name (optional, 2 minutes)
**Which model should be the default?** [Collischon and Eberl prefer fixed effects in most cases: models that also compare units with each other need a stronger assumption about unmeasured characteristics.]{C48} [Bell and colleagues recommend the within-between model as a start, because it contains the other models as special cases.]{C49} For the slope within units, this makes no difference: [it is the same in both, if the model is linear.]{C18}

**The name** has several meanings. [In a fixed-effect meta-analysis, all studies are assumed to share one effect.]{C21} [In multilevel models, a fixed effect often is a slope that is the same for all groups. The statistician Andrew Gelman counted five definitions that contradict each other.]{C20} Write "with a separate intercept for each town" once, and nobody has to guess.
:::

## Back to the lanes {#lanes}

What do you tell the council? The 0.81 mostly shows that towns with many cyclists have both more lanes and more injuries. Within the towns that built, each further kilometre went along with 2 fewer injured cyclists. Whether this is an effect depends on what else changed, so ask about speed limits, campaigns, and what made the towns build. A study needs dozens of towns.

For a methods section: "We regressed injured cyclists on kilometres of protected lanes, both per 10,000 residents, with one set of intercepts for towns and one for years (two-way fixed effects) and standard errors clustered by town. We report the difference for one standard deviation of the lanes after both sets were taken out."
