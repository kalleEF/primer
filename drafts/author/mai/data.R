# Practice data of "Intersectional inequality (MAIHDA)": Spanish health survey 2023, adults 25 to 79 in 48 strata
suppressMessages(library(data.table))
s <- as.data.table(readRDS("/home/claude/work/v16/spain/spain.rds"))[year == 2023 & age >= 25 & age < 80]
cat("adults 25-79:", nrow(s), " by proxy:", s[proxy != 1, .N], " without smoking:", s[proxy == 1 & is.na(smoking), .N], " without education:", s[proxy == 1 & !is.na(smoking) & is.na(education), .N], " without exercise:", s[proxy == 1 & !is.na(smoking) & !is.na(education) & is.na(activity), .N], "\n")
s <- s[proxy == 1 & !is.na(smoking) & !is.na(education) & !is.na(activity)]
s[, age_group := as.character(cut(age, c(24, 39, 54, 64, 79), labels = c("25-39", "40-54", "55-64", "65-79")))]
s[, born := fifelse(born_abroad == 1, "Spain", "abroad")]
out <- s[, .(sex, age_group, education, born, smoker = as.integer(smoking == 1), inactive = as.integer(activity == 1))]
setorder(out, sex, age_group, education, born, smoker, inactive)
fwrite(out, "/home/claude/work/v16/draft/intersectional-multilevel-models/practice/data/adults.csv"); print(out); print(out[, .N, keyby = born]); print(file.size("/home/claude/work/v16/draft/intersectional-multilevel-models/practice/data/adults.csv"))
