import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/intersectional-multilevel-models/"
p = Panel(60, 46, 600, 290, (0, 4), (0, 34)); p.axes([], [0, 10, 20, 30], "", "Back pain, per cent")
names = [("Men,", "office work"), ("Men,", "manual work"), ("Women,", "office work"), ("Women,", "manual work")]
START, WORK, SEX, EXTRA = "#d5dae8", "#8ea5ee", "#2f4fc4", WARM
parts = [[(10, START, "")], [(10, START, ""), (8, WORK, "+8")], [(10, START, ""), (4, SEX, "+4")], [(10, START, ""), (8, WORK, "+8"), (4, SEX, "+4"), (8, EXTRA, "+8")]]
for i, group in enumerate(parts):
    a, b, base = i + 0.18, i + 0.72, 0
    for v, colour, label in group:
        p.rect(a, b, base, base + v, fill=colour, stroke="#ffffff", stroke_width=1.5)
        if label: p.text((a + b) / 2, base + v / 2, label, dy=5, anchor="middle", size=14, fill="#ffffff" if colour in (SEX, EXTRA) else INK, weight="600")
        base += v
    p.text((a + b) / 2, base, str(base), dy=-7, anchor="middle", weight="600")
    for k, t in enumerate(names[i]): p.text((a + b) / 2, 0, t, dy=20 + 18 * k, anchor="middle", size=14)
p.line([(3.1, 22), (3.8, 22)], stroke_dasharray="5 4"); p.text(3.76, 22, "sum: 22", dy=-6, size=14)
save(D + "figures/sum.svg", 700, 390, p)
