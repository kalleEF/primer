import sys, random, math; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/multilevel-models/"
# Two cities, one above the other, so that the letters stay large on a phone
def city(oy, icc, title, seed, last):
    random.seed(seed); sd = 12.65; p = Panel(52, oy, 416, 206, (0.3, 12.7), (80, 172))
    p.axes([], [100, 130, 160], "Twelve neighbourhoods" if last else "", "", grid=False)
    levels = [130 + sd * math.sqrt(icc) * z for z in (-1.6, -1.15, -0.8, -0.55, -0.3, -0.1, 0.1, 0.3, 0.55, 0.8, 1.15, 1.6)]; random.shuffle(levels)
    p.line([(0.3, 130), (12.7, 130)], stroke=GREY, stroke_width=1.2, stroke_dasharray="4 4")
    for i, m in enumerate(levels):
        zs = [random.gauss(0, 1) for _ in range(22)]; a = sum(zs) / 22; s = math.sqrt(sum((z - a) ** 2 for z in zs) / 22)
        for z in zs: p.dot(i + 1 + random.uniform(-0.22, 0.22), m + sd * math.sqrt(1 - icc) * (z - a) / s, 2.8, fill="#9fb0e6", w=0.6)
        p.line([(i + 0.62, m), (i + 1.38, m)], stroke=WARM, stroke_width=4.5)
    p.raw(6, oy - 26, title, size=17, weight="600"); p.raw(6, oy - 8, "Blood pressure, mmHg", size=15, fill=GREY); return p
save(D + "figures/two_cities.svg", 480, 574, city(50, 0.05, "First city: places hold 5 per cent", 4, False), city(324, 0.5, "Second city: places hold 50 per cent", 4, True))
