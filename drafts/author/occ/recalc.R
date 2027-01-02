# Recalculates every number that the primer on occupational class works out itself
show <- function(name, value, expected, tol = 0.051) cat(sprintf("%-66s %10.4f  expected %9.3f  %s\n", name, value, expected, if (abs(value - expected) <= tol) "ok" else "DIFFERENT"))
# Explainer
show("managers at work", 100 * 8 / 98, 8.2); show("workers at work", 100 * 10 / 85, 11.8); show("gap at work", 100 * 10 / 85 - 100 * 8 / 98, 3.6); show("gap among all", 25 - 10, 15, 1e-9)
# Case: rates of Table 2
fi <- c(187, 295, 454, 645, 272); fr <- c(217, 479, 443, 598, 235); li <- c(317, 505, 717, 826, 648)
show("Finland, difference", fi[4] - fi[1], 458, 1e-9); show("Finland, ratio", fi[4] / fi[1], 3.4); show("Lithuania, difference", li[4] - li[1], 509, 1e-9); show("Lithuania, ratio", li[4] / li[1], 2.6)
show("Finland, order", sum(order(fi) == c(1, 5, 2, 3, 4)), 5, 0); show("France, order", sum(order(fr) == c(1, 5, 3, 2, 4)), 5, 0); show("Lithuania, order", sum(order(li) == c(1, 2, 5, 3, 4)), 5, 0)
show("Lithuania, clerks", li[2] / li[1], 1.59, 0.0051); show("Lithuania, skilled", li[3] / li[1], 2.26, 0.0051); show("Lithuania, unskilled", li[4] / li[1], 2.61, 0.0051); show("Lithuania, farmers", li[5] / li[1], 2.04, 0.0051)
# Quiz
show("Q2", 100 * (2000 - 120) / 2000, 94, 1e-9); show("Q2 slip 90.5", 100 * 1810 / 2000, 90.5, 1e-9); show("Q2 slip 96.5", 100 * 1930 / 2000, 96.5, 1e-9); show("Q2 slip 36.8", 100 * 70 / 190, 36.8); show("Q2 slip 6", 100 * 120 / 2000, 6, 1e-9)
show("Q5", 100 * 24 / 150, 16, 1e-9); show("Q5 slip 30", 100 * 60 / 200, 30, 1e-9); show("Q5 slip 17.1", 100 * 24 / 140, 17.1); show("Q5 slip 12", 100 * 24 / 200, 12, 1e-9); show("Q5 slip 40", 100 * 24 / 60, 40, 1e-9)
show("Q10", 300 / 210, 1.43, 0.0051); show("Q10 slip 0.70", 210 / 300, 0.7, 0.0051); show("Q10 slip 0.77", 300 / 390, 0.77, 0.0051); show("Q10 skilled", 390 / 210, 1.86, 0.0051)
# Toy example
m <- 36 * .75 / (36 * .75 + 264 * .9); w <- 150 * .4 / (150 * .4 + 350 * .9); show("toy: managers at work", 100 * m, 10.2); show("toy: workers at work", 100 * w, 16, 1e-9); show("toy: gap", 100 * (w - m), 5.8); show("toy: gone", 1 - 5.796 / 18, 2 / 3, 0.02)
before <- 150 * .6 / (150 * .6 + 350 * .9); after <- 150 * .2 / (150 * .2 + 350 * .9); show("toy: before the pension", 100 * (before - m), 12); show("toy: after", 100 * (after - m), -1.5); show("toy: job alone", 100 * 186 / 700, 26.6); show("toy: gap, job alone", 100 * 186 / 700 - 12, 14.6)
# Practice: figures in the texts that are differences of printed values
show("practice: gap everybody, all ages", 21.6 - 15.0, 6.6, 1e-6); show("practice: older by", 51.5 - 42.2, 9.3, 1e-6)
# Added on 2 January 2027
show("motivation: ratio in France", 235 / 217, 1.08, 0.0051); show("lowest ratio of manual workers in Europe (Italy)", min(2.57, 2.24, 1.69, 1.99, 2.17, 1.62, 2.36, 2.43), 1.62, 1e-9); show("highest (Finland)", max(2.57, 2.24, 1.69, 1.99, 2.17, 1.62, 2.36, 2.43), 2.57, 1e-9)
show("toy: self-employed at work", 100 * 36 * .75 / (36 * .75 + 164 * .9), 15.5)
show("practice: change, men", 5.5561 - 1.5100, 4.05, 0.0051); show("practice: change, women", 5.7929 - 4.0350, 1.76, 0.0051); show("practice: men minus women", 4.0461 - 1.7579, 2.3)
