import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/occupational-status-and-prestige"
edit(D + "/explainer.md", [
 ("[With four groups of ISEI, the odds of men in the lowest group were 1.84 times those in the highest. With three classes of ESeC, they were 1.53 times as high.]{C25} Both measures show the gradient, and this makes the result stronger. The two numbers themselves are no contest between the measures. [The lowest group of ISEI ends at 29 points]{C25}, while a third class holds many more occupations. The more extreme the groups, the larger the ratio.",
  "[With age and smoking in the model, the odds of men in the lowest of four groups of ISEI were 1.84 times those in the highest. With three classes of ESeC, they were 1.53 times as high.]{C25} Both measures show the gradient, and this makes the result stronger. The two numbers are no contest between the measures, though. [Of the men without cancer, the lowest group of ISEI holds 14 per cent, the working class of ESeC 49 per cent.]{C25} A small group at the very end can lie further from the other end than half of all men."),
])
