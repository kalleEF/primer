# Areas "Causal inference" and "Regression modelling": proposed structure

Marks: ✓ = released and in use. D = draft finished, not yet reviewed. O = overview primer. Everything else is a planned concept primer. "Ability" completes the sentence "After this, I can ...". `<-` names the primers that have to be completed first (a foundation whose idea is used all the way through). In brackets: primers that help and lock nothing.

# Causal inference

From the question to the quantity to the method.

## Section C1: Asking causal questions
Question: What exactly is the effect, and which comparison could show it?

| No. | Primer | Ability | Goals (short) | <- |
|:--|:--|:--|:--|:--|
| C1 O | Causal studies: which comparison do they make? | say which comparison a study makes, and which hidden cause would spoil it | three families: adjust for what is measured; use a change, a lottery or a rule; use the same person or family as control; what each assumes about hidden causes; whose effect each gives; one data set on which they give different answers (job training study: lottery, adjustment, change) | none |
| C1a | Causal diagrams | read from a diagram on which paths two variables go together, and what adjustment closes or opens | what an arrow and a missing arrow claim; chain, fork and collider; open and closed back-door paths by hand; draw a diagram for a study and list what the data would have to show. Opens with the example on age, so that confounding has its simple first case here | none |
| C1b | Potential outcomes and estimands | write down an effect as a comparison of two worlds, and name what has to hold before data can show it | two outcomes for each person, of which one is seen; the average effect for all, for the exposed, for the unexposed, for a subgroup; three conditions, each with a case in which it fails: comparable groups (exchangeability), somebody to compare (overlap), a well-defined exposure (body weight as the disputed case); a sentence for a report. Events in between belong to randomised trials, non-adherence and competing events | none |
| C1c | Confounding and what to adjust for | turn a diagram, or incomplete knowledge of one, into a list of variables to adjust for | sets that close all back-door paths; variables that do harm (steps in between, colliders, instruments); rule for incomplete knowledge: causes of the exposure, of the outcome or of both, no instruments, stand-ins for a common cause that was not measured, and the objections to it; why only the coefficient of the exposure can be read as an effect (Table 2 fallacy). That p values do not choose belongs to automatic variable selection | C1a (R1a) |
| C1d | Target trial emulation | write the protocol of the trial that I would like to run, and imitate it with observational data | parts of a protocol (check the number in TARGET); eligibility, assignment and start of follow-up at the same time; new users with an active comparator; analogues of intention to treat and per protocol; what goes wrong without this; reporting with TARGET | C1b (C1c, C6a) |
| C1e | Change and baseline (Lord's paradox) | choose between an analysis of change and one that adjusts for the baseline | two answers from the same data; the role of the baseline in a diagram: common cause, step in between, or neither; lotteries against existing groups; the two answers differ by the gap at the start times one minus the slope. Regression to the mean only as a link | C1a (C5a) |

## Section C2: Adjusting for measured confounders
Question: How can people be compared who differ in more than the exposure?

| No. | Primer | Ability | Goals (short) | <- |
|:--|:--|:--|:--|:--|
| C2a | Matching | build a comparison group that resembles the exposed, and say for whom the result holds | exact, coarsened and by distance; calliper, with and without replacement; balance before the outcome, standardised differences (home of balance); who is dropped and whose effect remains; intervals after matching; with twenty variables nobody has a twin, which leads to the score | C1b, C1a (C1c) |
| C2b ✓ | G-computation | see released.md | four steps; standardisation over people; choice of population and effect measure; conditions; planning and judging an analysis | C1a (C1b) |
| C2c | Propensity scores | estimate how likely each person was to be exposed, and use this to see who can be compared | model for the exposure, with variables from the choice of confounders and not from how well they predict; people without a counterpart (home of overlap); strata of the score and matching on it, with the dispute about the latter; what a score of 0.3 makes alike and what not; no help against hidden causes | C1b, C1a (C2a) |
| C2d | Inverse probability weighting | weight people so that exposed and unexposed resemble each other, and judge the weights | weight by the inverse of the probability; the weighted population; stabilised, cut and overlap weights, and for whom each of them speaks; people with huge weights; intervals with a bootstrap | C2c (R6c) |
| C2e | Doubly robust estimation (AIPW and TMLE) | combine a model for the outcome with one for the exposure, and say what the combination protects from | augmented weighting step by step by hand; one right model is enough for the estimate in large samples, and not automatically for its interval; two slightly wrong ones; TMLE as a second way in a paragraph and a few lines of code | C2b, C2d |
| C2f | Double machine learning | use flexible learners for many confounders and still get an honest interval | why plugging in a learner biases the effect; the doubly robust estimator with learners and cross-fitting; residuals on residuals as the case of one constant effect, and what it averages otherwise; choice of learners (Super Learner); the assumptions that stay | C2e (penalised-regression (other area), random-forests-and-boosting (other area)) |
| C2g | Shifting an exposure (modified treatment policies) | estimate what a realistic shift of an exposure on a scale would do | why all or nothing makes no sense for salt, physical activity or air pollution (never weight: that exposure is not well defined); shift and threshold policies; estimation with outcome models and weights; overlap after the shift; difference from a dose-response curve | C2b (C2d, R3a) |

## Section C3: Exposures that change over time
Question: What does a whole history do, when health answers back and people leave or die?

| No. | Primer | Ability | Goals (short) | <- |
|:--|:--|:--|:--|:--|
| C3a | Marginal structural models | estimate the effect of a history of exposure with weights, when confounders follow from earlier exposure | weights for each time; product and stabilisation; a model for the history (ever, sum, last); comparison with usual adjustment; diagnostics | C2d, time-varying-confounding (other area) |
| C3b | The parametric g-formula | simulate whole histories under a strategy, from models for every step | models for confounders, exposure and outcome; simulation forward in time; natural course as a check; strategies such as never, always or by threshold; what a g-formula and a microsimulation share and what each assumes; where the method fails (no-effect paradox of wrong models); g-estimation in a sentence | C2b, time-varying-confounding (other area) (R4b) |
| C3c | Dropout during follow-up | judge and repair what it does to a result when people leave a study | why it matters who leaves; patterns in panels; weights from the probability of staying (home of these weights); what stays assumed: what is missing depends only on what was seen, as in multiple imputation, where the missing value is modelled in place of the staying; sensitivity | C2d (R4a) |
| C3d | Strategies over time (clone, censor, weight) | compare rules such as start within three months or never, without immortal time | clones that follow each rule; end follow-up when the rule is broken (censoring by hand); weights for this; grace period; intervals | C1d, C2d, R4a (C8b, C3c) |
| C3e | Effects when people die of something else (competing events) | say which effect I mean when people die of something else, and estimate it | total effect on the risk; direct effect if nobody died of other causes, and why this world is odd; separable effects; which of these questions a hazard ratio can and cannot answer. Quality of life among survivors in one sentence | C1b, R4d (C4a) |

## Section C4: Direct and indirect effects
Question: Through which steps does a cause act, and what would be left without them?

| No. | Primer | Ability | Goals (short) | <- |
|:--|:--|:--|:--|:--|
| C4a | Holding a step fixed (controlled direct effects) | estimate what would be left of an effect if a step in between were the same for everybody | fix the step at a value; confounders of step and outcome; confounders that the exposure itself has changed (link); why adding the step to the model is not enough; the repair in two steps is named, its weights belong to marginal structural models | C1a (time-varying-confounding (other area)) |
| C4b | Splitting an effect (natural direct and indirect effects) | split an effect into a part through a step in between and the rest, and judge whether this is possible | natural direct and indirect effect; interaction of exposure and step; four conditions, one of which no trial can secure; estimation by simulation; how strong a hidden cause of step and outcome would have to be; share mediated and its problems; report with AGReMA | C4a, C2b |
| C4c | Causal decomposition of a gap | estimate by how much a health gap would shrink if one of its sources were spread equally | disparity reduction and what remains; which variables may stay unequal (allowable); estimation with g-computation or weights; difference from Oaxaca-Blinder and mediation; wording | C2b (oaxaca-blinder-decomposition (other area), C4b) |
| C4d | Several steps in between (interventional effects) | deal with steps that influence each other | why parts do not add up; draw the step from the distribution of another group; path by path or jointly; the main objection: such an effect can differ from zero although the step acts for nobody; wording | C4b (C4c) |

## Section C5: Before and after a change
Question: What would have happened without the change?

| No. | Primer | Ability | Goals (short) | <- |
|:--|:--|:--|:--|:--|
| C5 O | Natural experiments: which design fits? | find the variation that a policy, a place or a date has made, and choose the design that can use it | who was reached, when, and by which rule; the designs of this section and of the next one by name, with their central assumption; one data set on which they give different answers (tobacco programme of California: own past, other states, weighted mix); several policies at once; what the MRC and NIHR framework asks (look up whether it has a checklist); cases that are none | none |
| C5a | Regression to the mean | recognise it, calculate its size, and say which comparison group repairs it | one person measured twice; size from the correlation between measurements; no cause and no effect, it follows from choosing by an extreme value; high-risk groups, accident black spots, schools at the bottom; the repair: a control group chosen by the same rule, best drawn by lot, or several measurements before; a control group that was matched on earlier values from another population brings it back. Case: the trial on patients with very many hospital stays | none |
| C5b | Self-controlled designs | compare the time after an exposure with other times of the same person, and say when this is not enough | the case series in full, the case-crossover design as a variant; only people with an event count; risk windows; season and age; events that change later exposure or end the observation; what one's own past cannot replace: trends, lasting effects, diet and chronic disease, and when a control group is needed; border to fixed effects: there repeated measurements, here an event and a short exposure | R5b (C5a, R2c) |
| C5c | Interrupted time series | estimate what changed in level and trend when a policy reached everyone at once | level and slope; form and start of the effect fixed in advance, also for an announcement; a comparison series, and the border to difference in differences (extrapolated trend against the change of a group); other events at the same time; intervals. Season and autocorrelation belong to time series regression | R5f (C5a) |
| C5d | Difference in differences | compare two changes, and defend the assumption of equal trends | opens with the data of regression to the mean and adds a control group; 2 by 2 by hand and as a regression; parallel trends and their dependence on the scale; matching on earlier outcomes and what it can do; composition; people who shop across the border (link); clustered intervals, and a single treated place in a sentence | none (C5a, R5a) |
| C5e | Event studies | show an effect month by month around its start, and say how far a different trend could explain it | one starting date only; leads and lags; the reference period; what a flat line before the start proves (home of this idea); honest intervals for violations; reading and drawing the plot | C5d |
| C5f | Policies that start at different times (staggered adoption) | explain why the usual regression can mislead when places start one after another, and use a better estimate | which comparisons the regression makes; already treated places as controls; effects by group and time; averages with a meaning; choice of estimator; why a comparison of policies of different strength needs a stronger assumption (one goal or one paragraph) | C5d, R5b (C5e) |
| C5g | Synthetic control | build a comparison for one region from a weighted mix of others, and judge how good it is | weights from the years before; fit and overfitting; placebo regions and dates instead of a usual test; donor pool; variants in one sentence | C5d (C5c) |

## Section C6: When chance or a rule decides
Question: Who is exposed because of a lottery, a gene or a threshold?

| No. | Primer | Ability | Goals (short) | <- |
|:--|:--|:--|:--|:--|
| C6a | Randomised trials: what the lottery secures | explain what a lottery secures and what it does not, and write down the question of a trial | draw lots many times: groups become alike on average, one draw is nearly always uneven somewhere, and the intervals are right all the same; what an uneven first table means; a simple trial with and without adjustment for a strong predictor; what the lottery does not secure (staying, adherence, measurement, who took part); the question with all its parts, including events after the lottery (ICH E9 R1); sample size in a paragraph | none (C1b) |
| C6b | Cluster randomised trials | plan and analyse a trial that draws lots for schools or villages | why clusters; number of clusters from the design effect; average over people or over clusters; analysis with few clusters; stepped wedge in short; who is recruited after the lottery | C6a, R5a |
| C6c | Non-adherence in trials | tell the effect of an offer from the effect of taking it up | intention to treat, per protocol, as treated, and what each compares; the people who kept to the protocol against the effect if all had kept to it; the effect among those who follow the offer, as a ratio by hand (home of compliers); when the offer is the right question | C6a, C1b |
| C6d | Regression discontinuity | use a threshold that decides who receives something | jump at the threshold; bandwidth and straight lines on both sides; can people choose their side (density, balance); sharp and fuzzy; for whom the result holds | none (C6c) |
| C6e | Instrumental variables | use something that shifts the exposure and reaches the outcome in no other way | instruments without a lottery; three conditions, which of them can be tested, and the fourth one that turns a test into a number; two stages with other variables; weak instruments with an interval that holds (no rule of F above 10); whose effect it is | C1a (C6c) |
| C6f | Mendelian randomisation | use genes as an instrument, and read such a study critically | why genes resemble a lottery; ratio from published summary data; several genes: average, slope and median; genes with several functions; families and populations; what a lifelong difference means | C6e |

## Section C7: Whom an effect reaches
Question: Does it differ between people, spread to others, and hold in another population?

| No. | Primer | Ability | Goals (short) | <- |
|:--|:--|:--|:--|:--|
| C7a | Effects that differ between people (subgroup analyses) | look for groups that benefit more without inventing them | difference between effects needs its own test and scale; many subgroups and chance; groups named in advance; absolute benefit by risk; reporting; a sentence that points to causal forests | R3b (C6a) |
| C7b | Causal forests | let the data propose who benefits most, and test the proposal on other people | trees that split on the effect; honest halves; calibration of the predicted effect; limits in small samples. The gain of targeting is left out | C7a, random-forests-and-boosting (other area) |
| C7c | Spillovers between people and places | define and estimate effects on people and places that were not exposed themselves | why one person's exposure can change another's outcome; direct, indirect, total and overall effect; what neighbouring areas do to a comparison of regions, and how to leave them out or use them; one design that measures it; two-stage lotteries in a paragraph | C1b (C6b, C5d) |
| C7d | Transporting an effect to another population | adapt the result of a study to people who are different | why a trial can be right and not fit; characteristics that change the effect and differ; weights and g-computation for the target; what has to be alike; border: an association distorted by selection is collider bias, a share or mean is selection bias | C2b (C2d, C7a) |

## Section C8: Testing a causal answer
Question: How wrong could the result be?

| No. | Primer | Ability | Goals (short) | <- |
|:--|:--|:--|:--|:--|
| C8a | Collider bias | recognise an association that selection or adjustment has created | two causes of one result; selection into a study, a clinic or survival; adjustment for a result; size of the bias; the obesity paradox only as the disputed case, because collider bias seems to explain a part of it | C1a |
| C8b | Immortal time bias | find time in a study during which the outcome could not occur | how the error arises; size calculated by hand (home of this idea); landmark, time-varying exposure and target trial as repairs; cases from the literature | none (R4a) |
| C8c | Hidden confounders: how strong would they have to be? | say how strong a hidden cause would have to be to explain a result | bias from prevalence and strength; comparison with known confounders; E-value for estimate and limit, what it does not say, and the criticism of its routine use; wording | none (C1a) |
| C8d | Negative controls | test a study with an outcome that the exposure cannot change | negative outcome and negative exposure; what a good control has to share; what a result of zero proves; correction with two controls in short | C1a |
| C8e | Quantitative bias analysis | turn doubts about confounding, selection and measurement into a corrected result with an interval | measurement as the first case, by hand with one value; distributions for the unknown values (probabilistic); several biases in order; where the values come from; reporting | C8c (C8a, measurement-error (other area)) |
| C8f | Triangulation | compare answers from methods whose errors point in different directions | finished studies on one question side by side, each with the direction of its likely error; agreement that proves little; difference from a meta-analysis. Written last | none (C8a, C8c, C6e) |

# Regression modelling

Which model fits which outcome and which structure of the data.

## Section R1: Reading a regression
Question: What do I want from a model, and what does its coefficient say?

| No. | Primer | Ability | Goals (short) | <- |
|:--|:--|:--|:--|:--|
| R1a | Describe, predict or explain? | say whether an analysis describes, predicts or estimates an effect, and what follows for the model | three questions to the same data; which variables belong in for each; what the coefficient means; typical mixtures (explained variance as a proof, risk scores read as causes). Table 2 fallacy recalled with a link | none |
| R1b | Linear regression: what a coefficient says | say which people a coefficient compares, and what holding the others constant means | a coefficient by hand in two steps (residuals on residuals); why it changes when a variable comes in or goes out; two variables that go together: less certain, not biased, report both together, and dropping one changes the question; a regression table, reference categories, and what a good fit does not show | none |
| R1c | Logarithms in a regression | use and read logarithms of exposure and outcome | multiplication becomes addition; log of outcome, of exposure, of both; back to per cent and to means (smearing, home of this idea); zeros, and why log(x + 1) depends on the unit | none (R1b) |
| R1d | Substitution models | read a coefficient as more of one thing and less of another | fixed total: diet, time, money; leave-one-out and partition models; total energy intake and the usual ways to adjust for it; choice of what is replaced; isotemporal case; wording | none (R1b) |

## Section R2: Models for different outcomes
Question: Which model fits the kind of outcome?

| No. | Primer | Ability | Goals (short) | <- |
|:--|:--|:--|:--|:--|
| R2a | Generalised linear models | choose link and distribution for an outcome, and read the result | why a straight line fails for yes or no and for counts; link, linear predictor, distribution; maximum likelihood as an idea; logistic model. Deviance and fit belong to checking a model | none (R1b) |
| R2b | Odds ratio, risk ratio or risk difference? | choose between odds ratio, risk ratio and risk difference, and get each of them from a model | distance of odds ratio and risk ratio; an odds ratio changes without confounding (non-collapsibility, home); log-binomial, Poisson with robust errors, predictions for all (link); what the odds ratio of a case-control study estimates; number needed to treat | R2a (absolute-and-relative-inequality (other area)) |
| R2c | Models for counts and rates | model cases per person-year | person-time as an offset; rate ratio; more variation than expected (negative binomial, quasi-Poisson); many zeros; annual change in per cent with one break as an example | R2a |
| R2d | Models for several categories | use every answer from very good to very bad, and handle groups without an order | cumulative odds; what the common ratio claims, shown in a picture and not by a formal test alone, and what it means if the assumption fails; predicted shares per category; the way out when the order fails (multinomial model); why a cut into two loses information | R2a |
| R2e | Models for cost data | model costs with many zeros and a few very high values | mean and not median; two parts (home of two-part models); gamma with log link; why retransformed logarithms mislead (link); average difference with interval | R2a (R1c) |
| R2f | Models for shares and quality-of-life scores | model shares and quality of life, which stop at a limit | a share as the first case: fractional logit and beta; quality of life can fall below 0 and heaps at 1, so it needs a mixture or a two-part model; why linear models predict above 1; average difference | R2a (R2e) |

## Section R3: Beyond one slope
Question: Where does one slope hide something: along a variable, between groups, or at the ends of the outcome?

| No. | Primer | Ability | Goals (short) | <- |
|:--|:--|:--|:--|:--|
| R3a | Splines for curved relations | let a curve follow the data, and report it | what cutting into groups loses; knots; restricted cubic and penalised splines; test of a curve; a plot with a reference value | none (R1b) |
| R3b | Interaction on two scales | show whether an effect differs between groups, on both scales | product term; additive and multiplicative; RERI; why the answer depends on the scale; stratified table; interval of the difference | R2b |
| R3c | From coefficients to predictions (marginal effects) | turn any model into predicted values and average differences | prediction at values, average prediction; average difference and slope; interactions and curves; intervals (delta method, simulation); when such a number is an effect belongs to G-computation | R2a (R3a, R3b) |
| R3d | Quantile regression | describe how the lower or upper end of an outcome changes among people with the same characteristics | what a quantile line minimises; slopes at several quantiles; why not regress within the lowest tenth; the end of the outcome is not the end of the population; intervals; reading the plot | none (R1b) |
| R3e | Distributional regression (GAMLSS) | model mean, spread and skewness at once | parameters with equations of their own; choice of a distribution; worm plots and residual quantiles; the share above a limit as a result; reference curves | R2a |
| R3f | Gaps along the whole distribution (unconditional quantiles) | split a difference between two groups at every part of the distribution | influence of a single person on a quantile; regression on it; an Oaxaca-Blinder decomposition at the 10th, 50th and 90th percentile; contrast to quantile regression | oaxaca-blinder-decomposition (other area) (R3d) |

## Section R4: Time until an event
Question: When does it happen, and what about people who are not followed to the end?

| No. | Primer | Ability | Goals (short) | <- |
|:--|:--|:--|:--|:--|
| R4a | Survival curves and hazards | estimate and read survival and hazard when follow-up ends early | censoring and what it assumes; Kaplan-Meier by hand; hazard; median and restricted mean survival | none |
| R4b | Discrete-time survival models | model the risk of each year with a logistic regression | person-period data; baseline by year; covariates that change (home); survival from yearly risks; adjusted risk curves for two exposures and their difference at a chosen time; step for g-methods | R4a (R2a) |
| R4c | Cox regression | compare hazards between groups and say what the ratio means | partial likelihood as an idea; age as the time axis and late entry; proportional hazards, both sides of the dispute on testing it, and strata as a way out; why a hazard ratio is no risk ratio, and the dispute on reading it as an effect; absolute risks from the model | R4a |
| R4d | Competing risks | estimate the risk of one cause when others come first | why 1 minus Kaplan-Meier is too high; cumulative incidence; cause-specific and subdistribution hazards, and which question each answers; reporting both | R4c |
| R4e | Multistate models | follow people between health, disease and death, and give the chance of each step within a year | states and transitions; transition hazards; probability of being in a state; from rates to the chances for one year, as a simulation model needs them; Markov assumption; time spent in a state | R4d (R2c) |
| R4f | Parametric survival models and extrapolation | describe survival by a curve and extend it beyond the data | exponential, Weibull, Gompertz and flexible models; fit and plausibility; extrapolation for life years; external data; uncertainty from the choice of the model | R4a |

## Section R5: Observations that belong together
Question: What changes if observations share a person, a place or a time?

| No. | Primer | Ability | Goals (short) | <- |
|:--|:--|:--|:--|:--|
| R5a | Clustered standard errors | get an honest interval when observations belong together | design effect recalled from multilevel models; robust and clustered errors; the level follows from how the exposure was assigned and the sample drawn, and not from the intraclass correlation; few clusters; what they do not repair | none |
| R5b ✓ | Fixed effects regression | see released.md | within-unit comparison; what is removed and what remains; choice between fixed effects, random effects and the within-between model; standard errors | none |
| R5c D | Multilevel models | describe differences between places with an honest estimate for small ones | separate variation between and within places; partial pooling and shrinkage; intraclass correlation; when the number of groups is small | none |
| R5d | Growth curves | describe how people change over time | random start and pace; centring time; correlation of start and pace; differences between groups in pace; dropout | R5c |
| R5e | Population-averaged models (GEE) | say whether I want the average of a population or the effect within a place, and estimate the former | two questions and two numbers for a yes/no outcome; from one to the other; working correlation (independent = ordinary model with clustered errors); missing answers; choice between GEE and multilevel model | R2a, R5a (R5c) |
| R5f | Time series regression | say how many deaths or purchases to expect in a month, and how sure this is | trend, season and holidays; autocorrelation and its effect on intervals (home of both); lags in short; residual checks; counts | none (R2c) |
| R5g | Spatial dependence between areas | measure whether neighbouring areas resemble each other, and deal with it | neighbours and weights; Moran's I; maps of residuals; what the resemblance does to intervals; confounding by place. Smoothing belongs to small-area estimation | none (R5c) |

## Section R6: Building and checking a model
Question: Which variables belong in the model, and how far can its result be trusted?

| No. | Primer | Ability | Goals (short) | <- |
|:--|:--|:--|:--|:--|
| R6a | Automatic variable selection | explain why automatic selection misleads, and do something better | stepwise selection in noise; effects too large and intervals too narrow; why p values must not choose the confounders (home); stability; what to do for description, prediction and effects; penalised models in a sentence | none (R1a) |
| R6b | Checking a regression model | compare the data with what the model would produce | residuals, influence and leverage; deviance and fit; simulated data from the model; calibration plots; what matters for which purpose; what to do after a failed check | R2a |
| R6c | The bootstrap | give an interval to most numbers | drawing people with repetition; percentile and other intervals; clusters, strata and weights; number of draws; where it fails: extremes, small samples, matching | none |
| R6d | Specification curves | run all defensible versions of an analysis and show what the result hangs on | list decisions; defensible and not; curve and decision table; versions that answer different questions do not belong in one curve; difference from a search for results | none (C1c) |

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
