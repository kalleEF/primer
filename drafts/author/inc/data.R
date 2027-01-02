# Data file of the practice: people in Polish households, Social Diagnosis 2015 (one row per person)
library(data.table)
num <- function(x) { v <- suppressWarnings(as.numeric(x)); v[v < 0] <- NA; v }
g <- readRDS("/home/claude/work/v16/poland/households2015.rds")$d; p <- readRDS("/home/claude/work/v16/poland/people2015.rds")
d <- data.table(household = p$numer_gd, sex = fcase(num(p$plec_all) == 1, "male", num(p$plec_all) == 2, "female"), age = num(p$wiek2015), weight = num(p$waga_2015_osoby), wi = num(p$waga_2015_ind), sat = num(p$hp63_04), interviewed = !is.na(num(p$indywidualni_2015)))
h <- data.table(household = g$numer_gd, income = num(g$hl1), stated = num(g$l_osob_2015), f = num(g$f2015))[f == 1]
d <- h[d, on = "household"]
# Households whose list of members is complete: as many people as the household states, all with an age and a weight, at least one aged 14 or older
d[, ok := .N == stated & !anyNA(age) & !anyNA(weight) & !anyNA(sex) & any(age >= 14), by = household]
print(d[, .(people = .N, households = uniqueN(household)), keyby = ok])
d <- d[ok == TRUE]; d[, `:=`(adults = sum(age >= 14), children = sum(age < 14)), by = household]
d[, dissatisfied := fcase(interviewed & age >= 16 & sat %in% 4:6, 1L, interviewed & age >= 16 & sat %in% 1:3, 0L)]
d[, id := .GRP, by = household]; setorder(d, id, -age)
# income rounded to 10 zloty, ages above 90 as 90; the weights sum to the number of people, three decimals
out <- d[, .(household = id, adults, children, income = 10 * round(income / 10), age = pmin(age, 90), sex, dissatisfied, weight = round(weight, 3))]
out <- out[weight > 0]
print(out[, .(.N, households = uniqueN(household), no_income = mean(is.na(income)), asked = sum(!is.na(dissatisfied)), minage = min(age[!is.na(dissatisfied)]))]); print(out[, .(n = .N), keyby = .(household)][, .N, keyby = n])
fwrite(out, "/home/claude/work/v16/draft/measuring-income/practice/data/households.csv", na = ""); print(file.size("/home/claude/work/v16/draft/measuring-income/practice/data/households.csv"))
# compare the two weights
fifth <- function(x, w) { r <- rep(NA_integer_, length(x)); ok <- !is.na(x); o <- order(x[ok]); s <- cumsum(w[ok][o]) / sum(w[ok]); f <- integer(sum(ok)); f[o] <- pmin(5L, ceiling(5 * s - 1e-9)); r[ok] <- f; r }
d[, m := income / (1 + .5 * (adults - 1) + .3 * children)]; d[, f := fifth(m, weight)]
print(d[!is.na(dissatisfied) & !is.na(f), .(one_weight = 100 * weighted.mean(dissatisfied, weight), two = 100 * weighted.mean(dissatisfied, wi, na.rm = TRUE)), keyby = f], digits = 4)
