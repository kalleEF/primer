import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/measuring-education/figures/"
def panel(top, title, bounds, heights):
    p = Panel(48, top + 44, 420, 210, (0, 1), (0, 42))
    p.axes([0, 0.2, 0.4, 0.6, 0.8, 1], [0, 10, 20, 30, 40], "Place in the row" if top else None)
    edges = [0] + bounds + [1]
    for k, name in enumerate(["none", "school", "degree"]):
        a, b, h = edges[k], edges[k + 1], heights[k]; m = (a + b) / 2
        p.area([(a, 0), (a, h), (b, h), (b, 0)], fill=BLUE, fill_opacity=[0.45, 0.28, 0.14][k], stroke=BLUE, stroke_width=1.2)
        p.text(m, h, f"{h:.1f}", dx=0 if b - a > 0.15 else 2, dy=-24 if k == 0 else -20, anchor="middle", weight="700", size=17)
        if b - a > 0.15: p.text(m, 2.2, name, anchor="middle", size=17)
        else: p.p.append(f'<text transform="translate({p.x(m) + 6:.1f} {p.y(1.2):.1f}) rotate(-90)" font-size="14" fill="{INK}">{name}</text>')
    p.line([(0, 40), (1, 10)], stroke=INK, stroke_width=2.6)
    p.raw(48, top + 20, title, weight="700", size=18); p.raw(100, top + 20, "Poor health, per cent", fill=GREY, size=16)
    return p
a = panel(0, "Then", [0.5, 0.9], [32.5, 19.0, 11.5]); b = panel(300, "Now", [0.2, 0.7], [37.0, 26.5, 14.5])
save(D + "groups.svg", 490, 604, a, b)
