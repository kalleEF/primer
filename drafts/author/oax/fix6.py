import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/oaxaca-blinder-decomposition"
edit(D + "/sheet.md", [
 ('''  c(tapply(each[-1], factor(rep(x, k), x), sum), composition = sum(each), remaining = gap - sum(each),
    with_1 = sum(d * a$b), with_2 = sum(d * b$b)) # coefficients of 1 or of 2
''', '''  c(tapply(each[-1], factor(rep(x, k), x), sum), composition = sum(each),
    remaining = gap - sum(each),
    with_1 = sum(d * a$b), with_2 = sum(d * b$b)) # coefficients of 1 or of 2
'''),
 ('''result <- parts(r1, r2)
cbind(result, t(apply(draws, 1, quantile, c(0.025, 0.975))))
''', '''cbind(result = parts(r1, r2), t(apply(draws, 1, quantile, c(0.025, 0.975))))
'''),
])
edit(D + "/practice/sheet_test.R", [
 ("## ---- after ----\n", "## ---- after ----\n# The result of the lines, without the intervals\nresult <- parts(r1, r2)\n\n"),
])
