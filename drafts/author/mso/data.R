# Poland 2015: three measures of social position and four outcomes, people aged 20 and over
library(data.table)
L <- readRDS("/home/claude/work/v16/poland/poland.rds")[year == 2015 & age >= 20 & !is.na(weight) & !is.na(sex)]
L <- L[!duplicated(id)]
job <- c("managers", "professionals", "technicians", "clerks", "service", "farmers", "craft", "operators", "elementary")
out <- L[, .(age, sex, education = c("primary", "vocational", "secondary", "tertiary")[education], job = job[occupation], income = round(income), dissatisfied = as.integer(health_sat >= 4), obese = as.integer(bmi >= 30), smokes, weight = round(weight, 2))]
print(out[, lapply(.SD, function(z) sum(is.na(z)))]); print(dim(out)); print(out[, .N, keyby = job])
fwrite(out, "/home/claude/work/v16/draft/measures-of-social-position/practice/data/poland.csv")
