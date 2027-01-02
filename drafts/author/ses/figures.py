import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/indices-of-socioeconomic-status/figures/"
p = Panel(64, 46, 440, 190, (0, 14), (0, 2))
people = [("Anna", (7.0, 2.4, 2.5)), ("Ben", (3.0, 2.4, 6.5))]
parts = [("Education", 0.55), ("Occupation", 0.12), ("Income", 0.32)]
# Names of the parts above the first bar, and two bars of the same length
for k, (name, points) in enumerate(people):
    top = 1.92 - k; low = top - 0.62; at = 0; p.text(0, (top + low) / 2, name, dx=-10, dy=6, anchor="end", size=17, weight="700")
    for (part, o), v in zip(parts, points):
        p.rect(at, at + v, low, top, fill=BLUE, fill_opacity=o, stroke="#ffffff", stroke_width=3)
        p.text(at + v / 2, (top + low) / 2, f"{v:.1f}", dy=6, anchor="middle", size=17, weight="700")
        p.text(at + v / 2, top, part, dy=-9, anchor="middle", size=15, fill=GREY)
        at += v
    p.text(at, (top + low) / 2, f"{at:.1f}", dx=10, dy=6, size=17, weight="700")
save(D + "bars.svg", 540, 236, p)
