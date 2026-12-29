import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from fig import *
D = "/home/claude/work/v16/draft/decomposing-the-concentration-index/figures/"
p = Panel(60, 44, 560, 330, (0, 1), (0, 0.4))
p.axes([0, 0.2, 0.4, 0.6, 0.8, 1], [0, 0.1, 0.2, 0.3, 0.4], "Share of all pain that goes along with the characteristic", "Own concentration index (size)")
p.rect(0, 0.36, 0, 2/9, fill=BLUE, fill_opacity=0.35, stroke=BLUE, stroke_width=2)
p.rect(0.36, 0.60, 0, 1/3, fill=WARM, fill_opacity=0.35, stroke=WARM, stroke_width=2)
p.text(0.18, 0.135, "low education", anchor="middle", weight="600"); p.text(0.18, 0.135, "0.36 × 0.22 = 0.08", dy=22, anchor="middle")
p.text(0.48, 0.175, "no job", anchor="middle", weight="600"); p.text(0.48, 0.175, "0.24 × 0.33 = 0.08", dy=22, anchor="middle", size=14)
p.text(0.80, 0.035, "all other pain is", anchor="middle", size=14); p.text(0.80, 0.035, "spread evenly: no height", dy=19, anchor="middle", size=14)
save(D + "areas.svg", 640, 440, p)
