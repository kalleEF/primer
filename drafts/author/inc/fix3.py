import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/measuring-income/"
edit("/home/claude/work/v16/p/inc/toy.html", [
 ('  if (!secret("line")) plan.line([[values.line, 0], [values.line, 5]], "border");\n  list.forEach((home, index) => {\n    const level = 4.3 - index;\n',
  '  list.forEach((home, index) => {\n    const level = 4.3 - index;\n    // The line leaves the names free\n    if (!secret("line")) plan.line([[values.line, level - 0.45], [values.line, level + 0.2]], "border");\n'),
])
edit(D + "sheet.md", [
 ('''# dt: one row per person. household, income (net, of the whole household), adults
# (14 or older), children (under 14), outcome (0/1 or a number), weight
''', '''# dt: one row per person. household, income (net, of the household), adults (14
# or older), children (under 14), outcome (0/1 or a number), weight
'''),
 ('''draws <- replicate(500, both(dt[.(sample(ids, replace = TRUE)),
  allow.cartesian = TRUE]))
''', '''new <- function() dt[.(sample(ids, replace = TRUE)), allow.cartesian = TRUE]
draws <- replicate(500, both(new()))
'''),
])
s = open(D + "sheet.md").read(); code = s.split("```r\n")[1].split("```")[0].rstrip("\n").split("\n"); print(len(code), max(len(l) for l in code)); print("\n".join(code))
