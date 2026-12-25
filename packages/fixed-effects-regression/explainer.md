## Do cycle lanes hurt cyclists? {#question}

A region has data from three towns over three years: protected cycle lanes in km, and injured cyclists, both per 10,000 residents.

| Town | Lanes, years 1 to 3 | Injured, years 1 to 3 | Mean lanes | Mean injured |
| :-- | :-- | :-- | --: | --: |
| A | 1, 1, 1 | 8, 8, 8 | 1 | 8 |
| B | 3, 4, 5 | 14, 12, 10 | 4 | 12 |
| C | 5, 7, 9 | 20, 16, 12 | 7 | 16 |

A regression line through all nine points rises: 0.81 more injured cyclists for each further kilometre. Should the region stop building? Note what you would tell the council, and look at the table once more.

## Two comparisons in one table {#two-comparisons}

The table can answer two different questions.

- **Between towns:** do towns with more lanes have more injured cyclists? From A to C, the mean of the lanes rises by 6 and the mean of the injured by 8. The slope is 8 / 6 = 1.33.
- **Within towns:** does a town have more injured cyclists in years in which it has more lanes? In B and C, the number falls by 2 for each new kilometre.

![Two panels. Left, the nine observations: town C has the most lanes and the most injured cyclists, town A the fewest of both, and inside B and C the line falls. Right, the deviations from the mean of each town: all points lie on one falling line with a slope of −2.](figures/within.svg)

Many people cycle in town C. This can explain its many lanes and its many injuries at once. A comparison between towns mixes the lanes with everything else in which the towns differ. A comparison within a town holds all of that constant, as long as it stays the same over the years.

[Fixed effects regression uses only the comparison within units.]{C1} Here, a unit is a town. In other studies it is a person, a hospital or a country with several years, or a family with several children.

## The within estimate, step by step {#within}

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

In words: in a year in which a town has one kilometre more than its own average, it has 2 injured cyclists fewer than its own average, per 10,000 residents.

:::check
Town D has 10 km of lanes in all three years, and 25, 19 and 22 injured cyclists. How does the estimate change when you add D?

+++

It stays at −2. The lanes of D never change, so its deviations are 0, and it adds 0 to both sums. [Units whose exposure stays the same contribute nothing to this estimate]{C6}, however many there are.
:::

## The model {#model}

$$y_{it} = \alpha_i + \beta x_{it} + u_{it}$$

Here, $y_{it}$ is the outcome of unit $i$ in year $t$ and $x_{it}$ its exposure. The fixed effect $\alpha_i$ is an intercept for each unit. It contains everything about the unit that stays the same, measured or not. $\beta$ is the slope that all units share, and $u_{it}$ is the rest.

[Subtracting the means, adding an indicator variable for each unit to an ordinary regression, and calling a panel command give the same $\beta$.]{C3} The names within estimator and dummy variable regression refer to these routes.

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

The simple regression, often called pooled, uses both comparisons at once. [Its slope is a weighted average of the two.]{C5} The weights follow from where the exposure varies. In our table, the squared deviations of the lanes from their overall mean add up to 64. Of these, 54 come from the differences between the towns and 10 from the changes within them:

$$\tfrac{54}{64} \times 1.33 + \tfrac{10}{64} \times (-2) = 0.81$$

Most of the variation lies between the towns, so the simple regression mainly shows how the towns differ.

## What goes, what stays {#removed}

Fixed effects remove one kind of confounder completely and leave others untouched.

| In our region | Does a fixed effect for each town remove it? |
| :-- | :-- |
| Hills, or a habit of cycling that stays the same | [Yes, also if nobody has measured it.]{C2} |
| A lower speed limit, introduced in the years of building | [No. It changes within the town, along with the lanes.]{C7} |
| Lanes that are built because many cyclists were injured the year before | [No. The outcome influences the exposure (reverse causality).]{C8} |
| Lengths of lanes that are recorded inaccurately | [No. Random errors weigh more heavily than in the simple regression.]{C9} |

So the estimate is an effect of the lanes only under a condition: [nothing else that matters for the outcome changes in step with the exposure, and past outcomes do not influence it.]{C4} The longer a study lasts, the bolder this becomes, because [fewer things stay constant over a long time.]{C10}

:::check
A study follows people for five years. It asks whether depressive symptoms increase when income falls, and uses a fixed effect for each person. Which of these are removed: poverty in childhood, genetic risk, a divorce during the study?

+++

Childhood poverty and genetic risk are removed, because both are the same in every year. One condition applies: their influence on the symptoms has to stay the same as well. A divorce happens in one of the years. It can lower income and mood together, so it stays a confounder and belongs in the model as a variable.
:::

## Years that hit every town {#years}

Suppose e-bikes spread, and every town has 3 more injured cyclists per 10,000 with each year. The within estimate changes from −2 to −0.2, although the lanes work as before. The lanes grow over the years as well, so they get the blame for the e-bikes.

A second set of fixed effects solves this, one for each year:

$$y_{it} = \alpha_i + \gamma_t + \beta x_{it} + u_{it}$$

[The year effect $\gamma_t$ takes out what changes in all units in the same way.]{C11} With both sets, called two-way fixed effects, the estimate for the lanes is −2 again. Now town A is useful: it builds nothing and shows what a year does without new lanes. [This works if, without new lanes, all towns would have changed in the same way (common trends).]{C32}

The simplest case has two groups and two periods, and one group gets a measure in the second period. [Two-way fixed effects then give the difference in differences: the change in this group minus the change in the other.]{C22}

Two limits remain:

- A change that happens only in the towns that build, such as the lower speed limit, stays in the estimate. Common trends do not hold then.
- [Units may start with a measure in different years, and its effect may grow with time. The two-way estimate then also uses units that started earlier as a comparison, and can be misleading.]{C12} Newer methods for this case are a follow-up topic.

## Reading the coefficient {#reading}

Three questions come before the sentence in the report.

**Who changes?** The result describes units whose exposure changes, here B and C. C has 8 of the 10 squared deviations, so it dominates. Whether A would benefit in the same way is an assumption.

**How large is a realistic change?** The standard deviation of the lanes is 2.8 km over all nine values and 1.1 km within the towns, which means for the deviations from the town means. [A change by one overall standard deviation often lies far beyond what units go through, so describe the effect for a typical change within units.]{C13}

**How certain is it?** Years of the same unit resemble each other. [Ordinary standard errors ignore this and can be far too small, also with fixed effects. Standard errors that are clustered by unit treat all years of a town as one block and allow for it.]{C14} [They need many units. With few, and authors name limits between 20 and 50, they are too small as well.]{C15} Our three towns can show the idea, and no more.

:::check
"In a model with fixed effects for 300 people and for years, one more hour of sleep per night goes along with 0.4 fewer symptoms (95% CI 0.1 to 0.7)." The standard deviation of sleep is 1.2 hours overall and 0.5 within people. What does the study compare, and which change would you describe?

+++

It compares people with themselves: years in which somebody sleeps more than usual with years in which the same person sleeps less, after taking out what changed for everyone. Half an hour is a typical change. It goes along with 0.5 × 0.4 = 0.2 fewer symptoms.
:::

## Fixed, random, or both? {#choose}

| Model | Uses | When it fits |
| :-- | :-- | :-- |
| Fixed effects | the comparison within units | Units differ in ways that nobody measured, and the exposure changes. |
| Random effects with one slope | both comparisons, weighted | [Only if the slopes within and between units agree.]{C16} |
| Within-between model | both, with a slope for each | You also want the difference between units, or the effect of something constant. |

[Effects of characteristics that never change, such as the distance of a town to the sea, cannot be estimated with fixed effects for the units.]{C17} The third model offers a way. [It is a random effects model with two variables, the mean of each unit and the deviation from it.]{C23} [In a linear model, its within slope equals the one from fixed effects.]{C18} Its slope between units is as open to confounding as any comparison between units.

[The Hausman test compares the slopes of fixed and random effects. It says whether they differ, and leaves open which question you want to answer.]{C19}

:::pitfall One name, several meanings
In other fields, a fixed effect is something else. [In a fixed-effect meta-analysis, all studies are assumed to share one effect.]{C21} [In multilevel models, it often means a slope that is the same for all groups. The statistician Andrew Gelman counted five definitions that contradict each other.]{C20} In a report, write "with a separate intercept for each town" once, and nobody has to guess.
:::

## Back to the lanes {#lanes}

What do you tell the council? The 0.81 mostly shows that towns with many cyclists have both more lanes and more injuries. Within the towns that built, each further kilometre went along with 2 fewer injured cyclists per 10,000 residents. This is the effect of the lanes if nothing else that matters changed along with them, so ask about speed limits, about campaigns, and about what made the towns build. Three towns are too few for an interval. A study needs dozens.

In a methods section, two sentences are enough: "We regressed injured cyclists per 10,000 residents on kilometres of protected lanes per 10,000 residents, with a separate intercept for each town and each year. Standard errors are clustered by town, and we report the difference for one standard deviation within towns."
