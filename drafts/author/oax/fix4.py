import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/oaxaca-blinder-decomposition/"
edit(D + "practice/practice.Rmd", [
 ("belongs_to <- attr(columns, \"assign\")\nvariables <- attr(terms(formula), \"term.labels\")\n", "belongs_to <- rep(my_variables, sapply(my_variables,\n  function(v) ncol(model.matrix(reformulate(v), own)) - 1))\n"),
 ("# Which variable does each column belong to? A variable with several categories has several\n# columns, and their contributions are added up. The first column is the level, with number 0.\n", "# Which variable does each column belong to? A variable with several categories has several\n# columns, and their contributions are added up. The first column of all is the level.\n"),
 ("  by_variable <- tapply(each[-1], variables[belongs_to[-1]], sum)[variables]\n", "  by_variable <- tapply(each[-1], belongs_to, sum)[my_variables]\n"),
 ("The composition part of 0.36 points has an interval from about 0.26 to 0.49, the remaining part of 0.87 one from 0.66 to 1.05, and the contribution of income of 0.24 one from 0.14 to 0.36. All are clearly above zero.", "The composition part of 0.36 points has an interval from about 0.26 to 0.49, and the remaining part of 0.87 one from 0.66 to 1.05. For the contribution of income of 0.24, it runs from 0.14 to 0.36. All are clearly above zero."),
])
edit(D + "practice/second_route.R", [("se <- sqrt(99 / 100 * sum((without - mean(without))^2))\n", "\n# Standard error of the jackknife, and 1.96 of them to each side\nse <- sqrt(99 / 100 * sum((without - mean(without))^2))\n")])
edit(D + "sheet.md", [
 ("# dt: rows of people. group: 1 or 2, outcome, weight, and the variables\nf <- outcome ~ x1 + x2\nstopifnot(!anyNA(dt), all(dt$weight > 0))\nX <- model.matrix(f, dt)\n", "# dt: rows of people. group: 1 or 2, outcome, weight, and the variables\nstopifnot(!anyNA(dt), all(dt$weight > 0))\nX <- model.matrix(outcome ~ x1 + x2, dt)\n"),
 ("result <- parts(r1, r2)\ncbind(estimate = result, t(apply(draws, 1, quantile, c(0.025, 0.975))))", "result <- parts(r1, r2)\ncbind(result, t(apply(draws, 1, quantile, c(0.025, 0.975))))"),
])
