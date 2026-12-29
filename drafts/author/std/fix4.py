import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
from resolve import resolve
D = "/home/claude/work/v16/draft/age-standardisation"; P = "/home/claude/work/v16/p/std/"
t = open(P + "toy.html").read(); t = t.replace("Standard with 10%", "Standard 10%").replace("Standard with 30%", "Standard 30%"); open(P + "toy.html", "w").write(t)
edit(P + "build.py", [("Gustafson saw no serious problem for practical purposes, although he presumed that the age structures do not differ markedly. Court and Cheng call the results robust.", "Gustafson saw no serious problem in practice, on the presumption that the ages of the populations are not very different. Court and Cheng call the results robust.")])
edit(D + "/practice/practice.Rmd", [("The practice takes about 40 minutes.", "The practice takes about 45 minutes.")])
edit(D + "/package.json", [('"explainer": 26,', '"explainer": 28,'), ('"case": 10,', '"case": 12,'), ('"practice": 40', '"practice": 45')])
