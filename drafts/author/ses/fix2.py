import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/indices-of-socioeconomic-status"
edit(D + "/explainer.md", [
 ("[Nine combinations of school and training get points by the average earnings of people with this education: no degree 1.0, nine years of school with an apprenticeship 3.0, the Abitur with vocational training 4.8, a master's degree 7.0.]{C2}",
  "[There are nine combinations of school and training, with points by the average earnings of people with this education. No degree gives 1.0, nine years of school with an apprenticeship 3.0, the Abitur with vocational training 4.8 and a master's degree 7.0.]{C2}"),
 ("A colleague shows you two numbers from one survey: people with low education are obese 12 points more often than people with high education, and people with a low index score 9 points more often than people with a high score.",
  "A colleague shows you two numbers from one survey. Between low and high education, the gap in obesity is 12 points, and between a low and a high index score 9 points."),
 ("And the reader would never guess that income plays no role here.", "And the reader would never guess that income plays no role here. [A handbook on social inequalities in cancer warns of the same: composite measures may hide links that single measures show.]{C25}"),
])
edit(D + "/practice/practice.Rmd", [
 ("You will build an index like the one of the German health surveys for 14,331 people in Poland, look at people with equal scores and different lives, compare the gradients of the index and its parts, and see what happens to people whose income is unknown.",
  "You will build an index like the one of the German health surveys for 14,331 people in Poland, and look at people with equal scores and different lives. Then you compare the gradients of the index and its parts, and see what happens to people whose income is unknown."),
 ("For people with little education and a high income, it is misleading: they have a medium score, and 32 per cent of them smoke, which is not far from the 42 per cent in the lowest group.",
  "For people with little education and a high income, it is misleading. They have a medium score, and 32 per cent of them smoke. This is not far from the 42 per cent in the lowest group."),
 ("  default = \"even\"\n)]\nsame_score <- middle[,", "  default = \"even\"\n)]\n\n# Average score and both outcomes for each profile, in per cent\nsame_score <- middle[,"),
])
edit(D + "/practice/second_route.R", [
 ("people <- read.csv(\"data/people.csv\")\n", "library(data.table)\npeople <- read.csv(\"data/people.csv\")\n"),
 ("results <- data.table::data.table(", "results <- data.table("),
 ("limits <- a$slope - b$slope + c(-1.96, 1.96) * error\n", "\n# 1.96 standard errors to each side\nlimits <- a$slope - b$slope + c(-1.96, 1.96) * error\n"),
 ("  # People outside the rows pull with zero\n", "\n  # People outside the rows pull with zero\n") if "\n\n  # People outside the rows pull with zero\n" not in open(D + "/practice/second_route.R").read() else ("# The normal equations\n", "# The normal equations of the regression\n"),
])
edit(D + "/tutor.md", [
 ("The state holds `edu` and `inc` (how many points more frequent the outcome is with each step less education or income, among people who are alike in the other part) and `close` (how closely both parts go together, in per cent).",
  "The state holds three values. `edu` tells how many points more frequent the outcome is with each step less education, among people with the same income, and `inc` the same for income. `close` tells how closely both parts go together, in per cent."),
 ("If a learner asks for a better design: more people with little education and with manual work, an interval for the differences between the measures, and income of the household in place of the personal one.",
  "If a learner asks for a better design, name three things: more people with little education and with manual work, an interval for the differences between the measures, and the income of the household."),
])
edit("/home/claude/work/v16/p/ses/toy.html", [
 ("labels: [\"40 per cent\"] }", "labels: [\"40%\"] }"), ("labels: [\"90 per cent\", \"40 per cent\"] }", "labels: [\"90%\", \"40%\"] }"),
])
edit("/home/claude/work/v16/p/ses/build.py", [
 ("(\"It falls, because fewer people have a low income\"", "(\"It falls, because fewer people have a low income than before\""),
 ("(\"It rises, because more people compete for good jobs\"", "(\"It rises, because more people compete for the same good jobs\""),
 ("(\"Tooth decay by education and by income, each on its own and together\"", "(\"Tooth decay by education and by income, side by side\""),
 ("(\"The index, with a finer division into ten groups\"", "(\"The index, with a finer division into ten groups of equal size\""),
 ("(\"In the filled people, income fits the other parts too well.\"", "(\"The filled incomes fit the other parts too well.\""),
 ("(\"The team cannot use weights of the survey any more.\"", "(\"The team cannot use the weights of the survey any more.\""),
 ("(\"From the years that this education usually takes\"", "(\"From the number of years that this education usually takes\""),
 ("(\"To show a parliament how the social gap in obesity has changed since 2010\"", "(\"To show how the social gap in obesity has changed since 2010\""),
 ("(\"To decide whether money or knowledge keeps people from screening\"", "(\"To decide whether it is money or knowledge that keeps people from screening\""),
 ("A newspaper writes: \\\"People with a medium status sleep badly less often than people with a low status: 28 against 36 per cent.\\\" In the data,", "A newspaper writes: \\\"Of people with a low status, 36 per cent sleep badly, with a medium status 28 per cent.\\\" In the data,"),
 ("The points in the practice follow the German index only in part: education by the average equivalent income in place of earnings with age and sex, occupation by the ISEI of the person and not of the household, and income by Polish groups.",
  "The points in the practice follow the German index only in part. Education gets points by the average equivalent income, without age and sex. Occupation is the ISEI of the person and not of the household. The groups of income are Polish ones."),
])
