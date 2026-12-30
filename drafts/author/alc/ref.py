"""Reference values of the toy example, calculated without the page."""
import json
from mpmath import mp, mpf
mp.dps = 30
D = "/home/claude/work/v16/draft/alcohol-harm-paradox/toy/"
risk = lambda u: 2 * mpf(2) ** (mpf(u) / 20)
def values(sober=2, average=14, told=100, factor=1):
    factor = mpf(str(factor)); hi = (2 * risk(0) + 8 * risk(mpf("17.5"))) / 10
    amount = mpf(10 * average) / (10 - sober); lo = factor * (sober * risk(0) + (10 - sober) * risk(amount)) / 10
    v = dict(higher=hi, lower=lo, ratio=lo / hi, survey=mpf(average * told) / 100, amount=amount, same=factor * risk(amount) / risk(amount * told / 100))
    return {k: float(x) for k, x in v.items()}
S = dict(sober=2, average=14, told=100, factor=1)
cases = {"default": {}, "same average, other people": dict(sober=7), "double harm": dict(factor=2), "half told": dict(average=28, told=50), "less and more harm": dict(sober=7, average=12), "makes up for the factor": dict(average=3, factor=1.5), "survey finds less": dict(average=20, told=60), "nobody drinks": dict(average=0, factor=3), "all together": dict(sober=5, average=21, told=75, factor=2.4)}
json.dump({"tolerance": 1e-9, "cases": [{"case": k, "state": {**S, **v}, "values": values(**{**S, **v})} for k, v in cases.items()]}, open(D + "reference.json", "w"), indent=2)
for k, v in cases.items(): print(k, {a: round(b, 4) for a, b in values(**{**S, **v}).items()})
