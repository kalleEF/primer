library(data.table)
s <- as.data.table(readRDS("/home/claude/work/v16/spain/spain.rds"))[year == 2023 & proxy == 1 & age >= 25]
s <- s[income %in% 1:5 & !is.na(education)]
s[, inactive := as.integer(activity == 1)]; s <- s[activity %in% 1:4]
s[, obese := as.integer(bmi >= 30)]; s[, dep := as.integer(phq_severity >= 3)]; s[phq_severity == 9, dep := NA]; s[, smokes := as.integer(smoking == 1)]
s[, ill := as.integer(chronic == 1)]; s[chronic == 9, ill := NA]; s[, abroad := as.integer(born_abroad == 2)]
s[, low := as.integer(education == "low")]; s[, medium := as.integer(education == "medium")]; s[, female := as.integer(sex == "female")]
s[, a45 := as.integer(age >= 45 & age < 65)]; s[, a65 := as.integer(age >= 65)]; s[, small := as.integer(size_class %in% 5:6)]; s[, alone := as.integer(hhtype == 1)]; s[, kids := as.integer(minors > 0)]
s[, manual := as.integer(class %in% c("V","VI"))]
rk <- function(inc, w) { t <- tapply(w, inc, sum) / sum(w); (cumsum(t) - t / 2)[as.character(inc)] }
s[, R := rk(income, weight)]
wm <- weighted.mean; gc <- function(x, R, w) 2 * sum(w * x * (R - 0.5)) / sum(w)
for (y in c("inactive", "obese", "dep", "smokes")) for (g in list(25:130, 25:64)) {
  d <- s[age %in% g & !is.na(get(y)) & !is.na(ill)]; d[, R := rk(income, weight)]
  X <- c("low", "medium", "abroad", "female", if (max(g) > 64) c("a45", "a65") else "a45", "ill", "small", "alone", "kids")
  m <- lm(reformulate(X, y), d, weights = weight); mu <- wm(d[[y]], d$weight); C <- gc(d[[y]], d$R, d$weight) / mu
  k <- sapply(X, function(v) coef(m)[[v]] * gc(d[[v]], d$R, d$weight) / mu)
  cat(y, range(g), "n", nrow(d), "mean", round(mu, 3), "C", round(C, 4), "\n"); print(round(rbind(coef = coef(m)[X], Cx = sapply(X, function(v) gc(d[[v]], d$R, d$weight) / wm(d[[v]], d$weight)), contr = k, share = k / C), 3)); cat("rest", round((C - sum(k)) / C, 3), "\n"); print(d[, .(wm(get(y), weight)), keyby = income]$V1, digits = 3)
}
cat("\n==== equivalised\n")
