"""The two maps of the primer on absolute and relative inequality"""
from pathlib import Path
F = Path("/home/claude/work/v16/draft/absolute-and-relative-inequality/figures")
INK, GREY, BLUE, RULE, SOFT = "#1b2c4f", "#51607c", "#2446c8", "#c9d3e1", "#e8edfb"
class Map:
    def __init__(s, w, h, x1, y1, left=70, top=30, right=20, bottom=62, x0=0, y0=0):
        s.w, s.h, s.x1, s.y1, s.l, s.t, s.r, s.b, s.p, s.x0, s.y0 = w, h, x1, y1, left, top, right, bottom, [], x0, y0
    def x(s, v): return s.l + (v - s.x0) / (s.x1 - s.x0) * (s.w - s.l - s.r)
    def y(s, v): return s.h - s.b - (v - s.y0) / (s.y1 - s.y0) * (s.h - s.t - s.b)
    def line(s, a, b, c, d, **k): s.p.append(f'<line x1="{s.x(a):.1f}" y1="{s.y(b):.1f}" x2="{s.x(c):.1f}" y2="{s.y(d):.1f}" ' + " ".join(f'{m.replace("_","-")}="{n}"' for m, n in k.items()) + "/>")
    def text(s, a, b, t, dx=0, dy=0, anchor="start", size=15, fill=INK, weight="400"): s.p.append(f'<text x="{s.x(a)+dx:.1f}" y="{s.y(b)+dy:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{fill}">{t}</text>')
    def dot(s, a, b, r=6, fill=BLUE, stroke="#ffffff"): s.p.append(f'<circle cx="{s.x(a):.1f}" cy="{s.y(b):.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
    def axes(s, xt, yt, xn, yn, fmt=str):
        for v in yt: s.line(s.x0, v, s.x1, v, stroke=RULE, stroke_width=1); s.text(s.x0, v, fmt(v), dx=-8, dy=5, anchor="end", fill=GREY)
        for v in xt: s.line(v, s.y0, v, s.y1, stroke=RULE, stroke_width=1); s.text(v, s.y0, fmt(v), dy=20, anchor="middle", fill=GREY)
        s.text(s.x1, s.y0, xn, dy=44, anchor="end", fill=GREY); s.p.append(f'<text x="6" y="17" font-size="15" fill="{GREY}">{yn}</text>')
    def save(s, name): (F / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" font-family="Segoe UI, Fira Sans, Arial, sans-serif">' + "".join(s.p) + "</svg>\n", encoding="utf-8")
m = Map(640, 470, 32, 48)
pts = [(m.x(20), m.y(40)), (m.x(0), m.y(20)), (m.x(0), m.y(0))]
m.p.append('<polygon points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b in pts) + f'" fill="{SOFT}"/>')
m.axes([0, 10, 20, 30], [0, 10, 20, 30, 40], "Parents with high education, per cent with decay", "Parents with low education, per cent with decay")
m.line(0, 0, 32, 32, stroke=GREY, stroke_width=1.5); m.text(27.5, 27.5, "no inequality", dx=8, dy=20, fill=GREY)
m.line(0, 20, 27, 47, stroke=INK, stroke_width=2, stroke_dasharray="8 5"); m.text(23.3, 43.3, "difference 20 points", dx=14, dy=20)
m.line(0, 0, 23.5, 47, stroke=INK, stroke_width=2); m.text(22.6, 45.2, "ratio 2", dx=-14, dy=0, anchor="end")
m.line(20, 40, 8, 24, stroke=BLUE, stroke_width=2.5)
m.dot(20, 40); m.text(20, 40, "2005", dx=12, dy=30, weight="600"); m.dot(8, 24); m.text(8, 24, "2025", dx=-10, dy=22, anchor="end", weight="600", fill=BLUE)
m.text(0.5, 17, "smaller difference,", dy=0, size=14, fill=BLUE); m.text(0.5, 17, "larger ratio", dy=18, size=14, fill=BLUE)
m.save("map.svg")
m = Map(640, 540, 1180, 1800)
f = lambda v: f"{v:,}"
m.axes([0, 200, 400, 600, 800, 1000], [0, 300, 600, 900, 1200, 1500, 1800], "Men with high education, deaths per 100,000 and year", "Men with low education, deaths per 100,000 and year", f)
m.line(0, 0, 1180, 1180, stroke=GREY, stroke_width=1.5); m.text(900, 900, "no inequality", dx=10, dy=24, fill=GREY)
r = 1522 / 841; m.line(0, 0, 1800 / r, 1800, stroke=INK, stroke_width=1.2, stroke_dasharray="2 4"); m.text(330, 330 * r, "ratio 1.81", dx=-12, dy=-4, anchor="end")
import math
for a, b, c, d in [(997, 1655, 629, 1296), (800, 1488, 506, 1063), (841, 1522, 605, 1107)]:
    X0, Y0, X1, Y1 = m.x(a), m.y(b), m.x(c), m.y(d); an = math.atan2(Y1 - Y0, X1 - X0)
    m.p.append(f'<line x1="{X0:.1f}" y1="{Y0:.1f}" x2="{X1 - 9*math.cos(an):.1f}" y2="{Y1 - 9*math.sin(an):.1f}" stroke="{BLUE}" stroke-width="2.5"/>')
    m.p.append('<polygon points="' + " ".join(f"{X1 + r*math.cos(an + t):.1f},{Y1 + r*math.sin(an + t):.1f}" for r, t in [(0, 0), (14, math.pi - 0.42), (14, math.pi + 0.42)]) + f'" fill="{BLUE}"/>')
    m.p.append(f'<circle cx="{X0:.1f}" cy="{Y0:.1f}" r="5" fill="#ffffff" stroke="{BLUE}" stroke-width="2.5"/>')
m.text(997, 1655, "Finland", dx=12, dy=5, weight="600"); m.text(841, 1522, "Scotland", dx=-4, dy=-14, anchor="end", weight="600"); m.text(800, 1488, "Switzerland", dx=-13, dy=-1, anchor="end", weight="600")
m.save("countries.svg")
