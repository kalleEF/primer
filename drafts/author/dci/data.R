# Spain 2023: physical inactivity and smoking by income adjusted for the size of the household, ages 25 to 64
library(data.table)
s <- as.data.table(readRDS("/home/claude/work/v16/spain/spain.rds"))[year == 2023 & proxy == 1 & age %in% 25:64]
cat("answered for themselves:", nrow(s), "\n")
s <- s[income %in% 1:5 & !is.na(education) & activity %in% 1:4 & chronic %in% 1:2 & smoking %in% 1:4]
cat("complete:", nrow(s), "\n")
mid <- c(800, 1375, 1975, 3050, 5000)
out <- s[, .(income = round(mid[income] / sqrt(hh_size)), education, abroad = as.integer(born_abroad == 2), ill = as.integer(chronic == 1), alone = as.integer(hh_size == 1),
  sex, age, inactive = as.integer(activity == 1), smokes = as.integer(smoking == 1), weight = round(weight, 1))]
fwrite(out, "/home/claude/work/v16/draft/decomposing-the-concentration-index/practice/data/inactivity.csv")
print(out[, lapply(.SD, uniqueN)]); d <- out
setorder(d, income); d[, R := { t <- cumsum(weight) / sum(weight); (max(t) + min(t) - weight[1] / sum(d$weight)) / 2 }, by = income]
t <- d[, .(w = sum(weight)), keyby = income]; t[, R := (cumsum(w) - w / 2) / sum(w)]; d[t, R := i.R, on = "income"]
wm <- weighted.mean; gc <- function(x) 2 * sum(d$weight * x * (d$R - 0.5)) / sum(d$weight)
d[, `:=`(low = as.integer(education == "low"), medium = as.integer(education == "medium"), female = as.integer(sex == "female"))]
for (y in c("inactive", "smokes")) for (X in list(c("low", "medium", "abroad", "ill", "alone", "female", "age"), c("low", "medium", "abroad", "ill", "alone", "female", "age", "R"), c("low", "medium", "abroad", "ill", "alone", "female", "age", "income"))) {
  m <- lm(reformulate(X, y), d, weights = weight); mu <- wm(d[[y]], d$weight); C <- gc(d[[y]]) / mu
  k <- sapply(X, function(v) coef(m)[[v]] * gc(d[[v]]) / mu)
  cat("\n", y, "mean", round(mu, 4), "C", round(C, 4), "\n"); print(round(rbind(coef = coef(m)[X], mean = sapply(X, function(v) wm(d[[v]], d$weight)), Cx = sapply(X, function(v) gc(d[[v]]) / wm(d[[v]], d$weight)), contr = k, share = k / C), 4)); cat("rest", round(C - sum(k), 4), round((C - sum(k)) / C, 3), "\n") }
