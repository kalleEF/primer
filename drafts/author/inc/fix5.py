import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/measuring-income/"
edit("/home/claude/work/v16/p/inc/toy.html", [("plan.line([[values.line, level - 0.45], [values.line, level + 0.2]], \"border\");", "plan.line([[values.line, Math.max(0, level - 0.45)], [values.line, level + 0.2]], \"border\");")])
edit(D + "practice/practice.Rmd", [("All lines fall from the lowest to the highest fifth. The line for total income falls most steeply, from 26 to 6 per cent.", "Three lines fall from each fifth to the next. The one for total income falls most steeply, from 26 to 6 per cent.")])
t = open("/home/claude/work/v16/p/inc/build.py").read()
t += '''p.record([
  ("passed", "check_refs.py confirmed 14 of 14 sources: nine in Crossref or OpenAlex, and five without an entry there by hand. The date of the page of Eurostat stands in its header, and the version of the R package Diagnoza dates from November 2015 in its own history."),
  ("passed_with_notes", "On DAY, all 27 statements were compared with the passage of their source, and each is supported. The handbook of the Canberra Group, the page of Eurostat, the chapter of the International Agency for Research on Cancer and the report on the Polish study were read through a tool that returns paraphrases or in excerpts, so their wording could not be compared. The order of the scales in table 2a of Karvonen and colleagues looks exchanged when compared with the Polish data, so the package does not use this table."),
  ("passed", "The figure and the R script of the toy example reproduce ten cases that were calculated with fractions from a list of single persons. The practice ran in an empty session, its numbers in the text were compared with the output, and the solutions agree with a second calculation in base R and with the lines of the cheat sheet. The interval of the last task agrees with a jackknife within the tolerance. The four questions with numbers, the worked examples of the explainer and those of the real-world example were calculated again by hand."),
  ("passed_with_notes", "The author wrote the key together with the questions, so this was no blind test. The independent learner answers all questions without the key. The questions in own words have not been marked by a separate agent yet."),
  ("passed", "The validator accepts the package. A script opened the page of the toy example, played its experiments and challenges, and found nothing wider than a window of 320 pixels. The author looked at pictures of the start page and of two experiments, at the figure of the explainer and at the plot of the practice.")])
'''
import datetime
d = datetime.date.today(); t = t.replace("On DAY, all 27", f"On {d.day} December 2026, all 27").replace('pack.DAY = "2026-12-30"', f'pack.DAY = "{d.isoformat()}"').replace('"created": "2026-12-30"', f'"created": "{d.isoformat()}"')
open("/home/claude/work/v16/p/inc/build.py", "w").write(t)
