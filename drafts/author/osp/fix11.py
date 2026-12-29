import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/occupational-status-and-prestige"
edit(D + "/explainer.md", [
 ("The practice repeats it with real data from Poland, where 9 per cent of the people between 25 and 64 work on a farm or did so in their last job.",
  "The practice repeats it with real data from Poland. [There, 9 per cent of the people between 25 and 64 sell the products of a farm of their own or did so in their last job.]{C27}"),
])
edit("/home/claude/work/v16/p/osp/build.py", [
 ("(0.05, \"This is close to the gradient per point, divided once more. Per point it is 0.09.\")", "(0.05, \"You divided by 18. The 0.9 points belong to a step of 10 points, and a standard deviation is 1.8 such steps.\")"),
])
