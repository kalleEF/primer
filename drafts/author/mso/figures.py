import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/measures-of-social-position/figures/"
# When in life each measure is settled
p = Panel(196, 30, 448, 260, (0, 80), (0, 5))
for v in range(0, 81, 20):
    p.line([(v, 0), (v, 5)], stroke=RULE, stroke_width=1); p.text(v, 0, str(v), dy=22, anchor="middle", fill=GREY)
p.text(80, 0, "Age in years", dy=46, anchor="end", fill=GREY)
rows = [("Position of the parents", 4, [(0, 18, SOFT)], [(1, "home")]), ("Education", 3, [(6, 27, BLUE), (27, 80, SOFT)], [(7.5, "school, training"), (30, "stays the same")]),
        ("Job", 2, [(20, 65, BLUE), (65, 80, SOFT)], [(24, "can change"), (66.2, "last job")]), ("Income", 1, [(20, 80, BLUE)], [(24, "changes from year to year")]), ("Subjective status", 0, [(16, 80, BLUE)], [(24, "changes with life and comparison")])]
for name, y, bars, words in rows:
    p.raw(186, p.y(y + 0.5) + 6, name, "end", size=16, weight="600")
    for a, b, c in bars: p.rect(a, b, y + 0.2, y + 0.8, fill=c, stroke=BLUE, stroke_width=1)
    for x, w in words:
        dark = any(a <= x < b and c == BLUE for a, b, c in bars); p.text(x, y + 0.5, w, dy=5, size=15, fill="#ffffff" if dark else INK)
save(D + "life.svg", 660, 350, p)
# One line, two cuts
p = Panel(60, 40, 560, 330, (0, 100), (0, 32))
p.axes([0, 20, 40, 60, 80, 100], [0, 10, 20, 30], "Place in the ranking, per cent", "Poor health, per cent")
f = lambda x: 30 - 0.2 * x
for a, b in [(0, 100 / 3), (200 / 3, 100)]: p.rect(a, b, 0, f((a + b) / 2), fill=SOFT, stroke=BLUE, stroke_width=1.5)
for a, b in [(0, 10), (90, 100)]: p.rect(a, b, 0, f((a + b) / 2), fill="none", stroke=WARM, stroke_width=2.4)
p.line([(0, 30), (100, 10)], stroke=INK, stroke_width=2.6)
p.text(5, 29, "29", dy=-8, anchor="middle", weight="600", fill=WARM); p.text(95, 11, "11", dy=-10, anchor="middle", weight="600", fill=WARM)
p.text(18, 26.7, "26.7", dy=44, anchor="middle", weight="600", fill=BLUE); p.text(76, 13.3, "13.3", dy=26, anchor="middle", weight="600", fill=BLUE)
p.text(50, 6.2, "tenths: 18 points", anchor="middle", weight="600", fill=WARM); p.text(50, 2.6, "thirds: 13.3 points", anchor="middle", weight="600", fill=BLUE)
save(D + "cuts.svg", 640, 440, p)
