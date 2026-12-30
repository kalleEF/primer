"""Reference values of the toy example with exact fractions: covariance matrices solved by elimination."""
import json
from fractions import Fraction as F
D = "/home/claude/work/v16/draft/subjective-social-status/toy/"
def solve(A, y):
    n = len(y); M = [row[:] + [y[i]] for i, row in enumerate(A)]
    for i in range(n):
        p = next(r for r in range(i, n) if M[r][i] != 0); M[i], M[p] = M[p], M[i]
        M[i] = [v / M[i][i] for v in M[i]]
        for r in range(n):
            if r != i: M[r] = [v - M[r][i] * w for v, w in zip(M[r], M[i])]
    return [row[-1] for row in M]
def values(rung=40, health=50, caught=64, first=0):
    a, c, b, d, k = F(1, 2), F(2, 5), F(rung, 100), F(health, 100), F(caught, 100)
    # The measure m = known part of the position, not standardised: variance k, covariance k*a with the rung and k*c with health
    alone = a * c + b * d
    if k: beside = solve([[F(1), k * a], [k * a, k]], [alone, k * c])[0]; both = solve([[F(1), k * a, b], [k * a, k, F(0)], [b, F(0), F(1)]], [alone, k * c, d])[0]
    else: beside = alone; both = solve([[F(1), b], [b, F(1)]], [alone, d])[0]
    return dict(alone=float(10 * alone), beside=float(10 * beside), both=float(10 * both), left=float(100 * beside / alone))
S = dict(rung=40, health=50, caught=64, first=0)
cases = {"default": {}, "blood test": dict(health=0), "whole position": dict(caught=100), "rung first": dict(first=1), "nothing left": dict(health=0, caught=100), "few measures": dict(caught=12), "noise in the rung": dict(rung=60, health=0, caught=40), "strong mood": dict(rung=70, health=70), "no mood": dict(rung=0, health=0), "nothing known": dict(caught=0)}
json.dump({"tolerance": 1e-9, "cases": [{"case": k, "state": {**S, **v}, "values": values(**{**S, **v})} for k, v in cases.items()]}, open(D + "reference.json", "w"), indent=2)
for k, v in cases.items(): print(k, {a: round(b, 3) for a, b in values(**{**S, **v}).items()})
