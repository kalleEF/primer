import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/occupational-status-and-prestige"
edit(D + "/explainer.md", [
 ("Two well-known scales give a number to each of their occupations. Both end between 78 and 89, and a higher number means a higher position.",
  "Two well-known scales give a number to each of their occupations. [The first one ends at 78, the second one at 89, and a higher number means a higher position.]{C26}"),
 ("On one scale, the farmer stands beside the clerk. On the other, he stands beside the cleaner. Is one of the scales wrong? Make a guess what the two scales ask.",
  "On one scale, farmers stand beside clerks. On the other, they stand beside cleaners. Is one of the scales wrong? Make a guess what the two scales ask."),
 ("- **Repeat the analysis with a second scale,** and report it in the appendix. [The same review recommends this.]{C14}\n",
  "- **Repeat the analysis with a second measure,** and report it. [The same review recommends this.]{C14}\n\nJan Hovanec and colleagues (2018) did so for lung cancer, with data on 17,021 patients and 20,885 other people. [With four groups of ISEI, the odds of men in the lowest group were 1.84 times those in the highest. With three classes of ESeC, they were 1.53 times as high.]{C25} Both measures show the gradient, and this makes the result stronger. The two numbers themselves are no contest between the measures. [The lowest group of ISEI ends at 29 points]{C25}, while a third class holds many more occupations. The more extreme the groups, the larger the ratio.\n"),
])
