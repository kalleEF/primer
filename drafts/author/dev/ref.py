"""Reference values of the toy example with exact fractions."""
import json
from fractions import Fraction as F
D = "/home/claude/work/v16/draft/differential-exposure-and-vulnerability/toy/"
def values(lowShare=40, highShare=20, lowAdds=15, highAdds=10):
    a, b = F(lowShare, 100), F(highShare, 100); low, high = 12 + a * lowAdds, 8 + b * highAdds
    v = dict(low=low, high=high, gap=low - high, base=F(4), exposure=(a - b) * highAdds, effect=b * (lowAdds - highAdds), both=(a - b) * (lowAdds - highAdds))
    assert v["gap"] == v["base"] + v["exposure"] + v["effect"] + v["both"]
    return {k: float(x) for k, x in v.items()}
S = dict(lowShare=40, highShare=20, lowAdds=15, highAdds=10)
cases = {"default": {}, "equal exposure": dict(lowShare=20), "the same for everybody": dict(lowShare=30, highShare=10), "only the higher group": dict(highShare=5), "less exposed, larger gap": dict(lowShare=25, highShare=30, lowAdds=40), "equal areas": dict(lowShare=20, highShare=30), "both negative": dict(lowAdds=6), "no noise": dict(lowShare=0, highShare=0), "largest areas": dict(lowShare=80, highShare=80, lowAdds=40, highAdds=40)}
json.dump({"tolerance": 1e-9, "cases": [{"case": k, "state": {**S, **v}, "values": values(**{**S, **v})} for k, v in cases.items()]}, open(D + "reference.json", "w"), indent=2)
for k, v in cases.items(): print(k, values(**{**S, **v}))
