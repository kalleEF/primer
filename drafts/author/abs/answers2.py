import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
from resolve import resolve
D = "/home/claude/work/v16/draft/absolute-and-relative-inequality"
edit(D + "/practice/practice.Rmd", [("The practice takes about 40 minutes.", "The practice takes about 45 minutes.")])
edit(D + "/package.json", [('"explainer": 29,', '"explainer": 32,'), ('"practice": 40', '"practice": 45')])
resolve(D, [
 ("F53", "The sheet says that the formulas need two independent samples, and a comment above svydesign() says what to write for a panel. The script for own data has a new switch, my_panel. I tested it with 4,000 simulated people who were asked twice: it gives the same interval as the differences within persons (-3.91 to 1.03 points), and without the switch it is too wide (-5.52 to 2.64)."),
 ("F62 F69", "The figure is drawn anew with both axes from 0, and a dotted line from the corner shows the ratio 1.81. The arrow of Scotland runs along it, the one of Switzerland leaves it. The text explains the corner as the point at which both rates are 0."),
 ("F63", "The task names the unit (a share, such as 0.05 for 5 points), and both checks of change_exercise answer 12.26 and 16.97 with a message. The first task answers 0.45, 0.95 and -2.71. The product of age and year is gone, see F70."),
 ("F64 F75 F79", "The question now says that both regions have the same number of adults."),
 ("F65 F73", "The check on vaccinations divides poor by rich throughout (0.95 and 0.83, and which lies further from 1). The answer on the dentist says which country is compared with which. The explainer now speaks of a wedge everywhere."),
 ("F66", "The two entries of the legend only appear while a comparison is drawn. The introduction says that both lines stay at the first place in the experiments."),
 ("F67", "The formula section of the sheet has the standard error from a published interval, and says that a change adds the squared standard errors of both years."),
 ("F68 F71 F80", "The section Limits says which numbers take age into account. The notes on the first task explain 0.95, 0.45 and -2.71 with their reasons and give the tutor a question on the older women. The list of objects includes the new ones."),
 ("F70 F77 F78", "The model with age groups is gone. The step first prints the gap in each age group, then gives all four groups the same ages with svystandardize(), the usual way of the linked primer. Men: 17.0 points in 2012, change 1.8 (-2.6 to 6.2). Women: 8.6 points in both years, change -0.1 (-4.2 to 4.1). The expected value, the second calculation from the cells, the explanation and the briefing follow. The text says that the small rise disappears, and no longer speaks of a fall."),
 ("F72", "The question shows only the levels and their sizes. The shares of smokers stand in the answer."),
 ("F74", "The sentence names Houweling and colleagues (2007), and the next section uses the short form."),
 ("F76", "The right option contains the shares again: waiting fell to 18 and 6 per cent."),
 ("F81", "The sentence now says that the wide intervals point to fewer deaths in the data of Scotland. C24 holds the differences with their intervals, and the new C39 the ratios with theirs."),
 ("F82", "The text and the licence name the date of the last update. The files themselves show none, so the licence gives the last change of the R package from which they come, 3 June 2026. The sentence on older women is replaced by the four numbers from the file."),
])
