import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/occupational-class/figures/"
p = Panel(0, 0, 560, 372, (0, 560), (372, 0))
box = lambda x, y, w, h, **k: p.p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" ' + p._a({"fill": SOFT, "stroke": BLUE, "stroke_width": 1.5, **k}) + "/>")
p.raw(62, 26, "Job", "middle", fill=GREY, size=15); p.raw(260, 26, "Position", "middle", fill=GREY, size=15); p.raw(467, 26, "Class", "middle", fill=GREY, size=15)
box(6, 162, 112, 70); p.raw(62, 192, "Carpenter", "middle", weight="700", size=16); p.raw(62, 215, "code 711", "middle", size=15)
rows = [(("employee",), "8", ("skilled workers",), 0.55), (("employee who", "supervises others"), "6", ("supervisors",), 0.3), (("own business,", "up to 9 employees"), "4", ("small employers,", "self-employed"), 0.3), (("own business,", "10 employees or more"), "1", ("large employers,", "managers"), 0.12)]
def lines(x, m, words, anchor):
    for i, w in enumerate(words): p.raw(x, m + 5 + (i - (len(words) - 1) / 2) * 20, w, anchor, size=15)
for k, (a, c, name, o) in enumerate(rows):
    y = 42 + 82 * k; m = y + 32
    p.arrow(118, 197, 171, m, color=GREY, w=1.8); box(174, y, 172, 64, fill="#ffffff", stroke=GREY); lines(260, m, a, "middle")
    p.arrow(346, m, 379, m, color=GREY, w=1.8); box(382, y, 170, 64, fill=BLUE, fill_opacity=o); p.raw(403, m + 8, c, "middle", size=23, weight="700"); lines(425, m, name, "start")
save(D + "key.svg", 560, 366, p)
