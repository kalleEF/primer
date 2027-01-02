import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/subjective-social-status/"
panels = []
def one(col, row, title, origin, arrows, faint=()):
    p = Panel(4 + col * 272, 40 + row * 226, 248, 172, (0, 100), (0, 100)); panels.append(p)
    p.raw(p.ox + 4, p.oy - 10, title, size=16, weight="600")
    at = {"origin": (50, 84), "rung": (18, 20), "health": (82, 20)}
    def box(name, text, warm=False):
        x, y = at[name]; p.rect(x - 18 - 4 * (len(text) > 8), x + 18 + 4 * (len(text) > 8), y - 13, y + 13, fill="#ffffff", stroke=WARM if warm else BLUE, stroke_width=1.8, rx=5); p.text(x, y, text, dy=6, anchor="middle", weight="600", size=16)
    ends = {("origin", "rung"): (42, 70, 24, 34), ("origin", "health"): (58, 70, 76, 34), ("rung", "health"): (37, 20, 63, 20), ("health", "rung"): (63, 20, 37, 20)}
    if origin: box("origin", origin, True)
    box("rung", "Rung"); box("health", "Health")
    for a in arrows: p.arrow(*ends[a], color=WARM if a[0] == "origin" else BLUE, w=3)
one(0, 0, "1. A better summary", "Wealth, past", [("origin", "rung"), ("origin", "health")])
one(1, 0, "2. The feeling itself", None, [("rung", "health")])
one(0, 1, "3. Mood in both answers", "Mood", [("origin", "rung"), ("origin", "health")])
one(1, 1, "4. Health first", None, [("health", "rung")])
save(D + "figures/readings.svg", 532, 446, *panels)
