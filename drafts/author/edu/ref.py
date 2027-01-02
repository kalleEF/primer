import json
from fractions import Fraction as F
D = "/home/claude/work/v16/draft/measuring-education/toy/reference.json"
def vals(s):
    a, c = F(s["low"], 100), F(s["high"], 100); b = 1 - a - c; B, T, g = F(s["bottom"]), F(s["top"]), F(s["gain"])
    line = lambda p: B + (T - B) * p
    lo, mi, hi = line(a / 2), line(a + b / 2) - g, line(1 - c / 2) - 2 * g
    al = a * lo + b * mi + c * hi; up = (b * mi + c * hi) / (b + c)
    G = [(a, a / 2, lo), (b + c, a + (b + c) / 2, up)] if s["two"] else [(a, a / 2, lo), (b, a + b / 2, mi), (c, 1 - c / 2, hi)]
    assert sum(w * x for w, x, _ in G) == F(1, 2)
    sl = -sum(w * (x - F(1, 2)) * (y - al) for w, x, y in G) / sum(w * (x - F(1, 2)) ** 2 for w, x, _ in G)
    last = G[-1][2]
    return dict(poorLow=lo, middle=up if s["two"] else mi, high=last, all=al, gap=lo - last, ends=sl)
S = dict(low=40, high=20, bottom=55, top=15, gain=0, two=0); M = {**S, "high": 10}; H = {**S, "low": 50, "high": 10, "gain": 6}
cases = [("default", S), ("low 40, high 10", M), ("low 10, high 40", {**M, "low": 10, "high": 40}), ("school helps, before", H), ("school helps, after", {**H, "low": 20, "high": 30}),
         ("two groups", {**S, "two": 1}), ("large middle group", {**S, "low": 10, "high": 10}), ("much school", {**S, "gain": 7, "low": 10, "high": 40}), ("steep line", {**S, "bottom": 60, "top": 10, "low": 45, "high": 45})]
out = [dict(case=n, state=s, values={k: float(v) for k, v in vals(s).items()}) for n, s in cases]
for c in out: print(c["case"], {k: round(v, 3) for k, v in c["values"].items()})
json.dump({"tolerance": 1e-9, "cases": out}, open(D, "w"), indent=2)
