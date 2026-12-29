import sys, csv; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/occupational-status-and-prestige/"
rows = [r for r in csv.DictReader(open(D + "practice/data/scales.csv")) if int(r["job"]) >= 100 and int(r["job"]) % 10]
p = Panel(62, 40, 640, 400, (0, 85), (0, 95))
p.axes([0, 20, 40, 60, 80], [0, 20, 40, 60, 80], "Prestige (SIOPS)", "Status score (ISEI)")
names = {611: None, 613: ("farmers", 10, 20, "start"), 911: ("cleaners", 12, 5, "start"), 411: ("office clerks", -10, -10, "end"), 833: ("lorry drivers", 10, 16, "start"), 251: ("software developers", -10, -8, "end"), 221: ("medical doctors", -12, -4, "end"), 222: ("nurses and midwives", 12, 16, "start")}
for r in rows:
    j = int(r["job"])
    if j not in names: p.dot(float(r["siops"]), float(r["isei"]), 4.5, fill="#9fb0e6")
for r in rows:
    j = int(r["job"])
    if j in names:
        x, y = float(r["siops"]), float(r["isei"]); p.dot(x, y, 7, fill=WARM if j in (611, 613) else BLUE)
        if names[j]: t, dx, dy, a = names[j]; p.text(x, y, t, dx=dx, dy=dy, anchor=a, weight="600")
save(D + "figures/scales.svg", 760, 500, p); print(len(rows))
