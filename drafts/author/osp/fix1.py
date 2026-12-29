import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/occupational-status-and-prestige"
edit(D + "/explainer.md", [
 ("It runs from 11, for farm workers, to 89, for judges.]{C5}", "It runs from 11, for farmers who grow food for themselves, to 89, for judges.]{C5}"),
 ("- **Per 10 points** is easy to picture: about the step from a cook (25 points) to a police officer (37 points in the group of protective services) is a little more than 10.\n", "- **Per 10 points** is easy to picture: a cook (25 points) stands 10 points above a cleaner (15).\n"),
 ("Farmers are the clearest case. With ISEI, they belong to the lowest fifth of the population, with SIOPS to the second highest one. In a country with many farms, the lowest fifth of ISEI is half full of farmers. Whoever reads \"the lowest fifth by occupational status\" thinks of cleaners and labourers.",
  "Farmers are the clearest case. With ISEI, they stand near the bottom of the population, with SIOPS in the upper middle. Whoever reads \"the lowest fifth by occupational status\" thinks of cleaners and labourers. In a country with many farms, this fifth is also full of farmers."),
 ("[People in occupations with low prestige had 2.4 times as many days of sick leave as people with high prestige, after taking age, sex, family and earlier sick leave into account. With education and income in the model, the factor was 1.4, and with occupational class 1.0.]{C15}",
  "[People in occupations with low prestige had 2.35 times as many days of sick leave as people with high prestige, after taking age, sex, marital status and earlier sick leave into account. With education and income in the model, the factor was 1.44, and with occupational class 1.01.]{C15}"),
 ("- **2.4:** how much do", "- **2.35:** how much do"), ("- **1.4:** how much do", "- **1.44:** how much do"), ("- **1.0:** how much do", "- **1.01:** how much do"),
 ("Suppose that poor health falls by 0.09 percentage points with each point of ISEI. With a standard deviation of 21 points, this is 0.09 × 21 = 1.9 points of poor health per standard deviation.\n",
  "Suppose that poor health falls by 0.09 percentage points with each point of ISEI. With a standard deviation of 21 points, this is 0.09 × 21 = 1.9 points of poor health per standard deviation.\n\n:::formal In general\nWith the weighted mean $\\bar x$ and the standard deviation $s$ of a scale, the standardised value is $z = (x - \\bar x)/s$. If the regression on $x$ has the slope $b$, the one on $z$ has the slope $b \\cdot s$. The standard deviation comes from the people in the study, so a slope per standard deviation also depends on how different their occupations are.\n:::\n"),
])
