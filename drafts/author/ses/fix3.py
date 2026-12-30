import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/indices-of-socioeconomic-status"
edit("/home/claude/work/v16/p/ses/build.py", [
 ("In the German surveys, a missing household income is estimated with a regression on age, education, occupation and the average income of the region, plus a random error. In the survey of 2009, 0.4 per cent of the people then had no index, in the examination survey for adults 3.4 per cent.",
  "In the German surveys, a missing household income is estimated with a regression on age, education, occupation and the average income of the region. In the survey of 2009, a random error was added. There, 0.4 per cent of the people had no index in the end, in the examination survey for adults 3.4 per cent."),
 ("The random error brings this scatter back. The German surveys therefore add one.", "The random error brings this scatter back. The German survey of 2009 therefore added one."),
 ("compared with a model with age and sex. The index alone improved it by 16 per cent.", "compared with a model with age, sex and the source of the data. The index alone improved it by 16 per cent."),
])
edit(D + "/explainer.md", [
 ("[The German surveys predict it from age, education, occupation and the average income of the region, and add a random error.]{C15} The random part is no trick.",
  "[The German surveys predict it from age, education, occupation and the average income of the region. In the survey of 2009, a random error was added.]{C15} The random part is no trick."),
])
edit("/home/claude/work/v16/p/ses/toy.html", [
 ("label: \"More with each step less education\"", "label: \"Per step less education\""), ("label: \"More with each step less income\"", "label: \"Per step less income\""),
])
