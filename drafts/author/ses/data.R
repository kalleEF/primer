# Indices of socioeconomic status: people aged 25 to 64 in the Social Diagnosis 2015, with education, ISEI of the job and income
suppressPackageStartupMessages(library(data.table))
D <- "/home/claude/work/v16/draft/indices-of-socioeconomic-status/practice/data/"
H <- as.data.table(readRDS("/home/claude/work/v16/poland/households2015.rds")[[1]])
P <- as.data.table(readRDS("/home/claude/work/v16/poland/people2015.rds")); W <- as.data.table(readRDS("/home/claude/work/v16/poland/work2015.rds"))
S <- fread("/home/claude/work/v16/draft/occupational-status-and-prestige/practice/data/scales.csv")
d <- P[, .(numer_gd, numer_osoby, sex = plec_all, age = wiek2015, weight = waga_2015_ind, sat = hp63_04, edu = eduk4_2015, smokes = hp43)]
d <- merge(d, W[, .(numer_gd, numer_osoby, now = h_zawod_aktywni, last = h_zawod_bierni)], by = c("numer_gd", "numer_osoby"))
d <- merge(d, H[, .(numer_gd, income = hdoch_m_ekw)], by = "numer_gd", all.x = TRUE)
d <- d[age >= 25 & age < 65 & weight > 0]; cat("aged 25 to 64:", nrow(d), "\n")
cat("no education:", d[, sum(is.na(edu))], "\n"); d <- d[!is.na(edu)]
cat("no smoking:", d[, sum(is.na(smokes))], " no satisfaction:", d[, sum(is.na(sat))], " either:", d[, sum(is.na(smokes) | is.na(sat))], "\n"); d <- d[!is.na(smokes) & !is.na(sat)]
d[, job := fifelse(!is.na(now), now, last)]
d[job %in% c(227, 228, 229), job := 220]; d[job == 244, job := 240]; d[job == 743, job := 740]; d[job == 939, job := 930]
d[S, isei := i.isei, on = "job"]; stopifnot(d[!is.na(job), !anyNA(isei)])
out <- d[, .(household = .GRP, sex = fifelse(sex == 1, "male", "female"), age, education = c("primary", "vocational", "secondary", "tertiary")[edu], isei, income = 10 * round(income / 10), smokes = as.integer(smokes == 1), dissatisfied = as.integer(sat %in% 4:6), weight = round(weight, 3)), by = numer_gd][, numer_gd := NULL]
print(out); cat("no isei", out[, sum(is.na(isei))], "no income", out[, sum(is.na(income))], "both", out[, sum(is.na(isei) & is.na(income))], "complete", out[, sum(!is.na(isei) & !is.na(income))], "\n")
print(out[, .N, keyby = income <= 0]); fwrite(out, paste0(D, "people.csv")); print(file.size(paste0(D, "people.csv")))
