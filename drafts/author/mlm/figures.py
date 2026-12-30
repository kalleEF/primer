import sys, random, math; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/multilevel-models/"
def city(ox, icc, title, seed):
    random.seed(seed); sd = 12.65; p = Panel(ox, 66, 330, 290, (0, 13), (80, 180)); p.axes([], [80, 100, 120, 140, 160, 180] if ox < 100 else [], "Twelve neighbourhoods", "Blood pressure, mmHg" if ox < 100 else "", grid=False)
    levels = [130 + sd * math.sqrt(icc) * z for z in (-1.6, -1.15, -0.8, -0.55, -0.3, -0.1, 0.1, 0.3, 0.55, 0.8, 1.15, 1.6)]; random.shuffle(levels)
    p.line([(0.3, 130), (12.7, 130)], stroke=GREY, stroke_width=1.2, stroke_dasharray="4 4")
    for i, m in enumerate(levels):
        zs = [random.gauss(0, 1) for _ in range(22)]; a = sum(zs) / 22; s = math.sqrt(sum((z - a) ** 2 for z in zs) / 22)
        for z in zs: p.dot(i + 1 + random.uniform(-0.22, 0.22), m + sd * math.sqrt(1 - icc) * (z - a) / s, 2.6, fill="#9fb0e6", w=0.6)
        p.line([(i + 0.62, m), (i + 1.38, m)], stroke=WARM, stroke_width=4)
    p.raw(ox + 165, 18, title, "middle", size=16, weight="600"); return p
save(D + "figures/two_cities.svg", 760, 408, city(56, 0.05, "Places hold 5 per cent", 4), city(416, 0.5, "Places hold 50 per cent", 4))
