# Poland: men and women aged 40 to 59 in the rounds of 2003, 2005, 2013 and 2015 of the Social Diagnosis
library(data.table)
L <- readRDS("/home/claude/work/v16/poland/poland.rds")[year %in% c(2003, 2005, 2013, 2015) & age %in% 40:59 & !is.na(weight) & !is.na(sex) & !is.na(education) & !is.na(smokes) & born %in% 1945:1974]
L <- unique(L, by = c("id", "year")); L[, person := .GRP, by = id]
out <- L[, .(person, year, born, sex, education = c("primary", "vocational", "secondary", "tertiary")[education], school = years_edu, smokes, dissatisfied = as.integer(health_sat >= 4), weight = round(weight, 3))][weight > 0]
setorder(out, year, person); print(summary(out)); print(out[, lapply(.SD, function(z) sum(is.na(z)))]); print(out[, .N, keyby = .(year, sex)])
fwrite(out, "/home/claude/work/v16/draft/measuring-education/practice/data/poland.csv")
