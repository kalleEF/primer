import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/measures-of-social-position/figures/"
# When in life each measure is settled: the name stands above each bar, so that letters stay large on a phone
W, H, LEFT, WIDE = 480, 424, 12, 456
p = Panel(LEFT, 12, WIDE, 350, (0, 80), (0, 5))
for v in range(0, 81, 20):
    p.line([(v, 0), (v, 5)], stroke=RULE, stroke_width=1)
    p.text(v, 0, str(v), dy=22, anchor="start" if v == 0 else "end" if v == 80 else "middle", size=16, fill=GREY)
p.text(40, 0, "Age in years", dy=46, anchor="middle", size=16, fill=GREY)
rows = [("Position of the parents", 4, [(0, 18, SOFT)], [(1, "childhood")]),
        ("Education", 3, [(6, 27, BLUE), (27, 80, SOFT)], [(6.8, "school, training"), (29, "stays the same")]),
        ("Job", 2, [(20, 65, BLUE), (65, 80, SOFT)], [(22, "can change"), (66, "last job")]),
        ("Income", 1, [(20, 80, BLUE)], [(22, "changes from year to year")]),
        ("Subjective status", 0, [(16, 80, BLUE)], [(18, "can change at any time")])]
for name, y, bars, words in rows:
    p.text(0, y + 0.66, name, size=17, weight="600", halo=True)
    for a, b, c in bars: p.rect(a, b, y + 0.12, y + 0.56, fill=c, stroke=BLUE, stroke_width=1)
    for x, w in words:
        dark = any(a <= x < b and c == BLUE for a, b, c in bars); p.text(x, y + 0.34, w, dy=5, size=15 if "training" in w else 16, fill="#ffffff" if dark else INK)
save(D + "life.svg", W, H, p)
# One line, two cuts
p = Panel(44, 34, 420, 290, (0, 100), (0, 32))
p.axes([0, 20, 40, 60, 80, 100], [0, 10, 20, 30], "Place in the ranking, per cent", "Poor health, per cent")
f = lambda x: 30 - 0.2 * x
for a, b in [(0, 100 / 3), (200 / 3, 100)]: p.rect(a, b, 0, f((a + b) / 2), fill=SOFT, stroke=BLUE, stroke_width=1.5)
for a, b in [(0, 10), (90, 100)]: p.rect(a, b, 0, f((a + b) / 2), fill="none", stroke=WARM, stroke_width=2.4)
p.line([(0, 30), (100, 10)], stroke=INK, stroke_width=2.6)
p.text(6, 29, "29", dy=-9, anchor="middle", size=16, weight="600", fill=WARM, halo=True); p.text(95, 11, "11", dy=-10, anchor="middle", size=16, weight="600", fill=WARM, halo=True)
p.text(21, 26.7, "26.7", dy=48, anchor="middle", size=16, weight="600", fill=BLUE); p.text(78, 13.3, "13.3", dy=26, anchor="middle", size=16, weight="600", fill=BLUE)
p.text(50, 7.4, "tenths:", anchor="middle", size=16, weight="600", fill=WARM); p.text(50, 5.4, "18 points", anchor="middle", size=16, weight="600", fill=WARM)
p.text(50, 3, "thirds:", anchor="middle", size=16, weight="600", fill=BLUE); p.text(50, 1, "13.3 points", anchor="middle", size=16, weight="600", fill=BLUE)
save(D + "cuts.svg", 480, 384, p)
