import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/differential-exposure-and-vulnerability/"
p = Panel(60, 46, 560, 290, (0, 70), (0, 14)); p.axes([0, 10, 20, 30, 40, 50, 60], [0, 2, 4, 6, 8, 10, 12], "People with the exposure, per cent", "Risk that the exposure adds, points", grid=False)
A, B, C, E = "#d5dae8", "#8ea5ee", "#f0c9a4", WARM
p.rect(0, 20, 0, 8, fill=A, stroke="#ffffff"); p.rect(20, 50, 0, 8, fill=B, stroke="#ffffff"); p.rect(0, 20, 8, 12, fill=C, stroke="#ffffff"); p.rect(20, 50, 8, 12, fill=E, stroke="#ffffff")
p.line([(0, 8), (20, 8), (20, 0)], stroke_width=2.4); p.line([(0, 12), (50, 12), (50, 0)], stroke_width=2.4)
p.text(10, 4, "in both", dy=-4, anchor="middle"); p.text(10, 4, "groups 1.6", dy=15, anchor="middle")
p.text(35, 4, "unequal exposure", dy=-4, anchor="middle"); p.text(35, 4, "2.4", dy=17, anchor="middle", weight="600")
p.text(10, 10, "stronger effect", dy=-2, anchor="middle"); p.text(10, 10, "0.8", dy=17, anchor="middle", weight="600")
p.text(35, 10, "both together", dy=-2, anchor="middle", fill="#ffffff"); p.text(35, 10, "1.2", dy=17, anchor="middle", weight="600", fill="#ffffff")
p.text(50, 12, "lower group", dx=8, dy=4); p.text(20, 0, "higher group", dx=6, dy=-8, size=14)
save(D + "figures/areas.svg", 680, 390, p)
