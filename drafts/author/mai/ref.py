"""Reference values of the toy example with exact fractions and one square root."""
import json, math
from fractions import Fraction as F
D = "/home/claude/work/v16/draft/intersectional-multilevel-models/toy/"
def values(people=200, mean=52, spread=4):
    t, s, c = F(spread) ** 2, F(3**2 + 5**2 + 8**2, 4), F(400, people)
    w = t / (t + c); extra = w * (mean - 36)
    return dict(estimate=float(36 + extra), extra=float(extra), margin=1.96 * math.sqrt(t * (1 - w)), pcv=float(100 * s / (s + t)), vpc=float(100 * (s + t) / (s + t + 400)), gap=float(16 + extra))
S = dict(people=200, mean=52, spread=4)
cases = {"default": {}, "10 people": dict(people=10), "one exception": dict(spread=2), "third country before": dict(mean=36), "everything adds up": dict(mean=36, spread=0), "wide interval": dict(people=5, mean=54, spread=10), "low PCV": dict(spread=9), "below the sum": dict(people=400, mean=15, spread=8), "largest spread": dict(people=5, mean=10, spread=12)}
json.dump({"tolerance": 1e-9, "cases": [{"case": k, "state": {**S, **v}, "values": values(**{**S, **v})} for k, v in cases.items()]}, open(D + "reference.json", "w"), indent=2)
for k, v in cases.items(): print(k, {a: round(b, 3) for a, b in values(**{**S, **v}).items()})
