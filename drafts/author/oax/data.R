# Spain 2011/12: employed and unemployed adults, mental distress (GHQ-12), income, support, partner, education
library(data.table)
root <- "/home/claude/work/v16/data/ropenspain_enseresp/"
get1 <- function(n) { e <- new.env(); load(paste0(root, "data/", n, ".rda"), envir = e); x <- as.data.table(get(n, envir = e)); setnames(x, trimws(names(x))); x }
int <- function(x) suppressWarnings(as.integer(gsub(",", ".", trimws(x))))
h <- get1("household_12"); a <- get1("adults_12")
h[, NORDEN := int(NORDEN_Ai)]; a[, NORDEN := int(A7_2a)]
w <- unique(h[!is.na(NORDEN), .(CCAA, IDENTHOGAR, NORDEN, works = int(A11_1_i), unemployed = int(A11_2_i), other = pmin(int(A11_3_i), int(A11_4_i), int(A11_5_i), int(A11_6_i)))], by = c("CCAA", "IDENTHOGAR", "NORDEN"))
s <- as.data.table(readRDS("/home/claude/work/v16/spain/spain.rds"))[year == 2012]
k <- a[, .(household = IDENTHOGAR, CCAA, IDENTHOGAR, NORDEN, partner_q = int(E3), marital = int(E4), f5 = int(F5))]
k <- merge(k, w, by = c("CCAA", "IDENTHOGAR", "NORDEN"), all.x = TRUE)
s <- merge(s, k, by = "household", all.x = TRUE)
stopifnot(nrow(s) == 21007)
print(s[, .N, keyby = .(works, unemployed, other)])
mid <- c(0.45, 0.675, 0.925, 1.175, 1.425, 1.7, 2.05, 2.475, 3.075, 4.2)
s[, inc := mid[fifelse(income <= 10, income, NA_integer_)]]
s[, partner := as.integer(hhtype %in% c(2L, 3L))]
print(s[, .N, keyby = hhtype]); print(s[, .N, keyby = marital])
x <- s[age >= 25 & age < 60 & (works == 1) != (unemployed == 1) & proxy == 1]
x[, status := fifelse(unemployed == 1, "unemployed", "employed")]
x[support > 55, support := NA]
print(x[, .(n = .N, ghq = weighted.mean(ghq, weight, na.rm = TRUE), dis3 = weighted.mean(ghq >= 3, weight, na.rm = TRUE), sup = weighted.mean(support, weight, na.rm = TRUE), inc = weighted.mean(inc, weight, na.rm = TRUE), misinc = mean(is.na(inc)), female = weighted.mean(sex == "female", weight), partner = weighted.mean(partner, weight), high = weighted.mean(education == "high", weight), low = weighted.mean(education == "low", weight), age = weighted.mean(age, weight), abroad = weighted.mean(born_abroad == 2, weight)), keyby = status])
saveRDS(x, "/home/claude/work/v16/p/oax/x.rds")
cc <- x[!is.na(ghq) & !is.na(support) & !is.na(inc) & !is.na(education)]
print(cc[, .(.N, ghq = weighted.mean(ghq, weight)), keyby = status])
ob <- function(d, f, g, w = "weight") { o <- lapply(c(1, 0), function(k) { z <- d[d[[g]] == k]; X <- model.matrix(f, z); m <- lm.wfit(X, model.response(model.frame(f, z)), z[[w]]); list(b = m$coefficients, x = colSums(X * z[[w]]) / sum(z[[w]])) }); A <- o[[1]]; B <- o[[2]]; data.table(term = names(A$b), xA = A$x, xB = B$x, bA = A$b, bB = B$b, comp = (A$x - B$x) * (A$b + B$b) / 2, compA = (A$x - B$x) * A$b, compB = (A$x - B$x) * B$b, coef = (A$b - B$b) * (A$x + B$x) / 2) }
cc[, u := as.integer(status == "unemployed")]; cc[, female := as.integer(sex == "female")]; cc[, educ := factor(education, levels = c("high", "medium", "low"))]
r <- ob(cc, ghq ~ inc + support + partner + female + educ + age, "u"); print(r, digits = 3); print(r[, lapply(.SD, sum), .SDcols = c("comp", "compA", "compB", "coef")])
r <- ob(cc, ghq ~ inc + support, "u"); print(r, digits = 3); print(r[, lapply(.SD, sum), .SDcols = c("comp", "compA", "compB", "coef")])
r <- ob(cc, ghq ~ inc, "u"); print(r, digits = 3); print(r[, lapply(.SD, sum), .SDcols = c("comp", "compA", "compB", "coef")])
# women against men, all adults of the file with income and support
y <- s[age >= 25 & age < 65 & proxy == 1 & support <= 55 & !is.na(inc) & !is.na(ghq) & !is.na(education)]
y[, u := as.integer(sex == "female")]; y[, jobless := as.integer(unemployed == 1)]; y[, home := as.integer(works != 1 & unemployed != 1)]; y[, educ := factor(education, levels = c("high", "medium", "low"))]
r <- ob(y, ghq ~ inc + support + partner + jobless + home + educ, "u"); print(r, digits = 3); print(r[, lapply(.SD, sum), .SDcols = c("comp", "compA", "compB", "coef")])
# ---- export for the practice ----
out <- s[age >= 25 & age < 60 & proxy == 1 & !is.na(ghq) & support <= 55 & !is.na(education)]
out[, work := fcase(works == 1 & unemployed != 1, "employed", unemployed == 1 & works != 1, "unemployed", works != 1 & unemployed != 1, "other")]
out <- out[!is.na(work), .(work, distress = ghq, income = inc, support, partner, education, sex, age, weight = round(weight, 1))]
print(out[, .N, keyby = work]); print(out[, lapply(.SD, function(z) sum(is.na(z)))])
fwrite(out, "/home/claude/work/v16/draft/oaxaca-blinder-decomposition/practice/data/distress.csv")
