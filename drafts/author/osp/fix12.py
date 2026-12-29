import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/occupational-status-and-prestige"
edit(D + "/explainer.md", [
 ("Farmers are respected, and on average they have little schooling and a low income. This primer", "Farmers are respected, and in the data behind the second scale, they have little schooling and a low income on average. This primer"),
 ("The respect for their work differs, and so do their schooling, their money and what a working day does to their backs.", "They differ in the respect for their work. They also differ in schooling, in money and in the strain of a working day."),
 ("[With age and smoking in the model, the odds of men in the lowest of four groups of ISEI were 1.84 times those in the highest. With three classes of ESeC, they were 1.53 times as high.]{C25}",
  "The odds count the patients for each person without cancer. [With age and smoking in the model, the odds of men in the lowest of four groups of ISEI were 1.84 times those in the highest. By ESeC, the odds of the working class were 1.53 times those of managers and professionals.]{C25}"),
 ("A small group at the very end can lie further from the other end than half of all men.", "A small group at the very end usually differs more from the top than a group that holds half of all men."),
 ("The mixture has critics among sociologists as well.", "The mixture of schooling and income also has critics among sociologists."),
 ("50 points mean that these are the median earnings of the country.]{C29}", "50 points mean that they equal the median earnings of the country.]{C29}"),
 ("ISEI-08 (Ganzeboom 2010, list with decimals)", "ISEI-08 (Ganzeboom, list with decimals)"),
])
