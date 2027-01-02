import json
from fractions import Fraction as F
D = "/home/claude/work/v16/draft/measuring-income/toy/reference.json"
S = dict(adult=0.5, child=0.3, pension=1000, family=2400, rise=0, stated=100, outcome=0); T = {**S, "outcome": 1}
cases = [("default", S), ("exhaustion, child 0.3", T), ("exhaustion, child 0.5", {**T, "child": 0.5}), ("poor health, child 0.5", {**S, "child": 0.5}), ("all incomes rise", {**S, "rise": 20}),
         ("half do not answer", {**S, "stated": 50}), ("higher pension", {**S, "pension": 1080}), ("rich family", {**S, "family": 3990}), ("worker at the top", {**S, "adult": 1}), ("per head", {**S, "adult": 1, "child": 1}), ("total", {**S, "adult": 0, "child": 0})]
def vals(s):
    a, c = F(str(s["adult"])), F(str(s["child"])); r = 1 + F(s["rise"], 100)
    K = [("o", 1, 0, F(s["pension"]), F(s["stated"], 5), (36, 10)), ("p", 2, 0, F(2700), F(20), (28, 8)), ("w", 1, 0, F(1900), F(20), (14, 20)), ("f", 2, 2, F(s["family"]), F(20), (8, 30)), ("c", 2, 0, F(3600), F(20), (10, 24))]
    # one entry for each person (in units of 1/10 per cent of the town), sorted by the income that counts
    P = []; each = {}
    for n, A, C, y, w, rate in K:
        each[n] = y * r / (1 + a * (A - 1) + c * C); P += [(each[n], n, rate[s["outcome"]])] * int(w * 50)
    P.sort(key=lambda x: x[0]); N = len(P); med = P[(N + 1) // 2 - 1][0]; line = F(3, 5) * med; assert N % 5 == 0
    q = [F(sum(x[2] for x in P[k * N // 5:(k + 1) * N // 5]), N // 5) for k in range(5)]
    return dict(counts=1 + a + 2 * c, eachOlder=each["o"], eachFamily=each["f"], line=line, risk=F(100 * sum(1 for x in P if x[0] < line), N), lowest=q[0], second=q[1], third=q[2], fourth=q[3], highest=q[4], gap=q[0] - q[4])
out = [dict(case=n, state=s, values={k: float(v) for k, v in vals(s).items()}) for n, s in cases]
for c in out: print(c["case"], {k: round(v, 2) for k, v in c["values"].items()})
json.dump({"tolerance": 1e-9, "cases": out}, open(D, "w"), indent=2)
