# Recalculates every number that the primer on measuring education works out itself
show <- function(name, value, expected, tol = 0.051) cat(sprintf("%-62s %9.4f  expected %8.3f  %s\n", name, value, expected, if (abs(value - expected) <= tol) "ok" else "DIFFERENT"))
line <- function(p, bottom, top) bottom + (top - bottom) * p
mid <- function(s) cumsum(s) - s / 2
then <- c(0.5, 0.4, 0.1); now <- c(0.2, 0.5, 0.3)
for (k in 1:3) { show(paste("then, group", k), line(mid(then)[k], 40, 10), c(32.5, 19, 11.5)[k], 0.001); show(paste("now, group", k), line(mid(now)[k], 40, 10), c(37, 26.5, 14.5)[k], 0.001) }
show("average then", sum(then * c(32.5, 19, 11.5)), 25, 0.001); show("average now", sum(now * c(37, 26.5, 14.5)), 25, 0.001)
show("gap then", 32.5 - 11.5, 21, 0.001); show("gap now", 37 - 14.5, 22.5, 0.001); show("bottom to top then", 21 / diff(range(mid(then))), 30, 0.001); show("bottom to top now", 22.5 / diff(range(mid(now))), 30, 0.001)
show("check cohort: 30/50/20", 20 / (0.9 - 0.15), 26.7); show("years: hairdresser and teacher", (13 + 5 - 9 - 3) * 3, 18, 0.001); show("rank 0.56 to 0.77", (0.56 + 0.77) / 2, 0.67, 0.0051)
# Case
way <- function(a, c) 1 - a / 2 - c / 2
show("way men 2001", way(.457, .254), 0.6445, 0.00001); show("way men 2011", way(.381, .278), 0.6705, 0.00001); show("men 2001", 5.19 / 0.6445, 8.05, 0.005); show("men 2011", 6.07 / 0.6705, 9.05, 0.005); show("borders alone, men, as in the text", 8.05 * 0.6705, 5.4)
show("women 2001", 3.76 / way(.496, .245), 6.0); show("women 2011", 4.58 / way(.401, .298), 7.0); show("borders alone, men", 5.19 * way(.381, .278) / way(.457, .254), 5.4)
show("composite index then", .5 * 21 + .4 * 7.5, 13.5, 0.001); show("composite index now", .2 * 22.5 + .5 * 12, 10.5, 0.001); show("composite index, women 2011", .401 * 4.58 + .301 * 1.81, 2.38, 0.006)
# Quiz
show("Q2", (0.12 + 0.58) / 2, 0.35, 0.001); show("Q4", 14 / (0.8 - 0.1), 20, 0.001); show("Q8 A/B", 0.9 / 0.6, 1.5, 0.001); show("Q12", 36 - 0.15 * 24, 32.4, 0.001); show("Q12 small group", 36 - 0.05 * 24, 34.8, 0.001); show("Q13", (0.7 + 1) / 2, 0.85, 0.001)
# Q17 and the numbers of the toy example in its texts
show("Q17", (13 + 3 - 10) * 1.5, 9, 0.001); show("Q17 three of six years", (13 - 10) * 1.5, 4.5, 0.001); show("Q17 all years of the second group", 16 * 1.5, 24, 0.001); show("toy: the steps of the people", 55 - (15 - 2 * 6), 52, 0.001)
show("toy: low 40, low 10", line(0.05, 55, 15) - line(0.2, 55, 15), 6, 0.001); show("toy: high 10, high 40", line(0.8, 55, 15) - line(0.95, 55, 15), 6, 0.001); show("toy: 10 and 10 per cent", line(.05, 55, 15) - line(.95, 55, 15), 36, 0.001)
show("Q13 part of the low group 2005", 100 * 8 / 25, 32); show("Q13 part of the low group 2020", 100 * 3 / 25, 12)
