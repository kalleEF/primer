# Recalculation of all number questions, worked examples and numbers in the texts
w <- function(b, s, n) b / (b + s / n)
cat("explainer: ICC", 4^2 / (4^2 + 12^2), " small", w(16, 144, 4), 130 + w(16, 144, 4) * 20, " large", w(16, 144, 81), 130 + w(16, 144, 81) * 8, "\n")
cat("design effect", 1 + 24 * .1, 1000 / (1 + 24 * .1), sqrt(1 + 24 * .1), " Bristol ratio", .117 / .034, "\n")
cat("Q2", 100 * 9 / 90, " Q3", 40 + w(25, 225, 6) * 20, " slip 1 person", 40 + w(25, 225, 1) * 20, " Q6", 1230 / (1 + 40 * .05), 1230 / (1 + 41 * .05), " Q12", 100 * .3 / 1.2, "\n")
icc <- c(.019, .016, .017, .021, .005); k <- c(10376, 11812, 12081, 12233, 11474) / c(290, 300, 303, 302, 302); print(round(icc / (icc + (1 - icc) / k), 3)); cat("400 children", .019 / (.019 + .981 / 400), " five equal groups by chance", 1/5, "\n")
r <- icc / (icc + (1 - icc) / k); print(round(outer(sqrt(r), sqrt(r)), 2))
# Formula: best weight by numerical search
f <- function(w) (1 - w)^2 * 16 + w^2 * 144 / 4; cat("optimum", optimize(f, c(0, 1), tol = 1e-10)$minimum, "\n")
# Simulation: correlation of averages of two samples = weight
set.seed(1); u <- rnorm(2e5, 0, 4); cat("simulated", cor(u + rnorm(2e5, 0, 12 / sqrt(4)), u + rnorm(2e5, 0, 12 / sqrt(4))), "\n")
cat("206 places of 100:", 20646 / (1 + 99 * .0967), "\n")
cat("check of the model section", 100 * 12 / 120, 100 * 12 / 102, " design effect with 100 people", 1 + 99 * .097, " households", 100 * (33046 - 23860) / 33046, "\n")
