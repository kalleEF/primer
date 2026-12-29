import sys, re; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
from resolve import resolve
D = "/home/claude/work/v16/draft/age-standardisation/"; P = "/home/claude/work/v16/p/std/"
edit(D + "practice/second_route.R", [
 ("rbind(\"1969\" = both(1969), \"2003\" = both(2003))\n", "rbind(\"1969\" = both(1969), \"2003\" = both(2003))\n\n# Lower limit of the ratio: the variance of a sum of independent Poisson numbers, with matrices\nw <- shares[, \"world_2026\"]\nvariance <- 1e10 * colSums(w^2 * deaths / people^2)\nrelative <- variance / standardised[\"world_2026\", names(variance)]^2\nratio <- standardised[\"world_2026\", \"men\"] / standardised[\"world_2026\", \"women\"]\nlower <- exp(log(ratio) - 1.96 * sqrt(sum(relative)))\n"),
 ('task = c(rep("women-men", 3),', 'task = c(rep("women-men", 4),'),
 ('"Ratio of men to women",\n', '"Ratio of men to women",\n    "Lower limit of the ratio",\n'),
 ('    standardised["world_2026", "men"] / standardised["world_2026", "women"],\n\n', '    ratio, lower,\n\n'),
])
edit(D + "practice/sheet_test.R", [
 ('"ratio of women to men", "SMR of the last group with the rates of the first"),', '"ratio of women to men", "SMR of the last group with the rates of the first",\n    "lower limit of the rate, men"),'),
 ('value = c(rates$rate, rates$se[2], rates$ratio[2], smr),', 'value = c(rates$rate, rates$se[2], rates$ratio[2], o / e, rates$lower[1]),'),
 ('    sum(events[, "women"]) / sum(people[, "women"] * events[, "men"] / people[, "men"]))\n', '    sum(events[, "women"]) / sum(people[, "women"] * events[, "men"] / people[, "men"]),\n\n    # Dobson: exact limit of the number of deaths, moved to the scale of the rate\n    second[["men"]] + second_se[["men"]] / sqrt(sum(events[, "men"])) *\n      (poisson.test(sum(events[, "men"]))$conf.int[1] - sum(events[, "men"])))\n'),
])
edit(P + "toy.html", [
 ("\"Each town has two rectangles:", "\"At the start, town A is the university town of the explainer and town B the seaside town. Each town has two rectangles:"),
 ("Drag the border between the rectangles to change the ages.\"", "Drag the border between the rectangles to change the ages. In the experiments, the towns get other numbers, and dashed outlines show an earlier state.\""),
 ("const CROSSING = {", "const HILLS = { a: 15, b: 35, s: 30, youngA: 3, oldA: 40, youngB: 2, oldB: 36 };\nconst CROSSING = {"),
 ("""    title: "The same ages",
    text: "Town A has more deaths at each age than town B. Yet its crude rate is only half as high, because just 10 of 100 residents are 65 or older, against 30 in town B.",
    question: "Now both towns get the ages of the country, with 20 of 100 residents aged 65 or older. What happens?",
    options: ["The gap becomes smaller, and town B still has the higher rate", "The order turns round, and town A has the higher rate", "Nothing, because the rates at each age stay the same"],
    correct: 1,""",
  """    title: "Where does the ratio land?",
    text: "Two other towns. Under 65, the death rate of town A is 1.50 times that of town B (3 against 2 per 1,000), and from 65 on 1.11 times (40 against 36). The crude rate of A is still the lower one, 8.6 against 13.9, because fewer of its residents are 65 or older.",
    question: "Both towns get the same ages, with 30 of 100 residents aged 65 or older. Where does the ratio of the standardised rates land?",
    options: ["Below 1, because the crude rate of A is lower", "Between 1.11 and 1.50, close to 1.11", "Between 1.11 and 1.50, close to 1.50"],
    correct: 1,"""),
 ("before: { now: { ...START, same: 0 }, labels: [\"Own ages\"] },\n    after: { now: { ...START, same: 1 }, other: { ...START, same: 0 }, labels: [\"Same ages\", \"Own ages\"] },", "before: { now: { ...HILLS, same: 0 }, labels: [\"Own ages\"] },\n    after: { now: { ...HILLS, same: 1 }, labels: [\"Same ages\"] },"),
 ("\"Town A has the higher rate at both ages, so it also has the higher average as soon as the widths are equal: 11.6 against 9.8 deaths per 1,000. The ratio goes from 0.48 to 1.18.\",\n      \"The heights have not changed. Standardisation only touches the widths. It answers the question of what would happen if both towns had the same residents by age.\"",
  "\"With the same widths, the averages are 14.1 and 12.2 deaths per 1,000, a ratio of 1.16. Town A has the higher rate at both ages, so it also has the higher average.\",\n      \"The ratio is a mixture of 1.50 and 1.11. Most deaths happen from 65 on, so this age has most of the weight. The larger relative gap among younger residents can hardly be seen in the one number.\""),
 ("text: \"Here, the rates cross. Under 65, town A is safer (1 against 4 deaths per 1,000). From 65 on, town B is (40 against 60).", "text: \"Here, the rates cross. Under 65, town A has the lower one (1 against 4 deaths per 1,000), from 65 on town B (60 against 40)."),
 ("because deaths are more frequent among the old, and they now count three times as much.", "because deaths are more frequent from 65 on, and this age now counts three times as much."),
 ("after: { now: { ...DOUBLE, same: 1 }, other: { ...DOUBLE, same: 0 }, labels: [\"Same ages\", \"Own ages\"] },", "after: { now: { ...DOUBLE, same: 1 }, labels: [\"Same ages\"] },"),
 ("How many old residents does town B need for it?", "How many residents of 65 and older does town B need for it?"),
 ("Two equal crude rates can hide that one town is more dangerous at every age.", "Two equal crude rates can hide that one town has the higher rate at every age."),
 ("text: \"Let the rates cross: town A is safer under 65, and town B from 65 on.", "text: \"Let the rates cross: town A has the lower rate under 65, and town B from 65 on."),
 ('label: "Deaths per 1,000 under 65, town A"', 'label: "Deaths per 1,000, A under 65"'), ('label: "From 65 on, town A"', 'label: "Deaths per 1,000, A from 65 on"'),
 ('label: "Under 65, town B"', 'label: "Deaths per 1,000, B under 65"'), ('label: "From 65 on, town B"', 'label: "Deaths per 1,000, B from 65 on"'),
 ('label: "65 or older in town A"', 'label: "Residents of 65 and older, A"'), ('label: "65 or older in town B"', 'label: "Residents of 65 and older, B"'), ('label: "65 or older in the standard"', 'label: "65 and older in the standard"'),
 ("  box(100 - share, 100, old, \"old\");\n", "  box(100 - share, 100, old, \"old\");\n  // The earlier width as a dashed outline\n  const earlier = other ? (other.same ? other.s : other[key]) : share;\n  if (Math.abs(earlier - share) > 0.5) figure.line([[100 - earlier, 0], [100 - earlier, old], [100, old]], \"earlier\");\n"),
])
t = open(P + "toy.html").read(); t = t.replace("<!--@ style -->\n", "<!--@ style -->\n.earlier { fill: none; stroke: var(--ink); stroke-width: 1.6; stroke-dasharray: 5 4; }\n", 1); open(P + "toy.html", "w").write(t)
# reference cases of the new experiment
import json
ref = json.load(open(D + "toy/reference.json")); print([c["case"] for c in ref["cases"]], ref["cases"][0])
