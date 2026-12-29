import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/measuring-income/"
edit(D + "sheet.md", [("  # Place in the row of all people. Equal incomes share the middle of their range", "  # Place in the row of people. Equal incomes share the middle of their range")])
edit(D + "practice/practice.Rmd", [('  weight = if (is.null(my_weight)) 1 else own[[my_weight]]\n)\nstopifnot(\n', '  weight = if (is.null(my_weight)) 1 else own[[my_weight]]\n)\n\n# The script stops with a message if one of these points is not true\nstopifnot(\n')])
