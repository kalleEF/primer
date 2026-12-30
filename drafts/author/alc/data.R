# Data files of the primer on the alcohol harm paradox
library(data.table)
D <- "/home/claude/work/v16/draft/alcohol-harm-paradox/practice/data/"

# 1. Scotland: table 3 of Katikireddi et al. (2017), CC BY 4.0, read from the saved full text
t <- readLines("/home/claude/work/v16/p/alc/texts/katikireddi2017.txt")
i <- grep("Risk of alcohol-attributable admission or death according to drinking status", t)
rows <- t[(i + 1):(i + 40)]; part <- NA; out <- list()
for (r in rows) {
  f <- trimws(strsplit(r, "|", fixed = TRUE)[[1]])
  f <- f[f != ""]
  if (length(f) == 1 && grepl("education|deprivation|class|income", f)) part <- c(education = "education", deprivation = "area", class = "class", income = "income")[[regmatches(f, regexpr("education|deprivation|class|income", f))]]
  if (length(f) == 5 && grepl("drinker$", f[1])) {
    n <- function(x) as.numeric(gsub(" ", "", gsub("·", ".", x)))
    e <- strsplit(f[c(2, 4)], "/")
    out[[length(out) + 1]] <- data.table(position = part, group = c("higher", "lower"), drinking = c("Never or ex-drinker" = "none", "Light drinker" = "light", "Moderate drinker" = "moderate", "Heavy drinker" = "heavy", "Excessive drinker" = "excessive")[[f[1]]],
      events = n(c(e[[1]][1], e[[2]][1])), person_years = n(c(e[[1]][2], e[[2]][2])))
  }
}
s <- rbindlist(out); print(s[, .(events = sum(events), py = sum(person_years), rows = .N), keyby = .(position, group)])
s <- s[order(position, group, match(drinking, c("none", "light", "moderate", "heavy", "excessive")))]
fwrite(s, paste0(D, "scotland.csv"))
s[, rate := 1000 * events / person_years]; print(dcast(s, position + factor(drinking, c("none","light","moderate","heavy","excessive")) ~ group, value.var = "rate"), digits = 3)
print(s[, .(share = round(100 * person_years / sum(person_years), 1), drinking), keyby = .(position, group)][, dcast(.SD, position + factor(drinking, c("none","light","moderate","heavy","excessive")) ~ group, value.var = "share")])
g <- s[, .(rate = 1000 * sum(events) / sum(person_years)), keyby = .(position, group)]; print(dcast(g, position ~ group)[, `:=`(gap = lower - higher, ratio = lower / higher)][], digits = 4)
# the lower group with the drinking of the higher group, and the four parts for heavy
w <- dcast(s, position + drinking ~ group, value.var = c("rate", "person_years"))
print(w[, .(higher = sum(rate_higher * person_years_higher) / sum(person_years_higher), lower = sum(rate_lower * person_years_lower) / sum(person_years_lower), lower_same_drinking = sum(rate_lower * person_years_higher) / sum(person_years_higher)), keyby = position][, `:=`(gap = lower - higher, gap_same = lower_same_drinking - higher)][], digits = 4)

# 2. Spain: people aged 25 to 74 with low or high education, health survey of 2017
d <- as.data.table(readRDS("/home/claude/work/v16/spain/spain.rds"))[year == 2017 & age %between% c(25, 74)]
cat("aged 25-74:", nrow(d), "\n"); print(d[, .N, proxy]); d <- d[proxy == 1]; print(d[, .N, education]); d <- d[education %in% c("low", "high")]
print(d[, .(n = .N, freq98 = sum(alcohol_freq >= 98), binge98 = sum(binge >= 98, na.rm = TRUE), gNA = sum(is.na(alcohol_g)))])
d <- d[alcohol_freq < 98 & (is.na(binge) | binge < 98) & !is.na(alcohol_g)]
d[, drinker := fcase(alcohol_freq == 9, "never", alcohol_freq == 8, "former", default = "current")]
d[, monthly := fcase(!is.na(binge) & binge <= 6, 1L, default = 0L)]
out <- d[order(sex, education, age, drinker, alcohol_g, monthly), .(sex, age, education, drinker, grams = round(alcohol_g, 1), binge = monthly)]
fwrite(out, paste0(D, "spain.csv")); cat("rows", nrow(out), " bytes", file.size(paste0(D, "spain.csv")), "\n")
print(out[, .(n = .N, never = 100 * mean(drinker == "never"), former = 100 * mean(drinker == "former"), mean_g = mean(grams), over40 = 100 * mean(grams > 40), n40 = sum(grams > 40), binge = 100 * mean(binge)), keyby = .(sex, education)], digits = 3)
print(out[sex == "male", .(n = .N, mean_g = mean(grams), over40 = 100 * mean(grams > 40), binge = 100 * mean(binge)), keyby = .(cut(age, c(24, 39, 54, 74)), education)], digits = 3)
print(out[, .(checks = sum(drinker != "current" & (grams > 0 | binge > 0)))])
