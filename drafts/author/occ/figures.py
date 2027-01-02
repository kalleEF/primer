import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/occupational-class/figures/"
p = Panel(0, 0, 770, 400, (0, 770), (400, 0))
box = lambda x, y, w, h, **k: p.p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" ' + p._a({"fill": SOFT, "stroke": BLUE, "stroke_width": 1.5, **k}) + "/>")
p.raw(110, 34, "Job", "middle", fill=GREY); p.raw(355, 34, "Position", "middle", fill=GREY); p.raw(625, 34, "Class", "middle", fill=GREY)
box(20, 168, 180, 74); p.raw(110, 200, "Carpenter", "middle", weight="700", size=17); p.raw(110, 224, "code 711", "middle")
rows = [("employee", None, "8", "skilled workers", 0.55), ("employee who", "supervises others", "6", "supervisors", 0.3), ("own business,", "up to 9 employees", "4", "small employers and self-employed", 0.3), ("own business,", "10 employees or more", "1", "managers and professionals", 0.12)]
for k, (a, b, c, name, o) in enumerate(rows):
    y = 54 + 84 * k; m = y + 32
    p.arrow(200, 205, 262, m, color=GREY, w=1.8); box(265, y, 180, 64, fill="#ffffff", stroke=GREY)
    if b: p.raw(355, m - 4, a, "middle"); p.raw(355, m + 16, b, "middle")
    else: p.raw(355, m + 6, a, "middle")
    p.arrow(445, m, 497, m, color=GREY, w=1.8); box(500, y, 250, 64, fill=BLUE, fill_opacity=o); p.raw(524, m + 8, c, "middle", size=24, weight="700")
    two = {"4": ("small employers and", "self-employed people"), "1": ("large employers, managers", "and professionals")}.get(c)
    if two: p.raw(548, m - 4, two[0]); p.raw(548, m + 16, two[1])
    else: p.raw(548, m + 6, name)
save(D + "key.svg", 770, 396, p)
