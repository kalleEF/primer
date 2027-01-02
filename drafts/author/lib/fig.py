"""Small helper for the figures of a package: Panel draws on a plane with axes, save() writes one SVG with one or more panels"""
from pathlib import Path
import math
INK, GREY, BLUE, RULE, SOFT, WARM = "#1b2c4f", "#51607c", "#2446c8", "#c9d3e1", "#dfe6fa", "#b4540a"
class Panel:
    def __init__(s, x, y, w, h, xr, yr): s.ox, s.oy, s.w, s.h, s.xr, s.yr, s.p = x, y, w, h, xr, yr, []
    def x(s, v): return s.ox + (v - s.xr[0]) / (s.xr[1] - s.xr[0]) * s.w
    def y(s, v): return s.oy + s.h - (v - s.yr[0]) / (s.yr[1] - s.yr[0]) * s.h
    def _a(s, k): return " ".join(f'{m.replace("_", "-")}="{n}"' for m, n in k.items())
    def line(s, pts, **k):
        k = {"stroke": INK, "stroke_width": 2, "fill": "none", **k}
        s.p.append('<path d="M' + "L".join(f"{s.x(a):.1f} {s.y(b):.1f}" for a, b in pts) + f'" {s._a(k)}/>')
    def area(s, pts, **k): s.line(pts + pts[:1], **{"stroke": "none", "fill": SOFT, **k})
    def rect(s, a0, a1, b0, b1, **k):
        k = {"fill": SOFT, "stroke": BLUE, "stroke_width": 1.5, **k}
        s.p.append(f'<rect x="{s.x(a0):.1f}" y="{s.y(b1):.1f}" width="{s.x(a1) - s.x(a0):.1f}" height="{s.y(b0) - s.y(b1):.1f}" {s._a(k)}/>')
    def dot(s, a, b, r=5, fill=BLUE, stroke="#ffffff", w=1.5): s.p.append(f'<circle cx="{s.x(a):.1f}" cy="{s.y(b):.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>')
    def text(s, a, b, t, dx=0, dy=0, anchor="start", size=15, fill=INK, weight="400", halo=False): s.raw(s.x(a) + dx, s.y(b) + dy, t, anchor, size, fill, weight, halo)
    def raw(s, x, y, t, anchor="start", size=15, fill=INK, weight="400", halo=False): s.p.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{fill}"' + (' stroke="#ffffff" stroke-width="4" paint-order="stroke"' if halo else "") + f'>{t}</text>')
    def arrow(s, a, b, c, d, color=BLUE, w=2.5):
        X0, Y0, X1, Y1 = s.x(a), s.y(b), s.x(c), s.y(d); an = math.atan2(Y1 - Y0, X1 - X0)
        s.p.append(f'<line x1="{X0:.1f}" y1="{Y0:.1f}" x2="{X1 - 9 * math.cos(an):.1f}" y2="{Y1 - 9 * math.sin(an):.1f}" stroke="{color}" stroke-width="{w}"/>')
        s.p.append('<polygon points="' + " ".join(f"{X1 + r * math.cos(an + t):.1f},{Y1 + r * math.sin(an + t):.1f}" for r, t in [(0, 0), (14, math.pi - 0.42), (14, math.pi + 0.42)]) + f'" fill="{color}"/>')
    def axes(s, xt=(), yt=(), xn="", yn="", xf=str, yf=str, grid=True, title=""):
        for v in yt:
            if grid: s.line([(s.xr[0], v), (s.xr[1], v)], stroke=RULE, stroke_width=1)
            s.text(s.xr[0], v, yf(v), dx=-8, dy=5, anchor="end", fill=GREY)
        for v in xt: s.text(v, s.yr[0], xf(v), dy=20, anchor="middle", fill=GREY)
        s.line([(s.xr[0], s.yr[0]), (s.xr[1], s.yr[0])], stroke=GREY, stroke_width=1.2)
        if xn: s.text(s.xr[1], s.yr[0], xn, dy=42, anchor="end", fill=GREY)
        if yn: s.raw(6, s.oy - 14, yn, fill=GREY)
        if title: s.raw(s.ox + s.w / 2, s.oy - 14, title, "middle", weight="600")
def save(path, w, h, *panels):
    Path(path).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Segoe UI, Fira Sans, Arial, sans-serif">' + "".join(x for p in panels for x in p.p) + "</svg>\n", encoding="utf-8")
