# Recalculates every number that the primer on measuring income works out itself
show <- function(name, value, expected, tol = 0.051) cat(sprintf("%-66s %10.4f  expected %9.3f  %s\n", name, value, expected, if (abs(value - expected) <= tol) "ok" else "DIFFERENT"))
oecd <- function(a, k) 1 + 0.5 * (a - 1) + 0.3 * k
# Explainer
show("needs of the family", oecd(2, 2), 2.1, 1e-9); show("family, 3,000 euros", 3000 / oecd(2, 2), 1429, 0.5); show("family, square root", 3000 / sqrt(4), 1500, 1e-9); show("family, per head", 3000 / 4, 750, 1e-9)
show("couple, modified", 2700 / oecd(2, 0), 1800, 1e-9); show("couple, per head", 2700 / 2, 1350, 1e-9); show("couple, square root", 2700 / sqrt(2), 1909, 0.5)
show("table: two adults, root", sqrt(2), 1.4); show("table: two adults, two children, root", sqrt(4), 2, 1e-9)
show("line at a median of 1,900", 0.6 * 1900, 1140, 1e-9)
show("lowest fifth, total", .6 * 40 + .4 * 10, 28, 1e-9); show("highest fifth, total", .1 * 30 + .9 * 6, 8.4, 1e-9); show("gap, total", .6 * 40 + .4 * 10 - (.1 * 30 + .9 * 6), 19.6, 1e-9)
show("lowest fifth, per head", .1 * 40 + .9 * 10, 13, 1e-9); show("highest fifth, per head", .4 * 30 + .6 * 6, 15.6, 1e-9); show("gap, per head", .1 * 40 + .9 * 10 - (.4 * 30 + .6 * 6), -2.6, 1e-9)
show("share in poor health with everybody", .09 * 30 + .91 * 14, 15.4)
# Case
show("case: equivalised income", 2000 / 2.1, 952, 0.5); show("case: per cent of the median", 100 * (2000 / 2.1) / 1495, 64, 0.5); show("case: 60 per cent", 0.6 * 1495, 897, 0.5); show("case: 150 per cent", 1.5 * 1495, 2243, 0.51); show("case: line for the family", 897 * 2.1, 1884, 0.5)
men <- c(71.0, 73.3, 75.2, 76.0, 79.6); women <- c(78.4, 79.7, 80.7, 82.1, 82.8)
for (k in 1:4) show(paste("case: step among men", k), diff(men)[k], c(2.3, 1.9, .8, 3.6)[k], 1e-6)
show("case: gap men", men[5] - men[1], 8.6, 1e-6); show("case: gap women", women[5] - women[1], 4.4, 1e-6)
# Quiz
show("Q1", 4200 / oecd(3, 2), 1615, 0.5); show("Q1 slip: three at 0.3", 4200 / (1.5 + .9), 1750, 0.5); show("Q1 slip: head", 4200 / 5, 840, 0.5); show("Q1 slip: root", 4200 / sqrt(5), 1878, 0.5); show("Q1 slip: 2.2", 4200 / 2.2, 1909, 0.5)
x <- c(700, 900, 1300, 1500, 1800, 2400, 6100); show("Q4", .6 * median(x), 900, 1e-9); show("Q4 slip: mean", .6 * mean(x), 1260, 1e-6); show("Q4 slip: half", .5 * median(x), 750, 1e-9); show("Q4 slip: 1,300", .6 * 1300, 780, 1e-9)
show("Q11 first", .6 * 35 + .4 * 10, 25, 1e-9); show("Q11 second", .2 * 35 + .8 * 10, 15, 1e-9); show("Q11 slip 14", .4 * 35, 14, 1e-9)
show("Q12", 2520 / 1.8, 1400, 1e-9); show("Q12 slip: head", 2520 / 3, 840, 1e-9); show("Q12 slip: root", 2520 / sqrt(3), 1455, 0.5); show("Q12 slip: no child", 2520 / 1.5, 1680, 1e-9); show("Q12 slip: 0.5", 2520 / 2, 1260, 1e-9); show("Q8: share missing", 100 * 240 / 2000, 12, 1e-9)
# Toy example: texts
show("toy: gap, half missing", (10 * 36 + 8 * 8) / 18 - 10, 13.6); show("toy: family back", 1900 * 2.1, 3990, 1e-9); show("toy: line", .6 * 1800, 1080, 1e-9); show("toy: line after the rise", .6 * 1800 * 1.2, 1296, 1e-9); show("toy: couple in work at 0.9", as.numeric(3600 / 1.9 < 1900), 1, 1e-9); show("toy: couple in work at 0.89", as.numeric(3600 / 1.89 < 1900), 0, 1e-9)
# Practice, from the printed values
show("practice: range at all ages", 27.028 - 5.462, 22, 0.5); show("practice: range at the same age", 16.37 - 12.95, 3.4, 0.1)
show("explainer: gap at the same age", 0.75 * 4 + 0.25 * 10, 5.5, 1e-9); show("Q17", 0.7 * 3 + 0.3 * 13, 6, 1e-9); show("Q17 slip: simple mean", (3 + 13) / 2, 8, 1e-9); show("Q17 slip: sizes exchanged", 0.3 * 3 + 0.7 * 13, 10, 1e-9)
show("toy: poor health, child 0.5: gap", 8 - 10, -2, 1e-9); show("toy: exhaustion before and after", 10 - 24, -14, 1e-9); show("toy: exhaustion after", 30 - 24, 6, 1e-9); show("tasks: difference for older people", 19.192124 - 12.730044, 6.5, 0.05)
