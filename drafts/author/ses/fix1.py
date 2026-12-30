import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/indices-of-socioeconomic-status"
edit(D + "/explainer.md", [
 ("[The older German index, named after Joachim Winkler, had fixed limits. The revision of 2009 lets the limits follow the distribution.]{C9}", "[The older German index by Winkler and Stolzenberg had fixed limits. Since the revision for the survey of 2009, the limits follow the distribution.]{C9}"),
 ("- **Is a drug, a food or a job harmful, and social position only a nuisance?** Then the parts together take more of it into account than their sum. The sum forces one weight on them.",
  "- **Is social position only a nuisance, for example in a study on a drug or a food?** The makers recommend the index here as well. The parts together can do more, because nothing forces a common weight on them. [In a Swedish study of older people, all parts together improved a model for mobility by 29 per cent, an index by 16.]{C23}"),
 ("But it pretends that income fits education and occupation in each single person. Annas and Bens disappear.", "But it pretends that in each person, income fits education and occupation. People like Anna and Ben disappear."),
])
edit(D + "/case.md", [("[The index was the older one by Winkler, from 3 to 21 points.]{C17}", "[The index was the one by Winkler and Scheuch, a forerunner of the German index from the explainer, from 3 to 21 points.]{C17}")])
