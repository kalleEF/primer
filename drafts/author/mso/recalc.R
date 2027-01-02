# Recalculates every number that the overview primer works out itself (explainer, case, quiz, toy text)
show <- function(name, value, expected, tol = 0.005) cat(sprintf("%-58s %10.4f  expected %8.3f  %s\n", name, value, expected, if (abs(value - expected) <= tol) "ok" else "DIFFERENT"))
line <- function(r, top, bottom) bottom - (bottom - top) * r
# Tenths and thirds on a straight line from 30 to 10
for (k in list(c(10, 29, 11, 18), c(3, 26.6667, 13.3333, 13.3333))) { m <- 1 / (2 * k[1]); show(paste("lowest of", k[1]), line(m, 10, 30), k[2]); show(paste("highest of", k[1]), line(1 - m, 10, 30), k[3]); show(paste("gap of", k[1]), 20 * (1 - 1 / k[1]), k[4]) }
# Village
show("village: little education", 100 * (0.3 * 60 + 0.1 * 20) / 80, 25); show("village: others", 100 * (0.3 * 40 + 0.1 * 80) / 120, 16.6667)
# Dentist check: 6 and 30 per cent
w <- 1 - 0.06 / 2 - 0.30 / 2; show("way 6 and 30", w, 0.82); show("14 over the way", 14 / w, 17.07, 0.01); show("12 over 0.8", 12 / 0.8, 15)
# Two measures
show("education alone", 4 + 0.5 * 6, 7); show("income alone", 6 + 0.5 * 4, 8); show("fit alone, sum", 12 + 12 + 9 + 13, 46)
# Cohorts: middle of a group with 50 to 70 per cent
show("middle of 50%", 25, 25); show("middle of 70%", 35, 35)
# Case: 43/16 and 10/62 per cent
e <- 1 - 0.43 / 2 - 0.16 / 2; i <- 1 - 0.10 / 2 - 0.62 / 2; show("way education", e, 0.705); show("way income", i, 0.64)
show("0.72 from bottom to top", exp(log(0.72) / e), 0.63, 0.006); show("0.82 from bottom to top", exp(log(0.82) / i), 0.73, 0.006)
# Quiz
show("Q2", 4 + 0.3 * 10, 7); show("Q2 slip", 10 + 0.3 * 4, 11.2); show("Q4", 0.75 * 20, 15); show("Q4 ends", line(0.125, 20, 40) - line(0.875, 20, 40), 15)
q <- 1 - 0.45 / 2 - 0.30 / 2; show("Q6 way", q, 0.625); show("Q6 education", 15 / q, 24); show("Q6 income", 18 / 0.8, 22.5)
show("Q11 way of the degree", 0.85 - 0.35, 0.5); show("Q11 income", 20 / 0.9, 22.2, 0.03); show("Q11 education", 12 / 0.5, 24); show("Q15", 100 * (0.90 - 0.20), 70)
# Toy: stretch with a normal distribution, 5 per cent against fifths
z <- function(p) dnorm(qnorm(p)) / p; show("stretch", z(0.05) / z(0.20), 1.474); show("9 points stretched", 9 * z(0.05) / z(0.20), 13.26, 0.01); show("even fall", 9 / 0.80 * 0.95, 10.69, 0.01)
w2 <- 0.7; r <- 0.6; rho <- r * w2; b <- solve(matrix(c(1, rho, rho, 1), 2), c(r * 10, w2 * 10)); show("errors: education", b[1], 3.715); show("errors: income", b[2], 5.44)
# Gaps of the remedy, and the calculations in the practice text
show("18 over 0.90", 18 / 0.9, 20); show("13.3 over 0.667", (40 / 3) / (2 / 3), 20); show("income, usual gap over the way", 18.4 / 0.80, 23.0, 0.05); show("education, usual gap over the way", 19.9 / 0.81, 24.6, 0.05)
show("way of education", 100 * (0.8555 - 0.0447), 81.1, 0.05); show("part of income in the gap by education", 0.420 * 18.93, 8, 0.1); show("part of occupation", 0.611 * 2.18, 1.3, 0.05)
# Q12: three reasons tested with two million people: education and income count equally (10 and 10 points), correlation 0.5
set.seed(1); n <- 2e6; a <- rnorm(n); b <- 0.5 * a + sqrt(0.75) * rnorm(n); rk <- function(x) (rank(x) - 0.5) / length(x)
y <- -0.10 * rk(a) - 0.10 * rk(b) + rnorm(n, 0, 0.3)
two <- function(keep, e, i) { m <- lm.fit(cbind(1, rk(e[keep]), rk(i[keep])), y[keep]); round(-100 * m$coefficients[2:3], 1) }
nine <- as.numeric(cut(a, quantile(a, (0:9) / 9), include.lowest = TRUE)); three <- as.numeric(cut(b, quantile(b, (0:3) / 3), include.lowest = TRUE)); all <- rep(TRUE, n)
cat("Q12, education and income in one model. All people, exact:", two(all, a, b), "| nine levels, three brackets:", two(all, nine, three), "| without the lowest 30% of education:", two(a > quantile(a, .3), nine, b), "| without the lowest 30% of income:", two(b > quantile(b, .3), nine, b), "\n")
most <- as.numeric(cut(b, quantile(b, c(0, 0.08, 0.92, 1)), include.lowest = TRUE)); guess <- 0.6 * b + 0.8 * rnorm(n)
cat("Q12, brackets with 8, 84 and 8 per cent of the people:", two(all, nine, most), "| three brackets from a guessed income (correlation 0.6):", two(all, nine, as.numeric(cut(guess, quantile(guess, (0:3) / 3), include.lowest = TRUE))), "\n")
