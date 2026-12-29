import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/absolute-and-relative-inequality/"; P = "/home/claude/work/v16/p/abs/"
edit(P + "build.py", [("Waiting became rarer, 18 and 6 per cent are left. The difference fell to 12 points, the ratio rose to 3.0.", "Waiting fell to 18 and 6 per cent. The difference fell to 12 points, and the ratio rose to 3.0.")])
edit(D + "practice/data.json", [("Reuse and change are allowed for all purposes if source and date are named and nothing is distorted (legal notice of the Ministry of Health of Spain). Source: INE and Ministerio de Sanidad, ENSE 2011-2012 and ESdE 2023, from the R package enseResp, last changed on 3 June 2026, retrieved on 29 December 2026. All results are those of the primer.",
 "Reuse and change allowed if source and date are named and nothing is distorted (legal notice, Ministry of Health of Spain). Source: INE and Ministerio de Sanidad, ENSE 2011-2012 and ESdE 2023, from the R package enseResp (changed 3 June 2026), retrieved 29 December 2026. Results are those of the primer.")])
