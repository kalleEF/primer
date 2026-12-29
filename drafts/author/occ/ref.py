"""Reference values of the toy example, calculated with fractions."""
import json
from fractions import Fraction as F
D = "/home/claude/work/v16/draft/occupational-class/toy/"
def values(illA=10, illB=15, illC=25, leftA=30, leftC=60, healthy=10, count=1, code=0):
    def group(n, ill, left):
        s = F(n) * F(ill, 100); w = n - s
        return (s, w) if count else (s * (1 - F(left, 100)), w * (1 - F(healthy, 100)))
    a, b, c = group(300, illA, leftA), group(200, illB, leftA), group(500, illC, leftC)
    share = lambda *g: 100 * sum(x[0] for x in g) / sum(sum(x) for x in g)
    A = share(a); C = share(b, c) if code else share(c); B = C if code else share(b)
    return dict(rateA=float(A), rateB=float(B), rateC=float(C), gap=float(C - A), real=float(illC - illA), missing=float(1000 - sum(sum(x) for x in (a, b, c))))
S = dict(illA=10, illB=15, illC=25, leftA=30, leftC=60, healthy=10, count=1, code=0)
cases = {"default": {}, "only people at work": dict(count=0), "before the pension": dict(count=0, leftC=40), "after the pension": dict(count=0, leftC=80), "job alone": dict(code=1), "no gap at work": dict(count=0, leftC=77), "everybody leaves alike": dict(count=0, leftA=40, leftC=40, healthy=40), "self-employed less healthy": dict(code=1, illB=35), "both at once": dict(count=0, code=1)}
json.dump({"tolerance": 1e-9, "cases": [{"case": k, "state": {**S, **v}, "values": values(**{**S, **v})} for k, v in cases.items()]}, open(D + "reference.json", "w"), indent=2)
for k, v in cases.items(): print(k, {a: round(b, 3) for a, b in values(**{**S, **v}).items()})
