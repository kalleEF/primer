# Practice data of "Multilevel models": Spanish health survey 2017, adults 25+, with their census section
suppressMessages(library(data.table))
s <- as.data.table(readRDS("/home/claude/work/v16/spain/spain.rds"))[year == 2017 & age >= 25]
cat("adults 25+", nrow(s), " without GHQ", s[is.na(ghq), .N], " by proxy", s[is.na(ghq) & proxy != 1, .N], "\n"); print(s[, .N, keyby = .(proxy, is.na(ghq))]); print(s[, .(sum(is.na(activity)), sum(is.na(education)))])
# Only people who answered for themselves
s <- s[!is.na(ghq) & proxy == 1]
s[, section := substr(household, 1, 5)]; s[, place := .GRP, keyby = section]
names19 <- c("Andalusia", "Aragon", "Asturias", "Balearic Islands", "Canary Islands", "Cantabria", "Castile and Leon", "Castile-La Mancha", "Catalonia", "Valencia", "Extremadura", "Galicia", "Madrid", "Murcia", "Navarre", "Basque Country", "La Rioja", "Ceuta", "Melilla")
s[, region := names19[region]]; s[, village := as.integer(size_class == 6)]; s[, inactive := as.integer(activity == 1)]
stopifnot(s[, uniqueN(region), by = place][, all(V1 == 1)], s[, uniqueN(village), by = place][, all(V1 == 1)])
# Two random halves of each neighbourhood
set.seed(20261230); s[, half := rep(sample(1:2), length.out = .N)[sample.int(.N)], by = place]
# Ages above 90 are written as 90
out <- s[order(place, half, age), .(region, place, village, sex, age = pmin(age, 90L), education, distress = as.integer(ghq), inactive, half)]
fwrite(out, "/home/claude/work/v16/draft/multilevel-models/practice/data/adults.csv"); print(out); print(file.size("/home/claude/work/v16/draft/multilevel-models/practice/data/adults.csv")); print(out[, .N, keyby = half]); print(out[, .N, keyby = village])
