# Recalculates every number that the primer on occupational status and prestige works out itself
show <- function(name, value, expected, tol = 0.051) cat(sprintf("%-66s %10.4f  expected %9.3f  %s\n", name, value, expected, if (abs(value - expected) <= tol) "ok" else "DIFFERENT"))
library(data.table); D <- "/home/claude/work/v16/draft/occupational-status-and-prestige/practice/data/"
s <- fread(paste0(D, "scales.csv")); p <- fread(paste0(D, "people.csv")); k <- s[job > 110 & job %% 10 != 0]; g <- function(code, col) s[job == code][[col]]
# Explainer
show("occupations", nrow(k), 127, 0); show("correlation ISEI and SIOPS", k[, cor(isei, siops)], 0.89, 0.0051); show("correlation of both lists", k[, cor(isei, isei_whole)], 0.96, 0.0051)
show("occupations more than 5 points apart", k[, sum(abs(isei - isei_whole) > 5)], 67, 0); show("largest distance", k[, max(abs(isei - isei_whole))], 28)
for (x in list(c(613, 44, 18), c(411, 42, 43), c(911, 20, 15), c(833, 33, 26), c(512, 31, 25))) { show(paste("SIOPS", x[1]), g(x[1], "siops"), x[2], 0.5); show(paste("ISEI", x[1]), g(x[1], "isei"), x[3], 0.5) }
show("nurses, first list", g(222, "isei"), 68.7, 0.01); show("nurses, second list", g(222, "isei_whole"), 54, 0); show("lorry drivers, first list", g(833, "isei"), 25.7, 0.051); show("lorry drivers, second list", g(833, "isei_whole"), 36, 0)
show("highest SIOPS with three digits", k[, max(siops)], 78.16, 0.0051); show("highest ISEI with three digits", k[, max(isei)], 88.70, 0.0051)
edu <- c(10, 12, 16, 14, 18); pay <- c(1800, 3300, 3300, 5400, 7800); a <- 100 * (edu - 10) / 8; b <- 100 * (pay - 1800) / 6000
show("simple score", max(abs((a + b) / 2 - c(0, 25, 50, 55, 100))), 0, 1e-9); show("schooling alone", max(abs(a - c(0, 25, 75, 50, 100))), 0, 1e-9)
show("per standard deviation", 0.09 * 21, 1.9, 0.051); show("study A", 1.0 * 2.1, 2.1, 1e-9); show("study B", 1.5 * 1.3, 1.95, 1e-9)
show("share of farmers", p[, 100 * weighted.mean(job %in% 611:613, weight)], 9.5, 0.051)
# Case
show("women, first line", 6.06 / 2.93, 2.1); show("women, third line", 1.68 / 2.25, 0.75, 0.0051); w <- function(e, l, u) max(1 - l / e, u / e - 1) * 100
v <- c(w(6.06, 5.92, 6.21), w(3.59, 3.50, 3.68), w(2.93, 2.86, 3.01), w(3.60, 3.51, 3.69), w(2.15, 2.10, 2.20), w(2.56, 2.49, 2.64), w(2.11, 2.06, 2.17), w(2.38, 2.32, 2.43), w(1.93, 1.88, 1.99), w(1.43, 1.39, 1.47), w(1.68, 1.62, 1.74), w(2.01, 1.95, 2.06), w(2.25, 2.20, 2.31), w(1.37, 1.32, 1.42), w(1.17, 1.13, 1.20))
show("intervals, smallest distance in per cent", min(v), 2.4, 0.4); show("intervals, largest distance in per cent", max(v), 3.6, 0.1)
# Quiz
show("Q3", (100 * 9 / 12 + 100 * 1500 / 5000) / 2, 52.5, 1e-9); show("Q3 slip", (100 * 17 / 20 + 100 * 2700 / 6200) / 2, 64.3); show("Q5", 0.9 * 1.8, 1.62, 1e-9); show("Q5 slip", 0.9 / 1.8, 0.5, 1e-9); show("Q5 slip 16.2", 0.9 * 18, 16.2, 1e-9); show("Q5 slip 0.05", 0.9 / 18, 0.05, 1e-9)
show("Q10", 3.5 / 2.8, 1.25, 1e-9); show("Q10 slip", 2.8 / 3.5, 0.8, 1e-9); show("Q14", (2 * 80 + 20) / 3, 60, 1e-9); show("Q14 slip", (80 + 40) / 3, 40, 1e-9); show("Q15", (45 - 42) / 12, 0.25, 1e-9); show("Q15 slip", 45 / 12, 3.75, 1e-9)
# Practice
p[s, `:=`(isei = i.isei, whole = i.isei_whole, siops = i.siops), on = "job"]; sdw <- function(x, w) sqrt(weighted.mean((x - weighted.mean(x, w))^2, w)); z <- function(x, w) (x - weighted.mean(x, w)) / sdw(x, w)
show("sd ISEI", p[, sdw(isei, weight)], 21.3); show("sd SIOPS", p[, sdw(siops, weight)], 13.1); show("sd second list", p[, sdw(whole, weight)], 16.5)
show("people more than 5 points apart", p[, 100 * weighted.mean(abs(isei - whole) > 5, weight)], 48, 0.5); show("people within half a sd", p[, 100 * weighted.mean(abs(z(isei, weight) - z(whole, weight)) < 0.5, weight)], 98, 0.5)
b <- function(f, d = p) 100 * coef(lm(f, d, weights = weight))[[2]]; show("per 10 points, first list", 10 * b(dissatisfied ~ isei + sex + age), -1.04, 0.0051); show("per 10 points, second list", 10 * b(dissatisfied ~ whole + sex + age), -1.41, 0.0051)
show("cleaner to developer, by sd", 60 / 21.3 * 2.22, 6.2, 0.06); show("cleaner to developer, by 10 points", 6 * 1.04, 6.2, 0.051)
# The reason given for the small role of the farmers: what the line of the others expects at their place and age
p[, `:=`(iz = z(isei, weight), sz = z(siops, weight))]; f <- p[job %in% 611:613]; o <- p[!job %in% 611:613]; e <- function(m) { l <- lm(m, o, weights = weight); 100 * weighted.mean(predict(l, f), f$weight) }
show("farmers dissatisfied", f[, 100 * weighted.mean(dissatisfied, weight)], 24.5); show("expected along ISEI", e(dissatisfied ~ iz + sex + age), 24.7); show("expected along SIOPS", e(dissatisfied ~ sz + sex + age), 21.5)
show("variation of the score between the levels of education", p[, summary(lm(iz ~ education, .SD, weights = weight))$r.squared], 0.5, 0.06)
show("toy: expected by prestige", predict(lm(y ~ x, data.frame(x = c(20, 32, 37, 42, 54, 51, 78), y = c(26, 22, 19, 14, 11, 8, 6))), data.frame(x = 44)), 15.5)
