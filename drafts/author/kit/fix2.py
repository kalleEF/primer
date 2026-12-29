import sys, re, json; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/kitagawa-decomposition/"; P = "/home/claude/work/v16/p/kit/"
edit(P + "build.py", [
 ('and all characteristics are groups, a Kitagawa decomposition and an Oaxaca-Blinder decomposition with a linear model give the same result.', 'and all characteristics are groups, a Kitagawa decomposition and an Oaxaca-Blinder decomposition with a linear model give the same result, provided that both use the same weights.'),
 ('to 4.92 in 2013, by 0.80."', 'to 4.92 in 2013, by 0.80. The rates of all live births were 6.75 and 5.96."'),
 ('[("S1", "Results, first paragraph, and Table 1")])', '[("S1", "Results, first paragraph, Table 1 and Introduction, first paragraph")])'),
 ('445,499 of 4,304,549 births in 2007 and 373,674 of 3,924,071 in 2013.', '445,492 of 4,304,549 births in 2007 and 373,673 of 3,924,071 in 2013.'),
 ('In the version with two parts, averages of both populations are the weights. In the version with three parts, the interaction of both differences stands alone.', 'In her version with two parts, averages of both populations are the weights. In her version with three parts, the interaction of both differences stands alone.'),
 # Q1
 ('("4 of the 5 deaths go along with the older patients of A. At the same age, 1 remains.", True,', '("4 of the 5 deaths go along with the higher ages in A.", True,'),
 ('("4 of the 5 deaths go along with worse care in A.", False,', '("4 of the 5 deaths go along with worse care of the patients in A.", False,'),
 ('("1 of the 5 deaths goes along with the older patients of A.", False,', '("1 of the 5 deaths goes along with the higher ages in A.", False,'),
 # Q2
 ('Of the shift workers, 40 per cent (A) and 36 per cent (B) sleep badly, of the day workers 20 and 16 per cent.', 'Of the shift workers, 44 per cent (A) and 36 per cent (B) sleep badly, of the day workers 20 and 16 per cent.'),
 ('with averages as weights? Give percentage points.", 8, 0.06, 1,\n  [(12, "This is the whole difference, 34 − 22 per cent."),\n   (4, "This is the rate part. For the composition part, multiply the differences of the shares by the average rates."),\n   (15.2, "This is the row of the shift workers alone. Add the row of the day workers, whose share is 40 points lower in A.")],',
  'with averages as weights? Give percentage points with one decimal.", 8.8, 0.06, 1,\n  [(14.8, "This is the whole difference, 36.8 − 22.0 per cent."),\n   (6, "This is the rate part. For the composition part, multiply the differences of the shares by the average rates."),\n   (9.6, "This uses the rates of factory A alone. Take the average of both factories."),\n   (8, "This uses the rates of factory B alone. Take the average of both factories."),\n   (16, "This is the row of the shift workers alone. Add the row of the day workers, whose share is 40 points lower in A.")],'),
 ('"The average rates are 38 per cent for shift and 18 per cent for day work."]', '"Calculate the average rate of each group first, then multiply it by the difference of the shares."]'),
 ('"Shift workers: +0.40 × 38 = 15.2. Day workers: −0.40 × 18 = −7.2. Together 8.0 points. The rate part is 4 × 0.5 + 4 × 0.5 = 4.0 points. The factories have 34 and 22 per cent, and 8 + 4 = 12."', '"The average rates are 40 per cent for shift and 18 per cent for day work. Shift workers: +0.40 × 40 = 16.0. Day workers: −0.40 × 18 = −7.2. Together 8.8 points. The rate part is 8 × 0.5 + 4 × 0.5 = 6.0 points. The factories have 36.8 and 22.0 per cent, and 8.8 + 6.0 = 14.8."'),
 # Q3
 ('("Region A has more unemployed people, and at the same work status fewer people with depression.", True,', '("A has more unemployed people, and less depression at the same work status.", True,'),
 ('("The calculation is wrong, because there is no difference to decompose.", False,', '("The calculation is wrong, because without a gap there is nothing to decompose.", False,'),
 # Q4
 ('("If the gap between the groups is equally large in A and in B", True, "Yes. Then the two lines are parallel, and a shift of the shares is worth the same everywhere."),', '("If the groups lie equally far apart in A and B", True, "Yes. Then a shift of the shares is worth the same number of points everywhere."),'),
 ('("If both populations have the same total rate", False,', '("If both populations have the same rate in total", False,'),
 ('("If both populations are equally large", False,', '("If both populations have equally many members", False,'),
 ('"Think of the picture with two lines. When is it the same to walk along one or the other?"', '"With two groups, the composition part is the difference of the shares times the gap between the groups. Whose gap do you take?"'),
 # Q6
 ('"In 2005, 60 per cent of the people in a town had a physically hard job, in 2020 40 per cent. Heavy back pain fell from 30 to 25 per cent among them, and from 10 to 5 per cent among all others. How large is the rate part of the change, 2020 minus 2005, with averages as weights? Give percentage points with the sign.", -5, 0.06, 1,\n  [(-4, "This is the composition part: −0.2 × 27.5 + 0.2 × 7.5."),\n   (-9, "This is the whole change, from 22 to 13 per cent."),\n   (5, "Mind the sign: 2020 minus 2005. The rates have fallen."),\n   (-10, "You added the changes of both groups. Each one counts with the average share of its group.")],\n  ["What are the average shares of both groups?", "Both rates have changed by −5 points. Multiply by the average shares, and add up."],\n  "Both rates fell by 5 points, and the average shares are 50 per cent each: −5 × 0.5 − 5 × 0.5 = −5.0 points. The composition part is −4.0. Together, they give −9 points, from 22 to 13 per cent.",',
  '"In a hospital, 20 per cent of the mothers were 35 or older in 2008, and 40 per cent in 2022. Caesarean sections fell from 40 to 36 per cent of the births among them, and from 25 to 19 per cent among younger mothers. How large is the rate part of the change, 2022 minus 2008, with averages as weights? Give percentage points with the sign and one decimal.", -5.4, 0.06, 1,\n  [(3.2, "This is the composition part: 0.2 × 38 − 0.2 × 22."),\n   (-2.2, "This is the whole change, from 28.0 to 25.8 per cent."),\n   (5.4, "Mind the sign: 2022 minus 2008. The rates have fallen."),\n   (-5, "This gives both groups the same weight. Each one counts with its average share."),\n   (-10, "You added the changes of both groups. Each one counts with the average share of its group.")],\n  ["What are the average shares of both groups?", "Multiply the change of each rate by the average share of its group, and add up."],\n  "The average shares are 30 and 70 per cent: −4 × 0.3 − 6 × 0.7 = −1.2 − 4.2 = −5.4 points. The composition part is +3.2, because there are more older mothers. Together, they give −2.2 points, from 28.0 to 25.8 per cent. The total hides that caesarean sections became much rarer at the same age.",'),
 # Q8
 ('("Within the two broad levels, the countries have different mixes, and the coarse groups count this as a difference of rates.", True,', '("Within the two broad levels, the countries have different mixes.", True,'),
 # Q9
 ('("Of the 10 points, 3 go along with the higher education of the population, and 7 with less smoking at the same education.", True,', '("3 of the 10 points go along with higher education, 7 remain at the same education.", True,'),
 # Q10
 ('For the difference between two regions of 16 points, the composition part is 8 with the rates of region A, 4 with those of region B, and 6 with the average. A colleague reports only the 8. Say which question the 8 and the 4 answer, why they differ, and what you would write in the report.', 'Two regions differ by 8 points. The composition part is 7 with the rates of region A, 1 with those of region B, and 4 with the average. A colleague reports only the 7: "Almost the whole gap goes along with education." Say which question the 7 and the 1 answer, why they differ, and what you would write in the report.'),
 ('the 8 say how much A would change with the composition of B, the 4 how much B would change with the composition of A.', 'the 7 say how much A would change with the composition of B, the 1 how much B would change with the composition of A.'),
 ('and to mention the range of 4 to 8.', 'and to show the range of 1 to 7, because the versions lead to different conclusions.'),
 ('"The 8 points say how much lower the rate of A would be if A had the composition of B and kept its own rates. The 4 points say how much higher the rate of B would be with the composition of A. They differ because the groups lie further apart in A, so the same shift matters more there. Without a direction in the question, I would give the average of 6 as the main result and add that other weights give 4 to 8. My colleague should at least say why he chose the rates of A, because this is the version with the largest number."',
  '"The 7 points say how much lower the rate of A would be if A had the composition of B and kept its own rates. The 1 point says how much higher the rate of B would be with the composition of A. They differ because the groups lie much further apart in A, so the same shift of the shares is worth more there. Without a direction in the question, I would give the average of 4 as the main result and add that other weights give 1 to 7. This range is so wide that the sentence of my colleague does not hold: with the rates of B, almost nothing goes along with education."'),
 ('"What would a reader want to know who only sees the 8?"', '"What would a reader want to know who only sees the 7?"'),
 ('If 4 and 8 lead to the same conclusion, one sentence on the range is enough. If they do not, the reader needs both.', 'If all versions lead to the same conclusion, one sentence on the range is enough. Here they do not, so the reader needs both ends.'),
 # Q13 Q14 Q15
 ('("The rate part: it is the difference between two directly standardised rates.", True,', '("The rate part: a difference between two standardised rates", True,'),
 ('("The composition part: it is the difference between two crude rates.", False,', '("The composition part: a difference between two crude rates", False,'),
 ('("Both: they are the two SMRs.", False,', '("Both: one part is the SMR of A, and the other the SMR of B", False,'),
 ('("None: standardisation and decomposition have nothing in common.", False,', '("None: the two methods have nothing in common", False,'),
 ('("Everything that differs between people of the same age group in both populations", True,', '("All differences within the same age group", True,'),
 ('("Everything that differs in the ages", False,', '("All differences between the ages of both sides", False,'),
 ('("Would fewer people be ill if the state built more universities?", False,', '("Would fewer people be ill in ten years if the state built more universities?", False,'),
 ('("How much of a gap would remain if both regions had the same mix of education and kept their rates?", True,', '("How large would a gap be if both regions had the same mix of education?", True,'),
 # tasks
 ('"The first blank is (share_2015 - share_2000) * (rate_2015 + rate_2000) / 2. In the second one, share and rate change places."', '"The step \\"Both parts\\" does the same for women and men together. Only the table has another name."'),
 ('"sum((share_2015 - share_2000) * rate_2000) and the same with rate_2015"', '"The step \\"Other weights\\" shows the expression for everybody."'),
 ('In 2000, women at all levels of education smoked about equally often (23 to 34 per cent), so more education changed little. In 2015, 36 per cent smoked with primary and 13 per cent with tertiary education, so the same change of the mix is worth much more.', 'The shares of women with primary and with tertiary education changed most. In 2000, these two groups smoked about equally often (26 and 23 per cent), so the new mix was worth little. In 2015, it was 36 against 13 per cent, so the same change of the mix is worth much more.'),
 ('"Give the places short names before dcast(), for example fifelse(place == \\"village\\", \\"village\\", \\"city\\"). The columns are then called share_village, share_city, rate_village and rate_city."', '"fifelse() gives the places short names before dcast(). With \\"village\\" and \\"city\\", the columns are called share_village, share_city, rate_village and rate_city."'),
 ('The sentence \\"smoking is slightly more common in villages\\" is true and misses both facts. Since the signs differ, percentages of the gap would make no sense here."', 'The script for own data gives the intervals: −0.3 to 4.8 for the whole gap, so chance could explain it, but 8.8 to 11.6 and −11.0 to −5.3 for the parts. A report could say: \\"Smoking is about equally common in villages and large cities. Villagers have less schooling, which goes along with 10 points more, and at the same level of education, 8 points fewer of them smoke.\\""'),
])
t = open(P + "build.py").read()
i = t.index('p.source("S8"'); j = t.index("\n", i)
t = t[:j + 1] + 'p.source("S9", "methods", False, ["Kitagawa EM"], 1955, "Components of a Difference Between Two Rates", "Journal of the American Statistical Association", 50, 272, "1168-1194", "10.1080/01621459.1955.10501299", "https://doi.org/10.1080/01621459.1955.10501299", open=False, read="not_read", used_for="The original paper of the method. Further reading, it supports no statement.", registry=X)\n' + t[j + 1:]
t = t.replace("The report calls the database public, and everybody may download it free of charge. Source:", "The report and the website call the database public and free of charge, and the author of the R package calls it an open data set. No written licence was found. Source:")
open(P + "build.py", "w").write(t)
k = json.load(open(D + "package.json"))
k["minutes"].update(explainer=26, quiz=28, practice=44)
k["goals"][3]["text"] = "Judge and correct a statement that rests on a decomposition, and tell description from cause."
print(json.dumps(k["open_points"], indent=1, ensure_ascii=False))
json.dump(k, open(D + "package.json", "w"), ensure_ascii=False, indent=2)
edit(P + "toy.html", [
 ("\"Each city is a dot on its line.", "\"At the start, city A is North and city B is South from the explainer. Each city is a dot on its line."),
 ("\"The blue bar is the composition part: it shows how much the dashed line rises on the way from the share of B to the share of A. The dark bar is the rate part, the distance between the two lines. The steps on the right show both again. Drag a dot along its line, or use the fields.\"",
  "\"The dashed line is the average of both lines. The thick bar straight below or above city A is the composition part: it shows how much the dashed line rises on the way from the share of B to the share of A. The thick bar from one line to the other is the rate part. The second figure shows both parts again as steps. Drag a dot along its line, or use the fields. In the experiments, the cities have other numbers.\""),
 ("text: \"This time, A and B are the same city in two years. In the year B, 20 per cent have a low education, and 16 per cent are in poor health. Until the year A, health improves in both groups: from 40 to 36 per cent with low and from 10 to 8 per cent with high education. In the same time, the share with low education rises to 50 per cent.\",\n    question: \"What happens to poor health in the whole city?\",",
  "text: \"Two cities begin alike: 20 per cent have a low education, and 16 per cent are in poor health. City B stays as it is. In city A, health improves in both groups within ten years: poor health falls from 40 to 36 per cent with low and from 10 to 8 per cent with high education. In the same time, its share with low education rises to 50 per cent.\",\n    question: \"What happens to poor health in the whole city A?\","),
 ('button: "Go to the year A",', 'button: "Let ten years pass",'), ('labels: ["Year B"] },', 'labels: ["Before"] },'), ('labels: ["Year A", "Year B"] },', 'labels: ["After", "Before"] },'),
 ("although nobody's group got worse.", "although no group got worse."),
 ("const STEEP = { sA: 60, lowA: 50, highA: 10, sB: 40, lowB: 30, highB: 10 };", "const STEEP = { sA: 70, lowA: 45, highA: 15, sB: 30, lowB: 30, highB: 20 };"),
 ("In city A, poor health is at 50 per cent with low and at 10 per cent with high education. In city B, it is 30 and 10 per cent. The rates of all adults are 34 and 18 per cent. With the rates of city B as weights, the composition part is 4 of the 16 points.", "In city A, 45 per cent are in poor health with low and 15 per cent with high education. In city B, it is 30 and 20 per cent. The rates of all adults are 36 and 23 per cent. With the rates of city B as weights, the composition part is 4 of the 13 points."),
 ('options: ["4 points, because the shares are the same", "8 points, because education matters more in city A", "12 points, because the rate part takes the 4 points"],', 'options: ["It stays at 4 points, because the shares are the same", "It rises, because the groups lie further apart in A", "It falls, because the rates of A are part of the other piece"],'),
 ("The shares differ by 20 points. Along the line of B, this is worth 0.2 × 20 = 4 points of poor health, along the steeper line of A 0.2 × 40 = 8 points. The averages give 6.", "It rises to 12 points. The shares differ by 40 points. Along the line of B, this is worth 0.4 × 10 = 4 points of poor health, along the steeper line of A 0.4 × 30 = 12 points. The averages give 8."),
 ("If the versions lead to different conclusions, a report should show them.", "Here, a report could claim that a third or nearly all of the gap goes along with education. In such a case, it should show both versions."),
 ("With parallel lines, education matters equally in both cities. Then the way does not depend on the line that you walk along.", "With parallel lines, the gap between the groups is the same in both cities. Then it does not matter along which line you walk."),
 ("Let the shares of low education differ by at least 30 points, with a composition part of zero.\",\n    solved: (state, values) => Math.abs(state.sA - state.sB) >= 30 && Math.abs(values.composition) < 0.05,", "Let the shares of low education differ by at least 30 points, with a composition part of zero for all three choices of weights.\",\n    solved: (state) => Math.abs(state.sA - state.sB) >= 30 && Math.abs(state.lowA - state.highA) < 0.01 && Math.abs(state.lowB - state.highB) < 0.01,"),
 ("If both groups have the same rate, another mix changes nothing. A composition only counts if the characteristic goes along with the outcome.", "If both groups have the same rate, another mix changes nothing. A composition only counts if the characteristic goes along with the outcome. With opposite gradients in A and B, the averages also give zero, but the rates of a single city do not."),
 ('label: "Poor health, low education, A"', 'label: "Poor health with low education, A"'), ('{ key: "highA", label: "High education, A"', '{ key: "highA", label: "Poor health with high education, A"'),
 ('{ key: "lowB", label: "Low education, B"', '{ key: "lowB", label: "Poor health with low education, B"'), ('{ key: "highB", label: "High education, B"', '{ key: "highB", label: "Poor health with high education, B"'),
 ('label: "Low education in A"', 'label: "Adults with low education, A"'), ('label: "Low education in B"', 'label: "Adults with low education, B"'),
])
edit(D + "toy/toy.R", [
 ('case = c("default", "year B", "year A", "equal rates",', 'case = c("default", "before", "after", "equal rates",'),
 ("sA = c(60, 20, 50, 60, 20, 60, 60, 60, 60, 20),", "sA = c(60, 20, 50, 60, 20, 70, 70, 60, 60, 20),"), ("lowA = c(40, 40, 36, 35, 35, 50, 50, 40, 25, 45),", "lowA = c(40, 40, 36, 35, 35, 45, 45, 40, 25, 45),"),
 ("highA = c(15, 10, 8, 10, 10, 10, 10, 15, 25, 25),", "highA = c(15, 10, 8, 10, 10, 15, 15, 15, 25, 25),"), ("sB = c(25, 20, 20, 20, 20, 40, 40, 25, 25, 50),", "sB = c(25, 20, 20, 20, 20, 30, 30, 25, 25, 50),"),
 ("highB = c(14, 10, 10, 20, 20, 10, 10, 13, 20, 10),", "highB = c(14, 10, 10, 20, 20, 20, 20, 13, 20, 10),"),
])
from fractions import Fraction as F
r = json.load(open(D + "toy/reference.json"))
def vals(s):
    f = {k: F(str(v)) for k, v in s.items()}
    A = (f["sA"] * f["lowA"] + (100 - f["sA"]) * f["highA"]) / 100; B = (f["sB"] * f["lowB"] + (100 - f["sB"]) * f["highB"]) / 100
    ga, gb = f["lowA"] - f["highA"], f["lowB"] - f["highB"]; g = [(ga + gb) / 2, ga, gb][int(s["weights"])]
    c = (f["sA"] - f["sB"]) / 100 * g
    return {k: float(v) for k, v in dict(rateA=A, rateB=B, difference=A - B, composition=c, rates=A - B - c).items()}
for c in r["cases"]:
    if c["case"] in ("rates of B", "rates of A"): c["state"].update(sA=70, lowA=45, highA=15, sB=30, lowB=30, highB=20); c["values"] = vals(c["state"]); print(c)
    if c["case"] == "year B": c["case"] = "before"
    if c["case"] == "year A": c["case"] = "after"
    assert all(abs(vals(c["state"])[k] - v) < 1e-9 for k, v in c["values"].items()), c
json.dump(r, open(D + "toy/reference.json", "w"), indent=2)
