import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/decomposing-the-concentration-index/"; P = "/home/claude/work/v16/p/dci/"
edit(D + "explainer.md", [
 ("[Roselinde Kessels and Guido Erreygers (2016) call it misleading to put the ranking variable into the regression.]{C6}", "[Roselinde Kessels and Guido Erreygers (2016) call it misleading to put the ranking variable into the regression.]{C21}"),
 ("This does not happen with a linear model, but the authors reject it as well, because it ignores that the outcome is yes or no.", "With a linear model, the sum stays the same. The authors reject this model as well, because it ignores that the outcome is yes or no."),
])
edit(P + "build.py", [
 ('Kessels and Erreygers call this an artefact, with which nothing has been explained, and including the ranking variable misleading. They advise to leave it out."', 'Nothing has been explained by this."'),
 ('p.claim("C19", "number"', 'p.claim("C21", "position", "Kessels and Erreygers hold that it is misleading to include the ranking variable, or income as its close relative, in the regression. The small rest is then an artefact, and leaving the variable out is good practice.", [("S2", "section The health-oriented decomposition, last paragraphs, and section The rank-oriented decomposition")])\np.claim("C19", "number"'),
 ("The article does not name it, but the index calculated from its first table only fits the printed one after division by 1 minus the mean.", "The article does not name it. The index calculated from its first table only fits the printed one after division by 1 minus the mean."),
 ("[(58.7, \"This is a limit in per cent.", "[(58.657, \"This is a limit in per cent."), ("[(104.4, \"This is a limit in per cent.", "[(104.368, \"This is a limit in per cent."), ("(-0.110, \"This is a limit of the index.", "(-0.11006, \"This is a limit of the index."),
])
edit(D + "practice/practice.Rmd", [
 ("```{r function}\ndecompose <- function(d, formula) {", "```{r function}\n# Index, two contributions and rest for one table of people\ndecompose <- function(d, formula) {"),
 ("  \"The ranking is no number, for example a bracket as text\" = is.numeric(own[[my_ranking]]),\n", "  \"The ranking is no number, for example a bracket as text\" = is.numeric(own[[my_ranking]]),\n\n  # With 1 for yes and 2 for no, the results would be wrong without a message\n"),
])
edit(D + "sheet.md", [
 ("# dt: rows of people. outcome (yes/no as 1/0, or a number), income, weight, x1...\n", "# dt: rows of people. outcome (yes/no as 1/0, or a number), income, weight, x\n"),
 ("S1 S2 S3 S6 S11", "S1 S2 S3 S6"),
])
s = open(D + "sheet.md").read(); i = s.index("```r"); j = s.index("```", i + 4); L = s[i + 5:j].rstrip("\n").split("\n"); print(len(L), max(len(x) for x in L), [x for x in L if len(x) > 80])
