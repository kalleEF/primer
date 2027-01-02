import sys, csv; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/occupational-status-and-prestige/"
rows = [r for r in csv.DictReader(open(D + "practice/data/scales.csv")) if int(r["job"]) >= 100 and int(r["job"]) % 10]
p = Panel(44, 40, 490, 400, (0, 85), (0, 95))
for v in (0, 20, 40, 60, 80): p.line([(0, v), (85, v)], stroke=RULE, stroke_width=1); p.text(0, v, str(v), dx=-8, dy=5, anchor="end", fill=GREY, size=16); p.text(v, 0, str(v), dy=22, anchor="middle", fill=GREY, size=16)
p.line([(0, 0), (85, 0)], stroke=GREY, stroke_width=1.2); p.text(85, 0, "Prestige (SIOPS)", dy=46, anchor="end", fill=GREY, size=16); p.raw(6, 24, "Status score (ISEI)", fill=GREY, size=16)
names = {611: None, 613: ("farmers", 12, 18, "start"), 911: ("cleaners", 12, 8, "start"), 411: ("office clerks", -10, -12, "end"), 833: ("lorry drivers", 9, 20, "start"), 251: ("software developers", -11, -8, "end"), 221: ("medical doctors", -12, -6, "end"), 222: ("nurses and midwives", 8, 24, "start")}
for r in rows:
    j = int(r["job"])
    if j not in names: p.dot(float(r["siops"]), float(r["isei"]), 4.5, fill="#9fb0e6")
for r in rows:
    j = int(r["job"])
    if j in names:
        x, y = float(r["siops"]), float(r["isei"]); p.dot(x, y, 7, fill=WARM if j in (611, 613) else BLUE)
        if names[j]: t, dx, dy, a = names[j]; p.text(x, y, t, dx=dx, dy=dy, anchor=a, weight="600", size=16, halo=True)
save(D + "figures/scales.svg", 544, 496, p); print(len(rows))
