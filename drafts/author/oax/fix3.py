import sys, re, json; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
from fractions import Fraction as F
D = "/home/claude/work/v16/draft/oaxaca-blinder-decomposition/"; P = "/home/claude/work/v16/p/oax/"
edit(P + "toy.html", [
 ('"Each line is the regression of one group, and the dot on it shows the average income and the average score. The numbers are invented. The blue bar is the composition part: it shows how much the dashed line rises between the two incomes. The dark bar is the remaining part, the distance between the lines."',
  '"Each line is the regression of one group. The dot on it shows the average income and the average score: an open dot for the single parents, a filled one for the couples. The numbers are invented, and the start shows the families of the explainer. The dashed line is the average of both lines."'),
 ('"The bars on the right show both parts, and the two rows into which software splits the remaining part. Drag a dot along its line, or use the fields."',
  '"The thick bar straight below or above the dot of the couples is the composition part: so much does the dashed line rise between the two incomes. The thick bar from one line to the other is the remaining part. The second figure shows both parts again, and the two rows into which software splits the remaining part. Drag a dot along its line, or use the fields."'),
 ("const CROSS = {", "const OTHERS = { xS: 1.2, hS: 60, bS: 7, xC: 2.6, hC: 64, bC: 3, ref: 0, zero: 0 };\nconst CROSS = {"),
 ("""    text: "Single parents have 1,600 euros a month, couples 2,800. The gap is 10 points. Now a thought experiment: single parents get the income of the couples and stay on their own line.",
    question: "How many points of the gap remain?",
    options: ["None, because the incomes are equal", "2.8 points, the distance between the lines at 2,800 euros", "4 points, the remaining part from before"],
    correct: 1,
    button: "Give them 2,800 euros",
    before: { now: { ...START }, labels: ["1,600 euros"] },
    after: { now: { ...START, xS: 2.8 }, other: { ...START }, labels: ["2,800 euros", "1,600 euros"] },
    explanation: [
      "On their own line, 1,200 euros are worth 1.2 × 6 = 7.2 points. Single parents reach 67.2, and 2.8 points remain.",
      "The remaining part of 4 points belongs to another income, the average of both groups. The lines are not parallel, so their distance depends on where you measure it. This is the reason why the choice of the coefficients matters.",
    ],""",
  """    text: "In another town, single parents have 1,200 euros a month, couples 2,600. The gap is 11.4 points. With average coefficients, 7.0 points belong to the composition part and 4.4 remain. Now a thought experiment: the couples get the income of the single parents and stay on their own line.",
    question: "How large is the gap then?",
    options: ["Smaller than 4.4 points, because couples lose much with less money", "4.4 points, the remaining part from before", "Larger than 4.4 points, because the line of the couples is flat"],
    correct: 2,
    button: "Give the couples 1,200 euros",
    before: { now: { ...OTHERS }, labels: ["2,600 euros"] },
    after: { now: { ...OTHERS, xC: 1.2 }, other: { ...OTHERS }, labels: ["1,200 euros", "2,600 euros"] },
    explanation: [
      "On their own line, 1,400 euros are worth only 1.4 × 3 = 4.2 points. Couples fall from 65.8 to 61.6, and 7.2 points remain.",
      "The remaining part of 4.4 points belongs to another income, the average of both groups. The lines are not parallel, so their distance depends on where you measure it. Therefore each choice of the coefficients gives other parts.",
    ],"""),
 ("""    text: "Software splits the remaining part into a row for the level, +8.4, and a row for the slope of income, −4.4. Now we count the income from 1,500 euros on: 1,600 euros become 100. Nobody has more or less money than before.",""",
  """    text: "The same town. Software splits the remaining part into a row for the level, +12.0, and a row for the slope of income, −7.6. Now we count the income from 1,500 euros on: 1,600 euros become 100. Nobody has more or less money than before.","""),
 ("""    before: { now: { ...START }, labels: ["From 0"] },
    after: { now: { ...START, zero: 1.5 }, other: { ...START }, labels: ["From 1,500", "From 0"] },""",
  """    before: { now: { ...OTHERS }, labels: ["From 0"] },
    after: { now: { ...OTHERS, zero: 1.5 }, other: { ...OTHERS }, labels: ["From 1,500", "From 0"] },"""),
 ("At 0 euros, the lines are 8.4 points apart, at 1,500 euros 5.4. The row of the slope takes the difference, −1.4 in place of −4.4. Their sum stays at 4.0.", "At 0 euros, the lines are 12.0 points apart, at 1,500 euros 6.0. The row of the slope takes the difference, −1.6 in place of −7.6. Their sum stays at 4.4."),
 ('label: "Income, single"', 'label: "Income in 1,000 euros, single"'), ('label: "Income, couples"', 'label: "Income in 1,000 euros, couples"'), ('label: "Count from"', 'label: "Count the income from"'),
 ('{ key: "bC", label: "Couples"', '{ key: "bC", label: "Points per 1,000 euros, couples"'), ('label: "Couples at 2,000 euros"', 'label: "Score at 2,000 euros, couples"'),
 ('<span><svg viewBox="0 0 30 8" aria-hidden="true"><path class="one" d="M0 4H30"/></svg>single parents</span>', '<span><svg viewBox="0 0 30 8" aria-hidden="true"><path class="one" d="M0 4H30"/><circle class="open" cx="15" cy="4" r="3"/></svg>single parents</span>'),
 ('<span><svg viewBox="0 0 30 8" aria-hidden="true"><path class="two" d="M0 4H30"/></svg>couples</span>', '<span><svg viewBox="0 0 30 8" aria-hidden="true"><path class="two" d="M0 4H30"/><circle class="full" cx="15" cy="4" r="3.4"/></svg>couples</span>'),
 (".middle {", ".names .open { fill: var(--surface, Canvas); stroke: var(--ink-soft); stroke-width: 1.4; }\n.names .full { fill: var(--mark); }\n.middle {"),
 ("Two things make the choice important: how far the incomes lie apart, and how different the slopes are.", "Two things count: how far the incomes lie apart, and how different the slopes are."),
])
edit(D + "toy/toy.R", [
 ('case = c("default", "same income", "zero at 1.5", "crossing lines",', 'case = c("default", "other groups", "same income", "zero at 1.5", "crossing lines",'),
 ("xS = c(1.6, 2.8, 1.6, 1.6, 1.0, 1.6, 1.6, 1.6, 1.6, 1.6),\n  hS = 62.4,\n  bS = c(6, 6, 6, 8, 8, 6, 6, 6, 9, 6),\n  xC = c(2.8, 2.8, 2.8, 2.8, 1.0, 2.8, 2.8, 2.8, 2.8, 1.4),\n  hC = c(66.8, 66.8, 66.8, 63.6, 63.6, 66.8, 66.8, 66.8, 66.8, 66.8),\n  bC = c(4, 4, 4, 2, 2, 4, 4, 4, 4, 4),\n  ref = c(0, 0, 0, 0, 0, 1, 2, 0, 1, 0),\n  zero = c(0, 0, 1.5, 0, 0, 0, 0, 2.2, 0, 0)",
  "xS = c(1.6, 1.2, 1.2, 1.2, 1.6, 1.0, 1.6, 1.6, 1.6, 1.6, 1.6),\n  hS = c(62.4, 60, 60, 60, 62.4, 62.4, 62.4, 62.4, 62.4, 62.4, 62.4),\n  bS = c(6, 7, 7, 7, 8, 8, 6, 6, 6, 9, 6),\n  xC = c(2.8, 2.6, 1.2, 2.6, 2.8, 1.0, 2.8, 2.8, 2.8, 2.8, 1.4),\n  hC = c(66.8, 64, 64, 64, 63.6, 63.6, 66.8, 66.8, 66.8, 66.8, 66.8),\n  bC = c(4, 3, 3, 3, 2, 2, 4, 4, 4, 4, 4),\n  ref = c(0, 0, 0, 0, 0, 0, 1, 2, 0, 1, 0),\n  zero = c(0, 0, 0, 1.5, 0, 0, 0, 0, 2.2, 0, 0)"),
])
r = json.load(open(D + "toy/reference.json"))
def vals(s):
    f = {k: F(str(v)) for k, v in s.items()}; two = F(2)
    A = f["hS"] + f["bS"] * (f["xS"] - two); B = f["hC"] + f["bC"] * (f["xC"] - two); gap = B - A; c = int(f["ref"])
    comp = (f["xC"] - f["xS"]) * [(f["bS"] + f["bC"]) / 2, f["bS"], f["bC"]][c]; place = [(f["xS"] + f["xC"]) / 2, f["xC"], f["xS"]][c]
    level = f["hC"] + f["bC"] * (f["zero"] - 2) - (f["hS"] + f["bS"] * (f["zero"] - 2)); slope = (f["bC"] - f["bS"]) * (place - f["zero"])
    assert level + slope == gap - comp
    return {k: float(v) for k, v in dict(single=A, couples=B, gap=gap, composition=comp, remaining=gap - comp, level=level, slope=slope).items()}
O = dict(xS=1.2, hS=60, bS=7, xC=2.6, hC=64, bC=3, ref=0, zero=0)
out = []
for c in r["cases"]:
    if c["case"] == "same income":
        for n, s in (("other groups", O), ("same income", {**O, "xC": 1.2})): out.append(dict(case=n, state=s, values=vals(s))); print(out[-1])
    elif c["case"] == "zero at 1.5": s = {**O, "zero": 1.5}; out.append(dict(case=c["case"], state=s, values=vals(s))); print(out[-1])
    else:
        assert all(abs(vals(c["state"])[k] - v) < 1e-9 for k, v in c["values"].items()); out.append(c)
r["cases"] = out; json.dump(r, open(D + "toy/reference.json", "w"), indent=2)
from resolve import resolve
resolve(D, [
 ("F1 F15", "Corrected in the task, its explanation and the briefing: the rows of work are added up (+0.15), and the explanation says why the single rows must not be read."),
 ("F2 F16 F37", "New step \"How sure are the parts?\" with 200 new samples for both sums and for income, explained in words. The last task asks for the interval of the composition part, with two checks."),
 ("F3 F40", "New section \"How sure are the parts?\" in the explainer: what is uncertain, why coefficients vary more, and what the bootstrap does, with a pointer to the practice."),
 ("F4", "Two sentences below the figure explain the dashed line, and the introduction of the toy example says the same."),
 ("F5 F28 F41", "The section on the calculation says why couples come first (more points mean better health), and the practice reminds the reader that the order is the other one there."),
 ("F6 F39", "The rule now names Jann (2008) and his exception for variables with a natural zero, gives the example of income and of a score from 11 to 55, and says that this primer reads the remaining part as a whole."),
 ("F7 F29", "New checks on another zero and on a press text with three mistakes. The tables and lists of three sections now have a sentence before them."),
 ("F8 F30", "Sandra Chyderiotis and colleagues (2020) are named in the text, and the primer on causal questions is linked."),
 ("F9 F32", "Experiments 1 and 2 use two other groups (1,200 and 2,600 euros, slopes 7 and 3), and the first one asks for the couples in place of the single parents."),
 ("F10", "All sliders and fields name the quantity and its unit."),
 ("F11 F25", "The section on the code explains .SD, .SDcols and %like%."),
 ("F12", "The script for own data adds up the columns of each variable inside every new sample and prints the interval of the sum."),
 ("F13 F22 F52", "\"Matters\" was replaced in all four places and in Q9: distress differs more by income, or the line is steeper."),
 ("F14 F20 F49", "The sheet has a function of the row numbers, 500 new samples and the table with limits, ready to copy."),
 ("F17", "The plot now uses line types and symbols (solid and filled for the unemployed, dashed and open for the employed) and no colours."),
 ("F18", "The introduction describes both bars by their place."),
 ("F19", "The sheet has the question behind each choice of the coefficients in one line."),
 ("F21", "The sheet now says that the version with logistic regression suits outcomes that are rare or very frequent, and the explainer gives the reason."),
 ("F23", "The task on women and men now belongs to G1. G4 is practised in the quiz and with the two press texts in explainer and case."),
 ("F24", "New step with income alone: three plain lines for the difference, the average slope and both parts (−0.84 × −0.40 = 0.34), before the function."),
 ("F26", "The last hints describe the step in words and leave the code to the solution."),
 ("F27 F47", "The link now leads to C7. The sentence on the crisis was removed."),
 ("F31", "The names above the figure show the open and the filled dot of the groups, and the introduction explains them. The squares of the legend stand for the states."),
 ("F33", "The right options were shortened. In at most two questions, the right one is still the longest."),
 ("F34 F45", "The question now says: women earn 20 per cent less, and 9 of these 20 points remain."),
 ("F35", "New check on the pooled regression, with the words of the authors and what they most likely mean (new statement C22)."),
 ("F36", "The text names cannabis first, then money, alcohol and parents who smoke, and gives both ranges: 29 to 51 per cent, and 18 to 35 without cannabis and alcohol. C2 has all numbers."),
 ("F38", "The condition of average coefficients was added in the text and in C4."),
 ("F42", "A paragraph below the table explains why the numbers cannot be log odds."),
 ("F43", "The answer names the contradiction between the text and the table of the article, and the question speaks of the education at this age for women and men together."),
 ("F44", "The limits of the case name the rows that the article marks, say that savings are not among them, and give the number of 172 unemployed women (new statement C23)."),
 ("F46", "All expected values were calculated again from the present file with the second route."),
 ("F48", "The section on the data and the open points say that the income is not adjusted for the size of the household."),
 ("F50", "The briefing says \"usually lies between\" and names the exception."),
 ("F51", "The format knows full text, abstract and calculation as basis. That four sources were read in parts stands in the list of sources and in the open points. The article of Jann could not be opened in full again."),
])
