import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/age-standardisation/figures/"
ps = []
for i, (name, old, y, o, crude) in enumerate([("University town", 10, 2, 50, 6.8), ("Seaside town", 30, 1, 45, 14.2)]):
    p = Panel(52 + i * 312, 62, 255, 250, (0, 100), (0, 55)); ps.append(p)
    p.axes([0, 50, 100], [0, 10, 20, 30, 40, 50] if i == 0 else [0, 10, 20, 30, 40, 50], "Share of residents, per cent" if i else "", "", title=name)
    p.rect(0, 100 - old, 0, y); p.rect(100 - old, 100, 0, o, fill="#b9c8f5")
    p.line([(0, crude), (100, crude)], stroke=INK, stroke_dasharray="7 5"); p.text(2, crude, f"crude rate {crude}", dy=-8)
    p.text(100 - old / 2, o, "65 or older", dy=-7, anchor="end" if old < 20 else "middle", dx=14 if old < 20 else 0)
ps[0].raw(6, 18, "Deaths per 1,000 residents and year", fill=GREY)
save(D + "towns.svg", 640, 370, *ps)
