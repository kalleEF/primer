import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/oaxaca-blinder-decomposition/figures/"
p = Panel(60, 40, 560, 370, (0.5, 4), (50, 80))
p.axes([1, 2, 3, 4], [50, 60, 70, 80], "Income, 1,000 euros a month", "Mental health, points")
s = lambda x: 50.4 + 6 * x
c = lambda x: 58.8 + 4 * x
m = lambda x: 54.6 + 5 * x
p.line([(0.5, s(0.5)), (4, s(4))], stroke=WARM, stroke_width=2.5); p.line([(0.5, c(0.5)), (4, c(4))], stroke=BLUE, stroke_width=2.5)
p.line([(0.5, m(0.5)), (4, m(4))], stroke=GREY, stroke_width=1.4, stroke_dasharray="5 5")
p.line([(1.6, m(1.6)), (2.8, m(1.6))], stroke=INK, stroke_width=1.4, stroke_dasharray="2 4"); p.line([(2.8, m(1.6)), (2.8, m(2.8))], stroke=INK, stroke_width=3.4)
p.line([(2.2, s(2.2)), (2.2, c(2.2))], stroke=INK, stroke_width=3.4)
p.text(2.8, 65.0, "composition: 6.0", dx=12, dy=5, weight="600")
p.text(1.85, 74.2, "remaining: 4.0", anchor="end", weight="600"); p.text(1.85, 74.2, "at the average income", dy=20, size=14, anchor="end"); p.arrow(1.72, 71.9, 2.14, 66.6, INK, 1.6)
p.dot(1.6, 60, 7, WARM); p.text(1.6, 60, "single parents 1.6 | 60", dx=8, dy=28, weight="600", fill=WARM)
p.dot(2.8, 70, 7, BLUE); p.text(2.8, 70, "couples 2.8 | 70", dx=-6, dy=-16, anchor="end", weight="600", fill=BLUE)
save(D + "lines.svg", 640, 460, p)
