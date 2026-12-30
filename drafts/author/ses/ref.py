"""Reference values of the toy example with exact fractions (square roots at the end)."""
import json
from fractions import Fraction as F
from math import sqrt
D = "/home/claude/work/v16/draft/indices-of-socioeconomic-status/toy/"
def values(edu=10, inc=0, close=40):
    c = F(close, 100); L = (1, 2, 3)
    n = {(e, i): (1 - c) / 9 + (c / 3 if e == i else 0) for e in L for i in L}; assert sum(n.values()) == 1
    y = {(e, i): F(30 + edu * (2 - e) + inc * (2 - i)) for e in L for i in L}
    def g(m):
        mx = sum(n[k] * m(*k) for k in n); my = sum(n[k] * y[k] for k in n)
        return float(sum(n[k] * (m(*k) - mx) * (y[k] - my) for k in n)) / sqrt(sum(n[k] * (m(*k) - mx) ** 2 for k in n))
    return dict(alongIndex=g(lambda e, i: e + i), alongEducation=g(lambda e, i: e), alongIncome=g(lambda e, i: i), littleSchooling=float(y[1, 3]), littleIncome=float(y[3, 1]), opposite=float(100 * (n[1, 3] + n[3, 1])))
S = dict(edu=10, inc=0, close=40)
cases = {"default": {}, "income only": dict(edu=0, inc=10), "opposite": dict(edu=8, inc=-8), "closer together": dict(close=90), "both, far apart": dict(edu=10, inc=10, close=20), "wide apart at 4 points": dict(edu=10, inc=-6), "borrowed gradient": dict(edu=11, inc=0, close=70), "not together at all": dict(edu=5, inc=9, close=0), "always together": dict(edu=5, inc=9, close=100)}
json.dump({"tolerance": 1e-9, "cases": [{"case": k, "state": {**S, **v}, "values": values(**{**S, **v})} for k, v in cases.items()]}, open(D + "reference.json", "w"), indent=2)
for k, v in cases.items(): print(k, {a: round(b, 3) for a, b in values(**{**S, **v}).items()})
