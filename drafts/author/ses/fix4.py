import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/indices-of-socioeconomic-status"
edit(D + "/practice/practice.Rmd", [
 ("Vocational education gets 2.2 points and secondary education 3.8. The step from secondary to tertiary education is as large as the two steps before it together, because the step in income is.",
  "Vocational education gets 2.2 points and secondary education 3.8. The step from secondary to tertiary education (3.2 points) is larger than the two steps before it together (2.8), because the step in income is."),
 ("They have a medium score, and 32 per cent of them smoke. This is not far from the 42 per cent in the lowest group.",
  "They have a medium score, and 32 per cent of them smoke, twice as many as among people with the opposite profile. One sentence about \"medium status\" cannot be right for both."),
])
