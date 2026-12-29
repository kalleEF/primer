import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/measuring-education/figures/"
def panel(left, title, bounds, heights, turn):
    p = Panel(left, 74, 310, 290, (0, 100), (0, 45))
    p.axes([0, 25, 50, 75, 100], [0, 10, 20, 30, 40], "Place in the row, per cent")
    edges = [0] + bounds + [100]
    for k, name in enumerate(["none", "school", "degree"]):
        a, b, h = edges[k], edges[k + 1], heights[k]; m = (a + b) / 2
        p.area([(a, 0), (a, h), (b, h), (b, 0)], fill=BLUE, fill_opacity=[0.45, 0.28, 0.14][k], stroke=BLUE, stroke_width=1.2)
        p.text(m, h, f"{h:.1f}", dx=0 if k < 2 else 4, dy=-26 if k == 0 else -20, anchor="middle", weight="600")
        if turn == k: p.p.append(f'<text transform="translate({p.x(m) + 5:.1f} {p.y(1.5):.1f}) rotate(-90)" font-size="14" fill="{INK}">{name}</text>')
        else: p.text(m, 2, name, anchor="middle", size=14)
    p.line([(0, 40), (100, 10)], stroke=INK, stroke_width=2.4)
    p.raw(left, 28, title, weight="700", size=17); p.raw(left, 52, "Poor health, per cent", fill=GREY, size=14)
    return p
a = panel(44, "Then", [50, 90], [32.5, 19.0, 11.5], 2); b = panel(434, "Now", [20, 70], [37.0, 26.5, 14.5], None)
save(D + "groups.svg", 770, 420, a, b)
