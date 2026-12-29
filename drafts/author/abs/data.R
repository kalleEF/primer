library(data.table)
s <- readRDS("/home/claude/work/v16/spain/spain.rds")
d <- s[year %in% c(2012, 2023) & age %between% c(25, 64)]
print(d[, .(n = .N, no_edu = sum(is.na(education)), no_smoke = sum(is.na(smoking)), no_act = sum(!activity %in% 1:4)), by = year])
print(s[year == 2023 & is.na(education), .N, by = edu_code])
out <- d[, .(year, sex, age, education = fcoalesce(education, ""), smokes_daily = 1L * (smoking == 1), no_exercise = fifelse(activity %in% 1:4, 1L * (activity == 1), NA_integer_), weight = round(weight, 1))]
setorder(out, year, sex, age, education, weight)
fwrite(out, "/home/claude/work/v16/draft/absolute-and-relative-inequality/practice/data/spain.csv", na = "")
print(out[, .N, by = .(year, sex)]); print(file.size("/home/claude/work/v16/draft/absolute-and-relative-inequality/practice/data/spain.csv"))
library(survey); options(digits = 5, survey.lonely.psu = "adjust")
two <- out[education %in% c("low", "high") & !is.na(smokes_daily)]
two[, low := 1L * (education == "low")]
des <- svydesign(ids = ~1, weights = ~weight, strata = ~year, data = two)
for (sx in c("male", "female")) for (v in c("smokes_daily", "no_exercise")) {
  dd <- subset(des, sex == sx & !is.na(get(v))); f <- as.formula(paste(v, "~ low * factor(year)"))
  m <- svyglm(f, dd); q <- svyglm(f, dd, family = quasipoisson())
  cat("\n", sx, v, "\n"); print(cbind(100 * coef(m), 100 * confint(m))); print(exp(cbind(coef(q), confint(q))))
}
# with the sampled sections of 2012
w12 <- s[year == 2012 & age %between% c(25, 64) & education %in% c("low", "high") & !is.na(smoking) & sex == "male"]; w12[, `:=`(y = 1 * (smoking == 1), low = 1 * (education == "low"))]
a <- svydesign(ids = ~section, strata = ~region, weights = ~weight, data = w12, nest = TRUE); b <- svydesign(ids = ~1, weights = ~weight, data = w12)
print(100 * rbind(clusters = confint(svyglm(y ~ low, a))[2, ], people = confint(svyglm(y ~ low, b))[2, ]))
