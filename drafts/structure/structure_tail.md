# One owner for each idea

The owner explains. The others recall the idea in one or two sentences and link.

| Idea | Owner | Also needed in |
|:--|:--|:--|
| Three conditions for a causal reading | Potential outcomes and estimands (G-computation ✓ keeps its own short version until that primer exists, and is not shortened before) | all of C2 to C4 |
| Simple confounding, fork and collider | Causal diagrams | C1, C8 |
| Why only one coefficient of a table is an effect (Table 2 fallacy) | Confounding and what to adjust for | Describe, predict or explain? |
| Balance of the groups (standardised differences) | Matching | Propensity scores, weighting |
| People without a counterpart (overlap) | Propensity scores | Matching, weighting, shifting |
| Predict for everybody twice, then average | G-computation ✓ | Effect measures (chooses the measure), From coefficients to predictions (the tool for curves, products, slopes) |
| Why p values must not choose the confounders | Automatic variable selection | Confounding and what to adjust for |
| Time in which the outcome cannot occur | Immortal time bias | Target trial emulation and Strategies over time prevent it |
| Weights from the chance of staying | Dropout during follow-up | Strategies over time |
| A confounder that the exposure itself has changed | Fixed and time-varying confounding (Social epidemiology) | C3, Holding a step fixed |
| What equal lines before the start prove | Event studies | Difference in differences |
| People who were chosen for an extreme value | Regression to the mean | Difference in differences, Synthetic control, Change and baseline, Tracking |
| People who follow an offer (compliers), the ratio of two effects | Non-adherence in trials | Instrumental variables, Regression discontinuity |
| Events after the lottery (intercurrent events) | Randomised trials | Non-adherence, Effects when people die of something else |
| Design effect, intraclass correlation | Multilevel models | Clustered standard errors, Cluster randomised trials |
| Level of clustering, few clusters | Clustered standard errors | Difference in differences, Cluster randomised trials |
| Season and autocorrelation | Time series regression | Interrupted time series |
| Why the mean of the logs does not lead back to the mean | Logarithms in a regression | Models for cost data |
| Two-part models | Models for cost data | Counts and rates, Shares and scores |
| Covariates that change during follow-up | Discrete-time survival models | Cox regression, Immortal time bias |
| Odds ratio that changes without confounding | Odds ratio, risk ratio or risk difference? | Generalised linear models, GEE |
| Selection into a study | Split in three: a distorted association is Collider bias, a distorted share or mean is "Selection bias", an effect in other people is Transporting an effect | |
| Smoothing of small areas | Small-area estimation (Bayesian statistics) | Spatial dependence |

# Borders

- **Three overviews.** "Causal studies" recognises: which comparison does a study make, and what would spoil it? "Natural experiments" chooses a design for one policy, from its own section and the next one. "Causal questions in social epidemiology" asks what "the effect of education" can mean. Each works on one data set in which its concepts give different answers. Tables that lead to primers stand on the cheat sheets.
- **Interaction on two scales and Effects that differ between people.** Calculation on both scales against the choice of groups and finds by chance.
- **Natural direct and indirect effects and "Living conditions, stress or behaviour" (Social epidemiology).** The latter shows what happens to a gap when groups of factors are added one after the other, and why the shares do not add up.
- **Causal decomposition, Oaxaca-Blinder decomposition ✓ and Gaps along the whole distribution.** The last two describe. The first asks what an intervention would change.
- **Self-controlled designs, Fixed effects ✓ and "Sibling comparisons".** An event and a short exposure against repeated measurements against relatives.
- **Regression to the mean and "Measurement error".** People chosen for an extreme value against a slope that is too flat because the exposure was measured badly. Each names the other.
- **Fixed effects regression ✓** already teaches the within-between (Mundlak) model.

# Before one of these primers is written

1. Turn its goals into three or four that begin with a verb. What finds no place goes to "leaves out".
2. Look for open data first. Hints from the reviews, not looked into: Framingham teaching data (histories, dropout), package SCCS, heart transplants in the package survival, Oregon lottery, job training study in MatchIt, tobacco programme in tidysynth, package Epi.
3. Read the findings for it in expert/report.md and curriculum/report.md. Their sources were seen as titles only: read each one before it is cited.

# Candidates

| No. | Candidate | Decision |
|:--|:--|:--|
| 1 | Sample size and precision | Left out for now, first on the list. One reviewer wants it now (section Building and checking a model), the other later (after Cluster randomised trials). Randomised trials and Cluster randomised trials carry a paragraph each. |
| 2 | Factor analysis and latent variables | Area on machine learning, later (decided) |
| 3 | G-estimation | Out, a sentence in the parametric g-formula |
| 4 | Causal discovery | Out |
| 5 | Dynamic treatment regimes | Out as a primer, strategies by threshold in the parametric g-formula |
| 6 | Recurrent events | Later, after Multistate models |
| 7 | Multinomial models | In, as a goal of Models for several categories. Discrete choice belongs to health economics |
| 8 | Time series with lags | Later, after Time series regression |
| 9 | Joint models | Out |
| 10 | Linear regression | In, with collinearity |
| 11 | Confounding | In the title of Confounding and what to adjust for, and the first example of Causal diagrams |
| 12 | Randomised trials | In, opens the section on chance and rules |
| 13 | Dose-response curves | Out, one goal of Shifting an exposure |
| 14 | Fixed effects for yes/no outcomes and counts | Later. One reviewer wants it now, the other later. Self-controlled designs explains what it needs |
| 15 | Bunching and kink designs | Later, after Regression discontinuity |
| 16 | Policies of different strength | Later, after Policies that start at different times |
