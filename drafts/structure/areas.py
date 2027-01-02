"""Areas "Causal inference" and "Regression modelling" after the two adversarial reviews of 2 January 2027. Writes tree_proposal.json from the present tree."""
import json
P = "/home/claude/primer/packages/tree.json"
def e(id, title, why, builds_on=(), after=(), overview=False, also=()):
    x = {"id": id, "title": title, "why": why, "builds_on": list(builds_on)}
    if after: x["after"] = list(after)
    if overview: x["overview"] = True
    if also: x["also"] = list(also)
    return x
def s(id, title, question, *primers): return {"id": id, "title": title, "question": question, "primers": list(primers)}
causal = {"id": "causal-inference", "title": "Causal inference", "description": "From the question to the quantity to the method.", "sections": [
 s("asking-causal-questions", "Asking causal questions", "What exactly is the effect, and which comparison could show it?",
   e("causal-studies", "Causal studies: which comparison do they make?", "Sorts studies by the comparison they make, and names the hidden cause that would spoil each of them.", overview=True),
   e("causal-diagrams", "Causal diagrams", "Show on which paths two variables go together, and which of these paths adjustment closes or opens.", also=["Causal diagrams and the choice of confounders"]),
   e("estimands", "Potential outcomes and estimands", "Defines an effect as a comparison of two worlds, says for whom it is meant, and names what has to hold before data can show it."),
   e("choosing-confounders", "Confounding and what to adjust for", "Turns a diagram, or incomplete knowledge of one, into a list of variables, and shows which ones do harm.", ["causal-diagrams"], ["purpose-of-a-regression"]),
   e("target-trial-emulation", "Target trial emulation", "Describes the trial that one would like to run, and imitates it with observational data.", ["estimands"], ["choosing-confounders", "randomised-trials"]),
   e("change-and-baseline", "Change and baseline (Lord's paradox)", "Shows why two usual analyses of the same change can give opposite answers, and which one fits the question.", ["causal-diagrams"], ["regression-to-the-mean"])),
 s("adjusting-for-confounders", "Adjusting for measured confounders", "How can people be compared who differ in more than the exposure?",
   e("matching", "Matching", "Builds a comparison group that resembles the exposed, and checks the balance before anybody looks at the outcome.", ["estimands", "causal-diagrams"], ["choosing-confounders"]),
   e("g-computation", "G-computation", "Turns a regression model into an answer to a what-if question.", ["causal-diagrams"], ["estimands"]),
   e("propensity-scores", "Propensity scores", "Compare people who were equally likely to be exposed, and show for whom there is nobody to compare.", ["estimands", "causal-diagrams"], ["matching"]),
   e("inverse-probability-weighting", "Inverse probability weighting", "Weights people so that exposed and unexposed resemble each other, as in a trial.", ["propensity-scores"], ["bootstrap"], also=["Inverse probability weighting and marginal structural models"]),
   e("doubly-robust-estimation", "Doubly robust estimation (AIPW and TMLE)", "Combines a model for the outcome with one for the exposure. In large samples, it is enough if one of them is right.", ["g-computation", "inverse-probability-weighting"]),
   e("double-machine-learning", "Double machine learning", "Lets flexible methods deal with many confounders, and splits the sample so that the interval stays honest.", ["doubly-robust-estimation"], ["penalised-regression", "random-forests-and-boosting"]),
   e("shift-interventions", "Shifting an exposure (modified treatment policies)", "Asks what a realistic shift of an exposure would do, where all or nothing is no sensible comparison.", ["g-computation"], ["inverse-probability-weighting", "splines"])),
 s("exposures-over-time", "Exposures that change over time", "What does a whole history do, when health answers back and people leave or die?",
   e("marginal-structural-models", "Marginal structural models", "Estimates the effect of an exposure that changes over time, with weights in place of adjustment.", ["inverse-probability-weighting", "time-varying-confounding"]),
   e("parametric-g-formula", "The parametric g-formula", "Extends g-computation to exposures and confounders that change over time.", ["g-computation", "time-varying-confounding"], ["discrete-time-survival"], also=["The parametric g-formula for exposures that change over time"]),
   e("dropout", "Dropout during follow-up", "Weights the people who stay so that they also speak for those who have left, and shows when this fails.", ["inverse-probability-weighting"], ["survival-curves"]),
   e("strategies-over-time", "Strategies over time (clone, censor, weight)", "Compares rules such as start within three months or never, although nobody's rule is known at the start.", ["target-trial-emulation", "inverse-probability-weighting", "survival-curves"], ["immortal-time-bias", "dropout"]),
   e("competing-deaths", "Effects when people die of something else (competing events)", "Tells the total, the direct and the separable effect apart, and shows which one answers the question.", ["estimands", "competing-risks"], ["controlled-direct-effects"])),
 s("direct-and-indirect-effects", "Direct and indirect effects", "Through which steps does a cause act, and what would be left without them?",
   e("controlled-direct-effects", "Holding a step fixed (controlled direct effects)", "Asks what would be left of an effect if a step in between were the same for everybody.", ["causal-diagrams"], ["time-varying-confounding"]),
   e("mediation-analysis", "Splitting an effect (natural direct and indirect effects)", "Splits an effect into the part through a step in between and the rest, and names what this takes for granted.", ["controlled-direct-effects", "g-computation"], also=["Mediation analysis"]),
   e("causal-decomposition", "Causal decomposition of a gap", "Asks by how much a health gap would shrink if one of its sources were spread equally.", ["g-computation"], ["oaxaca-blinder-decomposition", "mediation-analysis"]),
   e("several-mediators", "Several steps in between (interventional effects)", "Deals with steps that influence each other, by asking what it would do to shift each of them.", ["mediation-analysis"], ["causal-decomposition"])),
 s("before-and-after", "Before and after a change", "What would have happened without the change?",
   e("natural-experiments", "Natural experiments: which design fits?", "Asks what a policy has varied, when and for whom, and which design can use it.", overview=True),
   e("regression-to-the-mean", "Regression to the mean", "Shows why people chosen for a high value look better the next time, and which comparison group repairs this."),
   e("self-controlled-designs", "Self-controlled designs", "Compare the days after a vaccination or a heat wave with other days of the same person, and show what this cannot replace.", ["fixed-effects-regression"], ["regression-to-the-mean", "counts-and-rates"]),
   e("interrupted-time-series", "Interrupted time series", "Compares level and trend before and after a policy that reached everyone at once.", ["time-series-regression"], ["regression-to-the-mean"]),
   e("difference-in-differences", "Difference in differences", "Compares the change in places with a new policy with the change in places without it.", after=["regression-to-the-mean", "clustered-standard-errors"]),
   e("event-studies", "Event studies", "Show an effect month by month around its start, and how far a different trend could explain it.", ["difference-in-differences"]),
   e("staggered-policies", "Policies that start at different times (staggered adoption)", "Shows why the usual regression can mislead when places start one after another, and what to use in its place.", ["difference-in-differences", "fixed-effects-regression"], ["event-studies"], also=["Difference in differences when policies start at different times"]),
   e("synthetic-control", "Synthetic control", "Builds the comparison for one region from a weighted mix of others.", ["difference-in-differences"], ["interrupted-time-series"])),
 s("when-chance-or-a-rule-decides", "When chance or a rule decides", "Who is exposed because of a lottery, a gene or a threshold?",
   e("randomised-trials", "Randomised trials: what the lottery secures", "Shows why chance makes groups alike, what it leaves open, and how a trial writes down its question.", after=["estimands"]),
   e("cluster-randomised-trials", "Cluster randomised trials", "Draw lots for schools or villages, and show what this costs in certainty and how to plan for it.", ["randomised-trials", "clustered-standard-errors"]),
   e("non-adherence", "Non-adherence in trials", "Tells the effect of being offered something from the effect of taking it.", ["randomised-trials", "estimands"]),
   e("regression-discontinuity", "Regression discontinuity", "Uses a threshold that decides who receives a treatment.", after=["non-adherence"]),
   e("instrumental-variables", "Instrumental variables", "Use something that shifts the exposure and reaches the outcome in no other way.", ["causal-diagrams"], ["non-adherence"], also=["Instrumental variables and Mendelian randomisation"]),
   e("mendelian-randomisation", "Mendelian randomisation", "Uses genes, dealt at conception, as an instrument, and tests whether they act in other ways.", ["instrumental-variables"])),
 s("whom-an-effect-reaches", "Whom an effect reaches", "Does it differ between people, spread to others, and hold in another population?",
   e("effect-heterogeneity", "Effects that differ between people (subgroup analyses)", "Looks for groups that benefit more, and keeps chance from inventing them.", ["interaction"], ["randomised-trials"]),
   e("causal-forests", "Causal forests", "Let the data propose who benefits most, and test the proposal on other people.", ["effect-heterogeneity", "random-forests-and-boosting"]),
   e("spillovers", "Spillovers between people and places", "Measure what an exposure does to others, and show how it spoils a comparison with the town next door.", ["estimands"], ["cluster-randomised-trials", "difference-in-differences"]),
   e("transporting-effects", "Transporting an effect to another population", "Adapts the result of a study to people who are different, and says what has to be alike.", ["g-computation"], ["inverse-probability-weighting", "effect-heterogeneity"])),
 s("testing-a-causal-answer", "Testing a causal answer", "How wrong could the result be?",
   e("collider-bias", "Collider bias", "Shows how choosing people or adjusting for a variable creates an association that does not exist.", ["causal-diagrams"]),
   e("immortal-time-bias", "Immortal time bias", "Shows what happens if the clock starts before the treatment: the treated cannot die in the meantime.", after=["survival-curves"]),
   e("unmeasured-confounding", "Hidden confounders: how strong would they have to be?", "Asks how strong a hidden cause would have to be to explain a result, with the E-value and with known confounders as a yardstick.", after=["causal-diagrams"], also=["Unmeasured confounding"]),
   e("negative-controls", "Negative controls", "Test a study with an outcome that the exposure cannot change.", ["causal-diagrams"]),
   e("bias-analysis", "Quantitative bias analysis", "Turns doubts about confounding, selection and measurement into a corrected result with an honest interval.", ["unmeasured-confounding"], ["collider-bias", "measurement-error"]),
   e("triangulation", "Triangulation", "Puts finished studies side by side whose errors point in different directions.", after=["collider-bias", "unmeasured-confounding", "instrumental-variables"]))]}
regression = {"id": "regression-modelling", "title": "Regression modelling", "description": "Which model fits which outcome and which structure of the data.", "sections": [
 s("reading-a-regression", "Reading a regression", "What do I want from a model, and what does its coefficient say?",
   e("purpose-of-a-regression", "Describe, predict or explain?", "Shows how the purpose of a regression decides on its variables, its form and the way to read it."),
   e("linear-regression", "Linear regression: what a coefficient says", "Shows which people a coefficient compares, what it means to hold the others constant, and why two similar variables blur each other."),
   e("logarithms-in-regression", "Logarithms in a regression", "Turn differences into per cent, and show how to read such a coefficient and how to come back.", after=["linear-regression"]),
   e("substitution-models", "Substitution models", "Read a coefficient as more of one thing and less of another, when the total stays the same.", after=["linear-regression"])),
 s("models-for-different-outcomes", "Models for different outcomes", "Which model fits the kind of outcome?",
   e("generalised-linear-models", "Generalised linear models", "Show how a link and a distribution make one method fit yes or no, counts and costs.", after=["linear-regression"], also=["Generalised linear models and effect measures"]),
   e("effect-measures", "Odds ratio, risk ratio or risk difference?", "Shows what each of them says, when an odds ratio misleads, and how a model gives the one you need.", ["generalised-linear-models"], ["absolute-and-relative-inequality"]),
   e("counts-and-rates", "Models for counts and rates", "Fit cases per person-year, and deal with more variation and more zeros than expected.", ["generalised-linear-models"]),
   e("several-categories", "Models for several categories", "Use every answer from very good to very bad, and handle groups without an order, such as never, former and current smokers.", ["generalised-linear-models"]),
   e("cost-data", "Models for cost data", "Two-part and gamma models deal with many zeros and a few very high values.", ["generalised-linear-models"], ["logarithms-in-regression"]),
   e("shares-and-scores", "Models for shares and quality-of-life scores", "Fit outcomes that stop at a limit and pile up there.", ["generalised-linear-models"], ["cost-data"])),
 s("beyond-one-slope", "Beyond one slope", "Where does one slope hide something: along a variable, between groups, or at the ends of the outcome?",
   e("splines", "Splines for curved relations", "Let a curve follow the data without cutting a variable into groups.", after=["linear-regression"]),
   e("interaction", "Interaction on two scales", "An effect can differ between groups on the additive scale and be equal on the multiplicative one.", ["effect-measures"]),
   e("marginal-effects", "From coefficients to predictions (marginal effects)", "Turns any model into numbers that readers understand: predicted values and average differences.", ["generalised-linear-models"], ["splines", "interaction"]),
   e("quantile-regression", "Quantile regression", "Describes how the lowest or the highest tenth changes, where ordinary regression describes the mean.", after=["linear-regression"]),
   e("distributional-regression", "Distributional regression (GAMLSS)", "Models mean, spread and skewness at once, and gives the whole distribution for each group.", ["generalised-linear-models"], also=["Distributional and quantile regression"]),
   e("unconditional-quantile-regression", "Gaps along the whole distribution (unconditional quantiles)", "Splits a difference between two groups at the bottom, in the middle and at the top of the outcome.", ["oaxaca-blinder-decomposition"], ["quantile-regression"])),
 s("time-until-an-event", "Time until an event", "When does it happen, and what about people who are not followed to the end?",
   e("survival-curves", "Survival curves and hazards", "Show how people who leave early still count, and how to read survival and hazard."),
   e("discrete-time-survival", "Discrete-time survival models", "Cuts follow-up into years, so that a logistic regression gives the risk for each of them.", ["survival-curves"], ["generalised-linear-models"]),
   e("cox-regression", "Cox regression", "Compares hazards between groups, with age as the clock if needed, and shows when one ratio cannot tell the story.", ["survival-curves"], also=["Survival analysis and competing risks"]),
   e("competing-risks", "Competing risks", "Shows why somebody who dies of another cause is no ordinary missing value.", ["cox-regression"]),
   e("multistate-models", "Multistate models", "Follow people between health, disease and death, and give the chance of every step within a year.", ["competing-risks"], ["counts-and-rates"]),
   e("parametric-survival-models", "Parametric survival models and extrapolation", "Describes survival by a curve that goes on after the last observation, and tests how far to trust it.", ["survival-curves"])),
 s("observations-that-belong-together", "Observations that belong together", "What changes if observations share a person, a place or a time?",
   e("clustered-standard-errors", "Clustered standard errors", "Show why 30 pupils of one class tell less than 30 separate people, and what to do about it."),
   e("fixed-effects-regression", "Fixed effects regression", "Compares people, towns or countries with themselves over time."),
   e("multilevel-models", "Multilevel models", "Separate the variation between places from the variation between the people in them.", also=["Multilevel models for people and places", "Multilevel models with random slopes"]),
   e("growth-curves", "Growth curves", "Describe how people change over time, each with a start and a pace of their own.", ["multilevel-models"]),
   e("population-averaged-models", "Population-averaged models (GEE)", "Describe the average of a population, where multilevel models speak of a person within a place.", ["generalised-linear-models", "clustered-standard-errors"], ["multilevel-models"]),
   e("time-series-regression", "Time series regression", "Says how many deaths or purchases to expect in a month, from trend, season and the months before.", after=["counts-and-rates"]),
   e("spatial-dependence", "Spatial dependence between areas", "Measures whether neighbouring areas resemble each other, and what this does to a regression.", after=["multilevel-models"])),
 s("building-and-checking-a-model", "Building and checking a model", "Which variables belong in the model, and how far can its result be trusted?",
   e("variable-selection", "Automatic variable selection", "Shows why a computer that picks variables finds too much and is too sure of it.", after=["purpose-of-a-regression"]),
   e("checking-a-regression", "Checking a regression model", "Compares the data with what the model would produce, and finds the people who carry the result.", ["generalised-linear-models"]),
   e("bootstrap", "The bootstrap", "Gives an interval for most numbers by drawing new samples from the data, and shows when this fails."),
   e("specification-curve", "Specification curves", "Run all defensible versions of an analysis, and show whether the result hangs on one of them.", after=["choosing-confounders"]))]}
# Changes in other areas that follow from the two reviews
def elsewhere(t):
    for a in t["areas"]:
        for sec in a["sections"]:
            for p in sec["primers"]:
                p["builds_on"] = [{"survival-analysis": "cox-regression"}.get(b, b) for b in p["builds_on"]]
                if p["id"] == "time-varying-confounding": p["builds_on"] = ["causal-diagrams"]; p["after"] = ["social-position-in-causal-diagrams", "causation-selection-and-common-causes"]
                if p["id"] == "tracking-of-health-behaviours": p["after"] = ["regression-to-the-mean"]
                if p["id"] == "long-arm-of-childhood": p["after"] = ["critical-periods-and-accumulation", "controlled-direct-effects"]
NEXT_SWAP = {"inverse-probability-weighting": ["estimands", "propensity-scores", "inverse-probability-weighting"], "difference-in-differences": ["regression-to-the-mean", "difference-in-differences"]}
if __name__ == "__main__":
    t = json.load(open(P)); old = {p["id"]: p for a in t["areas"] for sec in a["sections"] for p in sec["primers"]}
    for k, a in enumerate(t["areas"]):
        if a["id"] == "causal-inference": t["areas"][k] = causal
        if a["id"] == "regression-modelling": t["areas"][k] = regression
    elsewhere(t); t["next"] = [y for x in t["next"] for y in NEXT_SWAP.get(x, [x])]
    json.dump(t, open("tree_proposal.json", "w"), ensure_ascii=False, indent=2)
    for a in (causal, regression):
        ids = [p["id"] for sec in a["sections"] for p in sec["primers"]]
        print(a["title"], len(a["sections"]), "sections", len(ids), "primers;", "new:", sum(i not in old for i in ids), "| sizes", [len(sec["primers"]) for sec in a["sections"]])
        for sec in a["sections"]:
            if len(sec["question"]) > 120 or len(sec["title"]) > 80: print("TOO LONG", sec["id"], len(sec["question"]))
            for p in sec["primers"]:
                if len(p["why"]) > 200 or len(p["title"]) > 80: print("TOO LONG", p["id"], len(p["title"]), len(p["why"]))
    ids = {p["id"] for a in t["areas"] for sec in a["sections"] for p in sec["primers"]}
    print("gone:", [i for i in old if i not in ids]); every = [p["id"] for a in t["areas"] for sec in a["sections"] for p in sec["primers"]]; print("double:", {i for i in every if every.count(i) > 1})
    print("unknown:", {b for a in t["areas"] for sec in a["sections"] for p in sec["primers"] for b in p["builds_on"] + p.get("after", []) if b not in ids})
