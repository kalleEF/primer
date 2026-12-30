# Practice data of "Unequal exposure and unequal vulnerability": employed people in three Spanish surveys
suppressMessages(library(data.table))
s <- as.data.table(readRDS("/home/claude/work/v16/spain/spain.rds"))[year %in% c(2006, 2012, 2017) & age >= 25 & age < 65]
s <- s[!is.na(work_stress)]; cat("asked about stress:", nrow(s), " proxy:", s[proxy != 1, .N], " no education:", s[proxy == 1 & is.na(education), .N], " no GHQ:", s[proxy == 1 & !is.na(education) & is.na(ghq), .N], " no exercise answer:", s[proxy == 1 & !is.na(education) & !is.na(ghq) & is.na(activity), .N], "\n")
s <- s[proxy == 1 & !is.na(education) & !is.na(ghq)]
cat("no satisfaction:", s[is.na(work_satisfaction), .N], " no smoking:", s[is.na(smoking), .N], "\n"); s <- s[!is.na(work_satisfaction) & !is.na(smoking)]
out <- s[, .(year, sex, age, education, stress = as.integer(work_stress), satisfaction = as.integer(work_satisfaction), smoker = as.integer(smoking == 1), distress = as.integer(ghq))]
setorder(out, year, education, sex, age, stress, satisfaction, smoker, distress)
fwrite(out, "/home/claude/work/v16/draft/differential-exposure-and-vulnerability/practice/data/workers.csv"); print(out[, .N, keyby = .(year, education)]); print(file.size("/home/claude/work/v16/draft/differential-exposure-and-vulnerability/practice/data/workers.csv")); print(nrow(out)); print(out[, .N, keyby = satisfaction])
