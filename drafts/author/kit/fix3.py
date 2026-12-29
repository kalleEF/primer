import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/kitagawa-decomposition"; P = "/home/claude/work/v16/p/kit/"
edit(D + "/case.md", [
 ("Two groups are enough here for a simple reason: from 37 weeks on, the death rates of the single weeks lie close together. Many births moved from one of these weeks to another, but this hardly counts. If the rates within a group differ much, you need finer ones.",
  "The two groups come this close by luck. Inside both of them, births moved as well. Before 37 weeks, they moved towards earlier weeks, which is worth +0.05 per 1,000. From 37 weeks on, the new mix of the weeks is worth −0.04. The two cancel each other out. In the first group, the death rates run from 884 per 1,000 at 22 weeks to 7 at 36 weeks. If rates differ this much within a group, a report needs the finer ones."),
])
edit(D + "/explainer.md", [
 ("Which question do the 4 points answer, and which one the 8?", "With the rates of B as weights, the composition part is 4 points, with the rates of A it is 8 points. Which question does each of the two numbers answer?"),
 ("In both questions, everybody keeps the rate of the own region.", "In both questions, everybody keeps the rate of their own region."),
])
edit(D + "/practice/practice.Rmd", [
 ("The practice takes about 40 minutes.", "The practice takes about 45 minutes."),
 ("The broad group \"all others\" changed inside: fewer people with primary, more with secondary education.", "The broad group \"all others\" changed inside. As a share of this group, primary education fell from 22 to 12 per cent, and secondary education rose from 38 to 43."),
 ('''Then look at the rates of each group, and write two sentences for a report before you open the explanation. They should give both parts in points, avoid percentages of the gap, and claim no cause.
''', '''Then look at the rates of each group.

How sure is the whole gap? Use the function `split_gap()` from the step "How sure are the parts?" with 200 new samples, and store the two limits of the whole gap in `village_limits`.

At last, write two sentences for a report before you open the explanation. They should give both parts in points, avoid percentages of the gap, and claim no cause.
'''),
 ("village_composition <- NULL\nvillage_rates <- NULL\n____\n", "village_composition <- NULL\nvillage_rates <- NULL\n____\n\n# Limits of the whole gap from new samples\nvillage_limits <- NULL\n____\n"),
])
edit(D + "/practice/solutions.R", [("c(composition = village_composition, rates = village_rates)", '''c(composition = village_composition, rates = village_rates)

# split_gap() takes the second minus the first population, so the villages are the second one
both_places <- poland[year == 2015 & place %in% c("village", "large city"), .(
  population = fifelse(place == "village", "second", "first"), education, smokes, weight)]
split_gap(both_places)

# Limits of the whole gap from 200 new samples
set.seed(1)
village_draws <- replicate(200, split_gap(
  both_places[, .SD[sample(.N, replace = TRUE)], by = population]))
village_limits <- quantile(village_draws["total", ], probs = c(0.025, 0.975))
village_limits''')])
edit(D + "/practice/second_route.R", [
 ("# All values in the order of the tasks\nresults <- data.table(\n", '''# Limits of the whole gap: variance of two weighted shares from the influence of each person
variance <- function(d) {
  p <- sum(d$weight * d$smokes) / sum(d$weight)
  influence <- d$weight * (d$smokes - p) / sum(d$weight)
  nrow(d) / (nrow(d) - 1) * sum(influence^2)
}
error <- 100 * sqrt(variance(last[last$place == "village", ]) +
  variance(last[last$place == "large city", ]))
limits <- village[["composition"]] + village[["rates"]] + c(-1.96, 1.96) * error

# All values in the order of the tasks
results <- data.table(
'''),
 ('"village", "village"),\n', '"village", "village",\n    "village", "village"),\n'),
 ('"Rate part, village minus large city"),', '"Rate part, village minus large city", "Lower limit of the whole gap",\n    "Upper limit of the whole gap"),'),
 ('village[["composition"]], village[["rates"]])', 'village[["composition"]], village[["rates"]], limits)'),
])
edit(D + "/sheet.md", [
 ("stopifnot(!anyNA(dt), all(table(dt$group, dt$population) > 0))\n", "stopifnot(!anyNA(dt), all(table(dt$group, dt$population) > 0))\n# Rates of every group: look at them, and print them in the appendix\ndt[, .(rate = weighted.mean(outcome, weight)), keyby = .(group, population)]\n"),
 ("and the appendix shows other weights.", "and the appendix shows the shares and rates of all groups and other weights."),
])
edit(D + "/tutor.md", [
 (" This is the smoking epidemic at work.", ""),
 ("The whole gap of 2.2 points is uncertain (−0.3 to 4.8), both parts are clear.", "The whole gap of 2.2 points is uncertain (limits about −0.3 and 4.8, a little different with every seed), both parts are clear. If the limits have the opposite signs, the places stand the other way round in `population`."),
])
t = open(P + "toy.html").read()
for a, b in [('labels: ["Its own"] }', 'labels: ["A as it is"] }'), ('labels: ["That of B", "Its own"] }', 'labels: ["A mixed like B", "A as it is"] }'), ('labels: ["Rates of B"] }', 'labels: ["Weights of B"] }'), ('labels: ["Rates of A", "Rates of B"] }', 'labels: ["Weights of A", "Weights of B"] }'),
             ('  map.dot(state.sB, values.rateB, "dot other");\n  map.dot(state.sA, values.rateA, "dot");\n', '''  // The earlier place of city A, if it has moved, as a pale dot
  if (view.other && view.other.sA !== state.sA) map.dot(view.other.sA, toyModel.compute(view.other).rateA, "dot earlier");
  map.dot(state.sB, values.rateB, "dot b");
  map.dot(state.sA, values.rateA, "dot");
'''),
             ('.whole { fill: var(--ink-soft); opacity: 0.35; }\n', '.whole { fill: var(--ink-soft); opacity: 0.35; }\n.dot.b { fill: var(--ink-soft); }\n.dot.earlier { opacity: 0.35; }\n'),
             ("Drag a dot along its line, or use the fields. In the experiments, the cities have other numbers.", "Drag a dot along its line, or use the fields. In the experiments, the cities have other numbers, and a pale dot marks the earlier place of city A.")]:
    assert t.count(a) == 1, a; t = t.replace(a, b)
open(P + "toy.html", "w").write(t)
edit(P + "build.py", [
 ('(-0.08068031, "This is the share. Multiply it by 100 for percentage points.")])],\n  "The gap of 2.2 points', '''(-0.08068031, "This is the share. Multiply it by 100 for percentage points.")]),
   c("Lower limit of the whole gap", "village_limits[[1]]", "two numbers in `village_limits`, in percentage points", -0.33, 0.9, [(8.8, "This is the interval of the composition part. Take the row total."), (-11, "This is the interval of the rate part. Take the row total."), (-4.8, "Large city minus village. The villages have to be the second population.")]),
   c("Upper limit of the whole gap", "village_limits[[2]]", "two numbers in `village_limits`, in percentage points", 4.75, 0.9, [(11.6, "This is the interval of the composition part. Take the row total."), (-5.3, "This is the interval of the rate part. Take the row total."), (0.33, "Large city minus village. The villages have to be the second population.")])],
  "The gap of 2.2 points'''),
 ("The script for own data gives the intervals: −0.3 to 4.8 for the whole gap, so chance could explain it, but 8.8 to 11.6 and −11.0 to −5.3 for the parts.", "The whole gap is uncertain: its interval runs from about −0.3 to 4.8, so chance could explain it. Both parts are clear, with intervals from about 8.8 to 11.6 and from −11.0 to −5.3."),
 ("The original article of 1955 was not read. Its formula follows two later articles that were read in full.", "The original article of 1955 was not read. An open copy is a scan without text, and its server did not answer. The formula follows two later articles that were read in full."),
 ("The two rows of the real-world example with births before and from 37 weeks on were calculated from the published table by week.", "The two rows of the real-world example with births before and from 37 weeks on, and the shifts inside these groups, were calculated from the published table by week."),
])
