import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/subjective-social-status/"
panels = []
def one(col, row, title, origin, arrows, faint=()):
    p = Panel(20 + col * 370, 46 + row * 250, 340, 190, (0, 100), (0, 100)); panels.append(p)
    p.raw(p.ox, p.oy - 12, title, size=17, weight="600")
    at = {"origin": (50, 84), "rung": (18, 20), "health": (82, 20)}
    def box(name, text, warm=False):
        x, y = at[name]; p.rect(x - 16, x + 16, y - 13, y + 13, fill="#ffffff", stroke=WARM if warm else BLUE, stroke_width=1.8, rx=5); p.text(x, y, text, dy=5, anchor="middle", weight="600")
    ends = {("origin", "rung"): (42, 70, 24, 34), ("origin", "health"): (58, 70, 76, 34), ("rung", "health"): (35, 20, 65, 20), ("health", "rung"): (65, 20, 35, 20)}
    if origin: box("origin", origin, True)
    box("rung", "Rung"); box("health", "Health")
    for a in arrows: p.arrow(*ends[a], color=WARM if a[0] == "origin" else BLUE, w=3)
one(0, 0, "1. A better summary", "Wealth, past", [("origin", "rung"), ("origin", "health")])
one(1, 0, "2. The feeling itself", None, [("rung", "health")])
one(0, 1, "3. Mood in both answers", "Mood", [("origin", "rung"), ("origin", "health")])
one(1, 1, "4. Health first", None, [("health", "rung")])
save(D + "figures/readings.svg", 750, 500, *panels)
