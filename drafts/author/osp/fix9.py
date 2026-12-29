import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/occupational-status-and-prestige"
edit(D + "/explainer.md", [
 ("because the comparison that is left rests on few and unusual people.\n",
  "because the comparison that is left rests on few and unusual people.\n\nThe mixture has critics among sociologists as well. [Daniel Oesch and colleagues (2024) call it awkward that ISEI contains education if education is itself a variable of a study. Their scale, the occupational earning potential, uses only the median earnings of full-time employees in an occupation. 50 points mean that these are the median earnings of the country.]{C29} [It goes along closely with ISEI-08, with a correlation of 0.90.]{C29}\n"),
])
edit("/home/claude/work/v16/p/osp/toy.html", [
 ("circle class=\"dot farmer\" cx=\"8\" cy=\"4.5\" r=\"4\"/></svg>farmer</span>\n", "circle class=\"dot farmer\" cx=\"8\" cy=\"4.5\" r=\"4\"/></svg>farmer</span>\n      <span><svg viewBox=\"0 0 16 9\" aria-hidden=\"true\"><circle class=\"dot gone\" cx=\"8\" cy=\"4.5\" r=\"3.6\"/></svg>left out</span>\n"),
])
edit("/home/claude/work/v16/p/osp/build.py", [
 ("\np.claim(\"C1\",", "\np.source(\"S14\", \"methods\", False, [\"Oesch D\", \"Lipps O\", \"Shahbazian R\", \"Bihagen E\", \"Morris K\"], 2024, \"Occupational Earning Potential: A new measure of social hierarchy applied to Europe\", \"SocArXiv (working paper, version of 10 October 2024)\", None, None, None, \"10.31235/osf.io/w9akc\", \"https://doi.org/10.31235/osf.io/w9akc\", read=\"part\", used_for=\"A critique of ISEI and a scale made from earnings alone. A changed version appeared in the European Sociological Review (2025, doi 10.1093/esr/jcaf035) and was not read.\", registry=X)\n\np.claim(\"C1\","),
 ("\np.choice(\"Q1\",", "\np.claim(\"C29\", \"interpretation\", \"Oesch and colleagues criticise that ISEI mixes education, which comes before the occupation, with income, which follows from it. They call this awkward for studies that use education as a variable. Their occupational earning potential uses only the median earnings of full-time employees in an occupation, as a place between 1 and 100 among all full-time earnings, with 50 for the median. It correlates with ISEI-08 at 0.90.\", [(\"S14\", \"pp. 2-3, 6-7, 11 and 19\")])\n\np.choice(\"Q1\","),
 ("\"The original article on ISEI (1992) was not available in full. Only its abstract was read, and no statement rests on it.\"", "\"The original article on ISEI (1992) was not available in full. Only its abstract was read, and no statement rests on it. The working paper on the occupational earning potential says that ISEI-08 rests on the income of households. This was not checked in the documentation of ISEI-08.\""),
 ("The handbook chapter of the International Agency for Research on Cancer was read in the same way.", "The handbook chapter on cancer and the working paper on the occupational earning potential were read in the same way."),
])
