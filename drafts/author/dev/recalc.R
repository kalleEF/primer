# Second calculation of every number that stands in explainer, case, quiz and tutor
parts <- function(e1, e0, r10, r11, r00, r01) { d1 <- r11 - r10; d0 <- r01 - r00
  p <- c(r10 - r00, (e1 - e0) * d0, e0 * (d1 - d0), (e1 - e0) * (d1 - d0)); c(p, sum(p), (r10 + e1 * d1) - (r00 + e0 * d0)) }
cat("damp flats:", parts(.5, .2, 10, 22, 6, 14), "\n  exposure gone, equal, equal effect:", 4, 4 + .8, 4 + 2.4, " renovation:", (10 + .4 * 12) - (6 + .1 * 8), "\n")
n0 <- 500 / (1 + .08 * 2); n1 <- 1000 / (1 + .2 * 2); cat("box 1: non-smokers", n0, n1, "added", 2 * n0, 2 * n1, "parts", parts(.2, .08, n1, 3 * n1, n0, 3 * n0), "\n")
cat("case: 6.72 - 1.77 =", 6.72 - 1.77, " 0.93 + 0.36 =", 0.93 + 0.36, " intervals", 1.77 + c(-1, 1) * 1.96 * .31, -.36 + c(-1, 1) * 1.96 * .13, " 100 - 56.4, 74.0:", 43.6, 26.0, "\n")
cat("Q2:", parts(.3, .3, 9, 15, 5, 11), "\nQ3:", parts(.4, .1, 20, 35, 15, 25), "\nQ4:", parts(.2, .3, 0, 14, 0, 4), "\nQ5:", 5 + 2.5, 5 + 3 + 2.5 + 1.5, "\nQ7:", 13 + 4 + 2 + 1, "\nQ8:", 2 * 2 - 2, 2 * 6 - 6, "\nQ12:", .25 * ((18 - 10) - (12 - 7)), "\n")
set.seed(9); a <- replicate(20000, { x <- rnorm(4) / sqrt(50); c(x[1] - x[2] - (x[3] - x[4]), mean(x[c(1, 3)]) - mean(x[c(2, 4)])) }); cat("two halves: spread of the difference between effects / spread of the effect:", sd(a[1, ]) / sd(a[2, ]), "\n")
w <- data.table::fread("/home/claude/work/v16/draft/differential-exposure-and-vulnerability/practice/data/workers.csv"); t <- w[education != "medium"]
cat("men, per cent:", round(100 * tapply(t$sex == "male", t$education, mean), 1), " dissatisfied:", round(100 * tapply(t$satisfaction <= 3, t$education, mean), 1), " people", nrow(t), "\n")
