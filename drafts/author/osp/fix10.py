import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/occupational-status-and-prestige"
edit(D + "/explainer.md", [
 ("**Prestige** asks what others think.", "[An occupation stands for several things at once: respect, working conditions, hazards and income.]{C28} No single number can hold all of them. So each scale picks one side, and the two best-known ones pick different sides.\n\n**Prestige** asks what others think."),
])
