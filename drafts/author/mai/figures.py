import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/intersectional-multilevel-models/"
# Four groups and their sum: letters large enough for a phone
p = Panel(44, 40, 430, 300, (0, 4), (0, 34)); p.axes([], [0, 10, 20, 30], "", "Back pain, per cent")
names = [("Men,", "office"), ("Men,", "manual"), ("Women,", "office"), ("Women,", "manual")]
START, WORK, SEX, EXTRA = "#d5dae8", "#8ea5ee", "#2f4fc4", WARM
parts = [[(10, START, "10")], [(10, START, "10"), (8, WORK, "+8")], [(10, START, "10"), (4, SEX, "+4")], [(10, START, "10"), (8, WORK, "+8"), (4, SEX, "+4"), (8, EXTRA, "+8")]]
for i, group in enumerate(parts):
    a, b, base = i + 0.14, i + 0.78, 0
    for v, colour, label in group:
        p.rect(a, b, base, base + v, fill=colour, stroke="#ffffff", stroke_width=1.5)
        p.text((a + b) / 2, base + v / 2, label, dy=6, anchor="middle", size=16, fill="#ffffff" if colour in (SEX, EXTRA) else INK, weight="600")
        base += v
    if len(group) > 1: p.text((a + b) / 2, base, str(base), dy=-8, anchor="middle", size=17, weight="600", halo=True)
    for k, t in enumerate(names[i]): p.text((a + b) / 2, 0, t, dy=22 + 20 * k, anchor="middle", size=16)
p.line([(2.86, 22), (3.96, 22)], stroke_dasharray="5 4", stroke_width=2.4); p.text(2.84, 22, "sum: 22", dy=-7, anchor="end", size=16, weight="600", halo=True)
save(D + "figures/sum.svg", 480, 392, p)
