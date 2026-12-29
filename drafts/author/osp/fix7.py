import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/occupational-status-and-prestige"
edit(D + "/tutor.md", [
 ("The state holds `scale` (0 prestige, 1 status score, for the second picture), `weight` (per cent of schooling in the recipe), `farmers` (per cent of the farmers in poor health), `counted` (0 = farmers left out) and `nursePay` (pay of nurses in 1,000 euros).",
  "The state holds five values. `scale` is 0 for prestige and 1 for the status score, and it changes the second picture. `weight` is the per cent of schooling in the recipe. `farmers` is the per cent of farmers in poor health, and `counted` is 0 if they are left out. `nursePay` is the pay of nurses in 1,000 euros."),
 ("2. Healthy farmers: with 10 in place of 30 per cent of them in poor health, the link with the status score goes from −7.3 to −5.1 points per standard deviation, the one with prestige from −6.1 to −5.9.",
  "2. Healthy farmers: with 10 in place of 30 per cent of them in poor health, the link with the status score goes from −7.3 to −5.1 points per standard deviation. The one with prestige goes from −6.1 to −5.9."),
])
edit("/home/claude/work/v16/p/osp/build.py", [
 ("An article reports: \\\"Compared with men in unskilled jobs, men in respected professions had 1.3 times as many burnouts, after adjustment for education, income, class and working hours.\\\" In a table,",
  "An article compares men in respected professions with men in unskilled jobs. \\\"After adjustment for education, income, class and working hours, the professionals had 1.3 times as many burnouts.\\\" In a table,"),
 ("The reason lies in their place: farmers stand near the bottom of the status score, and 12 per cent of them are dissatisfied with their health, fewer than the 15 per cent among the other people there.",
  "The reason lies in their place: farmers stand near the bottom of the status score. Of the farmers, 12 per cent are dissatisfied with their health, and of the other people there 15 per cent."),
])
