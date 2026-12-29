import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/occupational-status-and-prestige"
edit(D + "/case.md", [
 ("[On average, women with high prestige had more education and a higher income than the others, and nearly all worked in non-manual jobs.]{C20} The model asks how often they would be absent compared with people of the same education, income, class and sector. Education, income and class explain lower absence, so the expected number for these women is low, and what they really have looks high against it.",
  "[High prestige goes along with an academic education, a high income and higher non-manual jobs.]{C20} People like this are absent less often. So the model expects few days for women with high prestige, and what they really have looks high against it."),
 ("A reader should be told, and here the article shows both numbers without a comment on their contradiction.", "A reader should be told. The article shows both numbers and does not discuss why they differ."),
])
edit(D + "/explainer.md", [
 ("[Across 130 occupations, the two lists go together closely, with a correlation of 0.89.]{C7}", "[Across 127 occupations, the two lists go together closely, with a correlation of 0.89.]{C7}"),
 ("Clerks, electricians and teachers lie in the middle of the cloud.", "Lorry drivers, office clerks and nurses lie in the cloud between them."),
])
p = "/home/claude/work/v16/p/osp/figures.py"; t = open(p).read()
for a, b in [(', 234: ("primary teachers", 12, 16, "start"), 231: ("university teachers", -2, 26, "middle")', ''), ('222: ("nurses, midwives", 12, 4, "start")', '222: ("nurses and midwives", 12, 16, "start")')]:
    assert t.count(a) == 1; t = t.replace(a, b)
open(p, "w").write(t)
