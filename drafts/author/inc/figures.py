import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
from math import sqrt
D = "/home/claude/work/v16/draft/measuring-income/figures/"
rules = ["Total", "Square root", "Modified OECD", "Per head"]
homes = [("Family of four", 3000, 2, 2, WARM, ""), ("Couple", 2700, 2, 0, BLUE, "9 5"), ("Person alone", 1500, 1, 0, INK, "2 5")]
def values(y, a, k): return [y, y / sqrt(a + k), y / (1 + .5 * (a - 1) + .3 * k), y / (a + k)]
p = Panel(64, 46, 392, 350, (-0.1, 3.1), (0, 3300))
p.axes([], [0, 500, 1000, 1500, 2000, 2500, 3000], "", yf=lambda v: f"{v:,}")
for i, r in enumerate(rules): [p.text(i, 0, w, dy=24 + 18 * j, anchor="middle", size=16) for j, w in enumerate(r.split(" "))]
for name, y, a, k, colour, dash in homes:
    v = values(y, a, k); print(name, [round(x) for x in v])
    p.line([(i, x) for i, x in enumerate(v)], stroke=colour, stroke_width=2.6, **({"stroke_dasharray": dash} if dash else {}))
    for i, x in enumerate(v): p.dot(i, x, r=5, fill=colour)
for y, name, number, dy in ((1500, "Person", "alone", -14), (1350, "Couple", "", 12), (750, "Family", "of four", 0)):
    p.text(3, y, name + (" " + number if number == "alone" else ""), dx=14, dy=dy + 5, size=16)
    if number == "of four": p.text(3, y, number, dx=14, dy=dy + 23, size=16)
for i, (x, dy, dx) in enumerate([(3000, -14, 18), (1500, 26, -4), (1429, 28, 0), (750, 28, -18)]): p.text(i, x, f"{x:,}", dx=dx, dy=dy, anchor="middle", size=16, weight="600")
for i, x, dy, dx in ((2, 1800, -14, 8), (3, 1350, 26, -18)): p.text(i, x, f"{x:,}", dx=dx, dy=dy, anchor="middle", size=16, weight="600", fill=BLUE)
p.raw(6, 22, "Equivalised income, euros a month", weight="700", size=17)
save(D + "rules.svg", 580, 450, p)
