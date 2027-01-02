import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/differential-exposure-and-vulnerability/"
# The extra cases of both groups as areas, with letters for a phone
p = Panel(44, 46, 426, 300, (0, 60), (0, 14)); p.axes([0, 10, 20, 30, 40, 50], [0, 4, 8, 12], "People with the exposure, %", "Risk that the exposure adds, points", grid=False)
A, B, C, E = "#d5dae8", "#8ea5ee", "#f0c9a4", WARM
p.rect(0, 20, 0, 8, fill=A, stroke="#ffffff"); p.rect(20, 50, 0, 8, fill=B, stroke="#ffffff"); p.rect(0, 20, 8, 12, fill=C, stroke="#ffffff"); p.rect(20, 50, 8, 12, fill=E, stroke="#ffffff")
p.line([(0, 8), (20, 8), (20, 0)], stroke_width=2.6); p.line([(0, 12), (50, 12), (50, 0)], stroke_width=2.6)
def two(x, y, a, b, **k): p.text(x, y, a, dy=-5, anchor="middle", size=16, **k); p.text(x, y, b, dy=17, anchor="middle", size=17, weight="600", **k)
two(10, 4.6, "both groups", "1.6"); two(35, 4.6, "unequal exposure", "2.4"); two(10, 10, "stronger effect", "0.8"); two(35, 10, "both together", "1.2", fill="#ffffff")
p.text(50, 12, "lower group", dx=0, dy=-9, anchor="end", size=16, weight="600"); p.text(19.4, 0, "higher group", dx=0, dy=-10, anchor="end", size=16, weight="600")
save(D + "figures/areas.svg", 480, 400, p)
