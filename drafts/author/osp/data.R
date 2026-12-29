# Occupational status and prestige: people aged 25 to 64 in the Social Diagnosis 2015, and two scales for the job codes
library(data.table)
D <- "/home/claude/work/v16/draft/occupational-status-and-prestige/practice/data/"
w <- as.data.table(readRDS("/home/claude/work/v16/poland/work2015.rds")); P <- as.data.table(readRDS("/home/claude/work/v16/poland/people2015.rds"))

# ---- scales: iscogen by Ben Jann (MIT), from files by Harry Ganzeboom ----
s <- readLines("/home/claude/work/v16/data/benjann_iscogen/iscogen.ado")
grab <- function(name, col) { a <- grep(paste0("^% CODELIST-isco08-", name, "$"), s); b <- a + which(grepl("^% END", s[(a + 1):length(s)]))[1]; r <- s[(a + 1):(b - 1)]; x <- fread(text = r[grepl("^[0-9]", r)], fill = TRUE)[, 1:2]; setnames(x, c("c", col)); x }
k <- Reduce(function(x, y) merge(x, y, by = "c"), list(grab("iseisps", "isei"), grab("isei", "isei_whole"), grab("siops", "siops")))
l <- fread("/home/claude/work/v16/data/cimentadaj_DIGCLASS/data-raw/social_classes/labels/isco08.csv", encoding = "UTF-8"); setnames(l, c("c", "occupation")); l[, c := as.integer(c)]; l[, occupation := gsub("^'|'$", "", occupation)]; l[, occupation := gsub("\u2019", "'", occupation)]
k <- merge(k, l, by = "c")[c %% 10 == 0][, job := c %/% 10L][, .(job, occupation, isei, isei_whole, siops)]; print(k); cat("rows", nrow(k), "\n")

# ---- people ----
d <- merge(P[, .(numer_gd, numer_osoby, sex = plec_all, age = wiek2015, weight = waga_2015_ind, sat = hp63_04, edu = eduk4_2015)], w[, .(numer_gd, numer_osoby, now = h_zawod_aktywni, last = h_zawod_bierni)], by = c("numer_gd", "numer_osoby"))
d <- d[age >= 25 & age < 65 & weight > 0]; cat("aged 25 to 64", nrow(d), "\n"); d[, works := as.integer(!is.na(now))]; d[, job := fifelse(works == 1, now, last)]
cat("no job", d[, sum(is.na(job))], "\n"); d <- d[!is.na(job)]; cat("no health", d[, sum(is.na(sat))], "\n"); d <- d[!is.na(sat)]; cat("no education", d[, sum(is.na(edu))], "\n"); d <- d[!is.na(edu)]
d[job %in% c(227, 228, 229), job := 220]; d[job == 244, job := 240]; d[job == 743, job := 740]; d[job == 939, job := 930]; stopifnot(all(d$job %in% k$job))
out <- d[, .(household = .GRP, sex = fifelse(sex == 1, "male", "female"), age, education = c("primary", "vocational", "secondary", "tertiary")[edu], job = as.integer(job), works, dissatisfied = as.integer(sat %in% 5:6), weight = round(weight, 3)), by = numer_gd][, numer_gd := NULL]
print(out); print(out[, .N, keyby = education]); fwrite(out, paste0(D, "people.csv")); fwrite(k, paste0(D, "scales.csv")); print(file.size(paste0(D, c("people.csv", "scales.csv"))))
