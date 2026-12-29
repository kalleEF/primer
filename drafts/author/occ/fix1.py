import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/occupational-class"
edit(D + "/explainer.md", [
 ("[The European statistical office later built a scheme of its own, the European Socio-economic Groups (ESeG). It leaves out supervision and the size of the firm on purpose, because supervision had been hard to measure and many surveys do not ask for it.]{C11}",
  "[Statistical offices in Europe later built another scheme for the statistics of the Union, the European Socio-economic Groups (ESeG). It leaves out supervision and the size of the firm on purpose, because supervision had been hard to measure.]{C11}"),
 ("He has no boss, and he has no paid sick leave either.", "He has no boss, and he has no employer who pays him when he is ill."),
 ("In the version with three classes, farmers and people with a small business stand in the middle. Their health need not be in the middle. In many countries, farmers are a small group with special conditions. If they are joined with office clerks, the \"intermediate\" class can mean something different in each country. Show them separately if your sample is large enough.",
  "In the version with three classes, farmers and people with a small business stand in the middle. Their health need not be in the middle. [In the European comparison, farmers were a very small group everywhere except in Lithuania, and there they had the worst health.]{C23} If they are joined with office clerks, the \"intermediate\" class means something different in each country. Show them separately if your sample is large enough."),
])
