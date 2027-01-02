# Answer to a remark of the fourth review: how much does the changed mixture of the top level matter for women?
library(data.table)
d <- fread("/home/claude/work/v16/draft/measuring-education/practice/data/poland.csv")
w <- d[sex == "female" & education == "tertiary"]; w[, period := fifelse(year <= 2005, "early", "late")]
w[, short := !is.na(school) & school <= 15]
t <- w[, .(people = .N, short = weighted.mean(short, weight), smokes = 100 * weighted.mean(smokes, weight), among_short = 100 * weighted.mean(smokes[short], weight[short]), among_long = 100 * weighted.mean(smokes[!short], weight[!short])), keyby = period]
print(t)
# The level in the late period, if its mixture had stayed as it was
mix <- t[period == "late", t[period == "early", short] * among_short + (1 - t[period == "early", short]) * among_long]; cat("late level with the early mixture", mix, " difference", mix - t[period == "late", smokes], "\n")
# Detailed answers, not in the file
L <- readRDS("/home/claude/work/v16/poland/poland.rds"); print(names(L))
