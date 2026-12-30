# Two files for the practice: answers of 2010 to 2018, and the same people in 2018 and 2020
suppressMessages(library(data.table))
OUT <- "/home/claude/work/v16/draft/subjective-social-status/practice/data"; dir.create(OUT, recursive = TRUE, showWarnings = FALSE)
g <- as.data.table(readRDS("/home/claude/work/v16/data/gss_1998_2024.rds")$data)
g <- g[year >= 2010 & year <= 2018 & age >= 25]
cat("adults 25+:", nrow(g), " with ladder", g[!is.na(rank), .N], "\n")
g[, income := coninc / sqrt(hompop)]
d <- g[!is.na(rank) & !is.na(educ) & !is.na(prestg10) & !is.na(income) & income > 0 & !is.na(health)]
cat("asked about health and ladder:", g[!is.na(rank) & !is.na(health), .N], " complete:", nrow(d), "\n")
print(g[!is.na(rank) & !is.na(health), .(no_educ = sum(is.na(educ)), no_job = sum(is.na(prestg10)), no_income = sum(is.na(income) | income <= 0))])
# Strata and clusters: numbers that are unique over the years
d[, area := year * 10000 + vstrat %% 10000]
stopifnot(d[, uniqueN(vstrat), by = area][, all(V1 == 1)])
a <- d[, .(year, area, cluster = vpsu, weight = round(wtssps, 3), sex = fifelse(sex == 1, "male", "female"), age, place = rank,
  school = educ, prestige = prestg10, income = round(income), health = c("excellent", "good", "fair", "poor")[health],
  mood = c("very happy", "pretty happy", "not too happy")[happy], high_pressure = fifelse(hyperten == 1, 1L, 0L))]
setorder(a, year, area, cluster)
print(a[, .N, by = year]); print(a[, .(no_mood = sum(is.na(mood)), asked_pressure = sum(!is.na(high_pressure)))])
print(a[, uniqueN(cluster), by = area][, table(V1)])
fwrite(a, file.path(OUT, "answers.csv")); cat(file.size(file.path(OUT, "answers.csv")), "bytes\n")
e <- new.env(); load("/home/claude/work/v16/data/kjhealy_gssr/data/gss_panel20.rda", envir = e); q <- e[[ls(e)[1]]]
q <- as.data.table(lapply(q[, c("rank_1b", "rank_2", "age_1b", "age_2", "educ_1b", "educ_2", "happy_1b", "happy_2", "health_1b", "health_2")], function(x) as.vector(unclass(x))))
q <- q[!is.na(rank_1b) & !is.na(rank_2)]
p <- q[, .(person = .I, age_2018 = age_1b, place_2018 = rank_1b, place_2020 = rank_2, school_2018 = educ_1b, school_2020 = educ_2)]
cat("panel", nrow(p), cor(p$place_2018, p$place_2020), cor(p$school_2018, p$school_2020, use = "c"), "\n"); print(p[, .(sum(is.na(age_2018)), sum(is.na(school_2018)), sum(is.na(school_2020)))])
fwrite(p, file.path(OUT, "twice.csv")); cat(file.size(file.path(OUT, "twice.csv")), "bytes\n")
