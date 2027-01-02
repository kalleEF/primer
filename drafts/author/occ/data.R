# Occupational class: people aged 25 to 64 in the Social Diagnosis 2015, and the key from job codes to classes
library(data.table)
D <- "/home/claude/work/v16/draft/occupational-class/practice/data/"
w <- as.data.table(readRDS("/home/claude/work/v16/poland/work2015.rds")); P <- as.data.table(readRDS("/home/claude/work/v16/poland/people2015.rds"))

# ---- key: iscogen by Ben Jann (MIT), from esec_08_3_digit_public.xlsx by Eric Harrison ----
s <- readLines("/home/claude/work/v16/data/benjann_iscogen/iscogen.ado"); a <- grep("CODELIST-isco08-esec", s); r <- s[(a + 1):length(s)]; r <- r[seq_len(which(grepl("^% [A-Z]+LIST", r))[1] - 1)]; r <- sub(" *%.*", "", r[grepl("^[0-9]", r)])
key <- fread(text = r, colClasses = list(character = 1)); setnames(key, c("job", "employee", "supervisor", "alone", "small_firm", "large_firm")); key[, job := as.integer(job)]
cat("key", nrow(key), uniqueN(key$job), "\n"); stopifnot(nrow(key) == uniqueN(key$job))
dg <- fread("/home/claude/work/v16/data/cimentadaj_DIGCLASS/data-raw/social_classes/translation/isco08_to_esec_three.csv"); setnames(dg, c("code", "e", "s", "x0", "x1", "x10")); dg[, job := as.integer(code) %/% 10]
m <- merge(key, dg, by = "job", all = TRUE); cat("both versions of the key: rows", nrow(m), "different", m[, sum(employee != e | supervisor != s | alone != x0 | small_firm != x1 | large_firm != x10, na.rm = TRUE)], "only in one", sum(!complete.cases(m)), "\n"); print(m[!complete.cases(m)])

# ---- people ----
d <- merge(P[, .(numer_gd, numer_osoby, sex = plec_all, age = wiek2015, weight = waga_2015_ind, sat = hp63_04, status9 = status9_2015)], w[, .(numer_gd, numer_osoby, now = h_zawod_aktywni, last = h_zawod_bierni, hd5, hp119, hp120)], by = c("numer_gd", "numer_osoby"))
d <- d[age >= 25 & age < 65 & weight > 0]; cat("aged 25 to 64", nrow(d), "\n")
d[, works := !is.na(now)]; d[, job := fifelse(works, now, last)]
cat("no job code", d[, sum(is.na(job))], " of them at work by hd5", d[is.na(job), sum(!is.na(hd5))], "\n"); d <- d[!is.na(job)]
cat("no answer on health", d[, sum(is.na(sat))], "\n"); d <- d[!is.na(sat)]
cat("at work without kind of work", d[works == TRUE, sum(is.na(hd5))], "\n"); d <- d[!(works & is.na(hd5))]
d[job %in% c(227, 228, 229), job := 220]; d[job == 244, job := 240]; d[job == 743, job := 740]; d[job == 939, job := 930]; print(d[!job %in% key$job, .N, keyby = job]); print(key[job %in% c(220, 240, 740, 220 + 0:6, 611:613, 711)])
stopifnot(all(d$job %in% key$job))
d[, kind := fcase(!works, "none", hd5 %in% 3:5, "own business", default = "employee")]
# people led: subordinates of employees, staff of entrepreneurs
d[, leads := fcase(!works, NA_real_, hd5 %in% 4:5, 0, hd5 == 3, hp120, hp119 == 2, 0, hp119 == 1, hp120)]
cat("entrepreneurs with staff, number unknown", d[hd5 == 3 & works, sum(is.na(leads))], "of", d[hd5 == 3 & works, .N], " with 0:", d[hd5 == 3 & works, sum(leads == 0, na.rm = TRUE)], "\n"); d[hd5 == 3 & works & (is.na(leads) | leads == 0), leads := 1]
cat("employees: unknown whether they lead", d[kind == "employee", sum(is.na(leads) & is.na(hp119))], " leads, number unknown", d[kind == "employee", sum(is.na(leads) & hp119 == 1, na.rm = TRUE)], " leads 0:", d[kind == "employee" & hp119 == 1, sum(leads == 0, na.rm = TRUE)], "\n")
d <- d[!(kind == "employee" & is.na(leads))]
d[, dissatisfied := as.integer(sat %in% 4:6)]
out <- d[, .(household = .GRP, sex = fifelse(sex == 1, "male", "female"), age, kind, job = as.integer(job), leads = as.integer(leads), dissatisfied, weight = round(weight, 3)), by = numer_gd][, numer_gd := NULL]
print(out); print(out[, .N, keyby = kind]); fwrite(out, paste0(D, "jobs.csv")); used <- key[job %in% out$job]; fwrite(key, paste0(D, "key.csv")); print(dim(used)); print(file.size(paste0(D, c("jobs.csv", "key.csv"))))
