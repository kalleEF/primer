"""Reference values of the toy example, calculated from single people in place of formulas for groups."""
import json, statistics as st
D = "/home/claude/work/v16/draft/occupational-status-and-prestige/toy/"
edu = [9, 10, 10, 11, 13, 16, 15, 19]; pay = [1.5, 1.6, 2.3, 2.4, 2.6, 2.9, 5.0, 7.0]; pre = [20, 44, 32, 37, 42, 54, 51, 78]; poor = [26, 30, 22, 19, 14, 11, 8, 6]
def values(scale=0, weight=50, farmers=30, counted=1, nursePay=2.9):
    p = pay[:]; p[5] = nursePay; ill = poor[:]; ill[1] = farmers
    s = [weight / 100 * (e - 9) * 10 + (1 - weight / 100) * (q - 1.5) / 5.5 * 100 for e, q in zip(edu, p)]
    # 100 people in each occupation, with 1 for poor health
    def fit(x):
        X, Y = [], []
        for k in range(8):
            if k == 1 and not counted: continue
            X += [x[k]] * 100; Y += [100.0] * ill[k] + [0.0] * (100 - ill[k])
        b, a = st.linear_regression(X, Y); return b, a, b * st.pstdev(X)
    P, S = fit(pre), fit(s); c = S if scale else P
    return dict(farmer=s[1], nurse=s[5], developer=s[6], linkPrestige=P[2], linkStatus=S[2], slope=c[0], level=c[1])
S = dict(scale=0, weight=50, farmers=30, counted=1, nursePay=2.9)
cases = {"default": {}, "status score": dict(scale=1), "healthy farmers": dict(scale=1, farmers=10), "without farmers": dict(scale=1, counted=0), "schooling counts most": dict(scale=1, weight=85), "average farmers": dict(scale=1, farmers=18), "very healthy farmers": dict(scale=1, farmers=7), "pay rise for nurses": dict(scale=1, nursePay=5.0), "pay alone": dict(scale=1, weight=0)}
json.dump({"tolerance": 1e-9, "cases": [{"case": k, "state": {**S, **v}, "values": values(**{**S, **v})} for k, v in cases.items()]}, open(D + "reference.json", "w"), indent=2)
for k, v in cases.items(): print(k, {a: round(b, 3) for a, b in values(**{**S, **v}).items()})
