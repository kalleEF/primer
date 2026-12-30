import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/alcohol-harm-paradox/"
p = Panel(0, 0, 680, 400, (0, 680), (400, 0)); P = p.p
def box(x, y, w, h, lines, fill="#ffffff", stroke=INK, dash=None, bold=False):
    P.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.8"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
    for i, t in enumerate(lines): p.raw(x + w / 2, y + h / 2 + 6 + (i - (len(lines) - 1) / 2) * 21, t, "middle", 17, weight="600" if bold and i == 0 else "400")
def mark(x, y, n): P.append(f'<circle cx="{x}" cy="{y}" r="15" fill="{WARM}"/>'); p.raw(x, y + 6, str(n), "middle", 17, "#ffffff", "700")
box(14, 150, 138, 64, ["Social", "position"], fill=SOFT)
box(258, 150, 168, 64, ["Drinking:", "amount and way"], fill=SOFT)
box(540, 150, 126, 64, ["Harm"], fill=SOFT)
box(258, 18, 168, 60, ["What the", "survey hears"], dash="6 5", stroke=GREY)
box(258, 252, 210, 58, ["Companions: smoking,", "weight, food"])
box(258, 326, 210, 58, ["Living conditions,", "stress, care"])
p.arrow(152, 172, 256, 172, color=INK, w=2); p.arrow(426, 182, 538, 182, color=INK, w=2)
p.arrow(342, 150, 342, 80, color=GREY, w=2)
p.arrow(256, 200, 154, 200, color=WARM, w=2)
P.append(f'<path d="M83 214 V355 H256 M83 281 H256" fill="none" stroke="{INK}" stroke-width="2"/>'); p.arrow(240, 281, 256, 281, color=INK, w=2); p.arrow(240, 355, 256, 355, color=INK, w=2)
P.append(f'<path d="M468 281 H582 M468 355 H624" fill="none" stroke="{INK}" stroke-width="2"/>'); p.arrow(582, 282, 582, 216, color=INK, w=2); p.arrow(624, 356, 624, 216, color=INK, w=2)
mark(342, 114, 1); mark(426, 150, 2); mark(526, 281, 3); mark(526, 355, 4); mark(205, 200, 5)
save(D + "figures/places.svg", 680, 400, p)
