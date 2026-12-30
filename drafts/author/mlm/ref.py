"""Reference values of the toy example with exact fractions."""
import json
from fractions import Fraction as F
D = "/home/claude/work/v16/draft/multilevel-models/toy/"
def values(people=8, mean=74, between=8):
    t, s = F(between) ** 2, F(20) ** 2
    est = lambda n, m: 50 + t / (t + s / n) * (m - 50)
    icc = t / (t + s)
    return dict(icc=float(100 * icc), weight=float(100 * t / (t + s / people)), townA=float(est(people, mean)), townB=float(est(150, 62)), worth=float(1000 / (1 + 24 * icc)))
S = dict(people=8, mean=74, between=8)
cases = {"default": {}, "32 people": dict(people=32), "towns more alike": dict(between=4), "no difference": dict(between=0), "pure chance": dict(between=1), "many people": dict(people=400, mean=61, between=2), "towns far apart": dict(between=17), "low average": dict(people=2, mean=20, between=12), "largest difference": dict(people=100, mean=80, between=20)}
json.dump({"tolerance": 1e-9, "cases": [{"case": k, "state": {**S, **v}, "values": values(**{**S, **v})} for k, v in cases.items()]}, open(D + "reference.json", "w"), indent=2)
for k, v in cases.items(): print(k, {a: round(b, 3) for a, b in values(**{**S, **v}).items()})
