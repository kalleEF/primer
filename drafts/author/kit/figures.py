import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/kitagawa-decomposition/figures/"
p = Panel(60, 40, 560, 370, (0, 100), (5, 45))
p.axes([0, 25, 50, 75, 100], [10, 20, 30, 40], "Adults with low education, per cent", "Adults in poor health, per cent")
p.line([(0, 15), (100, 40)], stroke=BLUE, stroke_width=2.5); p.line([(0, 14), (100, 38)], stroke=WARM, stroke_width=2.5)
p.line([(0, 14.5), (100, 39)], stroke=GREY, stroke_width=1.4, stroke_dasharray="5 5")
m = lambda s: 14.5 + 0.245 * s
p.line([(25, m(25)), (60, m(25))], stroke=INK, stroke_width=1.4, stroke_dasharray="2 4"); p.line([(60, m(25)), (60, m(60))], stroke=INK, stroke_width=3)
p.text(60, 23.5, "composition: 8.6 points", dx=12, dy=5, weight="600")
p.dot(60, 30, 7, BLUE); p.text(60, 30, "North 60 | 30", dx=-12, dy=-12, anchor="end", weight="600", fill=BLUE)
p.dot(25, 20, 7, WARM); p.text(25, 20, "South 25 | 20", dx=10, dy=28, weight="600", fill=WARM)
p.text(100, 40, "North", dy=-10, anchor="end", fill=BLUE); p.text(100, 38, "South", dy=30, anchor="end", fill=WARM)
p.text(2, 34, "rates: 1.4 points", weight="600"); p.text(2, 34, "between the two lines", dy=20, size=14); p.arrow(20, 30.2, 42, 25.9, INK, 1.6)
save(D + "lines.svg", 640, 460, p)
