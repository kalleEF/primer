import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
from math import sqrt
D = "/home/claude/work/v16/draft/measuring-income/figures/"
rules = ["Total", "Square root", "Modified OECD", "Per head"]
homes = [("Family of four", 3000, 2, 2, WARM, ""), ("Couple", 2700, 2, 0, BLUE, "9 5"), ("Person alone", 1500, 1, 0, INK, "2 5")]
def values(y, a, k): return [y, y / sqrt(a + k), y / (1 + .5 * (a - 1) + .3 * k), y / (a + k)]
p = Panel(66, 60, 520, 330, (-0.12, 3.12), (0, 3300))
p.axes([], [0, 500, 1000, 1500, 2000, 2500, 3000], "")
for i, r in enumerate(rules): p.text(i, 0, r, dy=26, anchor="middle", size=14)
for name, y, a, k, colour, dash in homes:
    v = values(y, a, k); print(name, [round(x) for x in v])
    p.line([(i, x) for i, x in enumerate(v)], stroke=colour, stroke_width=2.6, **({"stroke_dasharray": dash} if dash else {}))
    for i, x in enumerate(v): p.dot(i, x, r=5, fill=colour)
p.text(3, 1350, "Couple", dx=14, dy=-2, size=15); p.text(3, 1500, "Person alone", dx=14, dy=-10, size=15); p.text(3, 750, "Family of four", dx=14, dy=5, size=15)
for i, (x, dy, dx) in enumerate([(3000, -14, 0), (1500, 24, 0), (1429, 26, 0), (750, 26, 0)]): p.text(i, x, f"{x:,}", dx=dx, dy=dy, anchor="middle", size=14, weight="600")
p.raw(66, 28, "Income that counts for each person, euros a month", weight="700", size=16)
save(D + "rules.svg", 720, 440, p)
