import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/absolute-and-relative-inequality/"
edit(D + "practice/data.json", [("Source: INE and Ministerio de Sanidad, ENSE 2011-2012 and ESdE 2023, from the R package enseResp (changed 3 June 2026), retrieved 29 December 2026.", "Source: INE, Ministerio de Sanidad, ENSE 2011-2012 and ESdE 2023, from R package enseResp (changed 3 June 2026), retrieved 29 December 2026.")])
edit(D + "case.md", [("The thin line shows this for Scotland.", "The dotted line shows this for Scotland."), ("almost along a thin line from the corner on which the ratio is 1.81.]", "almost along a dotted line from the corner on which the ratio is 1.81.]")])
