P = "/home/claude/work/v16/draft/indices-of-socioeconomic-status/practice/practice.Rmd"
t = open(P).read()
def sub(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a); t = t.replace(a, b)
sub("TEXT_INTERVALS", """All gradients are negative, so a difference above zero means that the part is steeper than the index. For smoking, education leads by 0.8 points, with an interval from about 0.2 to 1.3. For dissatisfaction with health, income leads by 0.5 points, and the interval from 0.04 to 0.9 lies just above zero. Both leads are small. The message is the change of the leader: for one outcome it is education, for the other income.""")
t += """
## Your own data {#own}

The script builds an index from education, a score of the occupation and an income, and compares its gradient with those of the parts. As delivered, it repeats the analysis of smoking.

- Write the points of your levels of education into `my_points`, between 1 for the lowest and 7 for the highest. State in the report where they come from.
- The score of the occupation can be ISEI or another scale. Write its lowest and highest possible value into `my_job_range`.
- Income has to be one number per person, already [divided by the needs of the household](primer:measuring-income). Brackets need a value for each bracket first.
- People without one of the three parts have no index. The script counts them and compares their outcome with the others. If there are many, fill the gaps with a method for missing data.
- The index has groups by its distribution in your data. They do not fit the groups of another study.

```{r own-data, own_data=TRUE, eval=FALSE}
# ---- 1. Your data: change this part ----------------------------------------------------------
library(data.table)
my_file <- "data/people.csv"
own <- fread(my_file, na.strings = c("", "NA"))

# Names of your columns: level of education, score of the occupation, income
my_education <- "education"
my_job <- "isei"
my_income <- "income"

# Points of each level of education, and the lowest and highest possible score of an occupation
my_points <- c(primary = 1, vocational = 2.2, secondary = 3.8, tertiary = 7)
my_job_range <- c(11, 89)

# Outcome (1 and 0, or a number) and the variables to adjust for. Without weights or clusters: NULL
my_outcome <- "smokes"
my_adjust <- c("sex", "age")
my_weight <- "weight"
my_cluster <- "household"

# Number of new samples for the intervals. For a paper: 500 or more
my_draws <- 200

# ---- 2. Checks: run them as they are ---------------------------------------------------------
used <- c(my_education, my_job, my_income, my_outcome, my_adjust, my_weight, my_cluster)
stopifnot("A name is no column of the table" = all(used %in% names(own)))
stopifnot(
  "A level of education has no points" =
    all(own[[my_education]] %in% c(NA, names(my_points))),
  "Occupation and income have to be numbers" =
    is.numeric(own[[my_job]]) && is.numeric(own[[my_income]]),
  # A score outside the range would get less than 1 or more than 7 points
  "A score of an occupation lies outside my_job_range" =
    all(own[[my_job]] >= my_job_range[1] & own[[my_job]] <= my_job_range[2], na.rm = TRUE),
  "The outcome is no number" = is.numeric(own[[my_outcome]])
)

# A small table with fixed names. Without weights or clusters, everybody counts once and alone.
base <- data.table(y = own[[my_outcome]], education = own[[my_education]], job = own[[my_job]],
  income = own[[my_income]],
  w = if (is.null(my_weight)) 1 else own[[my_weight]],
  cluster = if (is.null(my_cluster)) seq_len(nrow(own)) else own[[my_cluster]])
base <- cbind(base, own[, my_adjust, with = FALSE])
base <- base[complete.cases(base[, c("y", "w", "cluster", my_adjust), with = FALSE])]

# ---- 3. The analysis: runs as it is ----------------------------------------------------------
# Points for the three parts. The income has 13 groups of equal size with steps of half a point.
base[, edu_points := my_points[education]]
base[, job_points := 1 + 6 * (job - my_job_range[1]) / (my_job_range[2] - my_job_range[1])]
place <- function(x, w) {
  # Place in the line of people, from 0 to 1. Equal values share the middle of their stretch.
  line <- data.table(x, w)[!is.na(x), .(w = sum(w)), keyby = x]
  line[, middle := (cumsum(w) - w / 2) / sum(w)]
  line$middle[match(x, line$x)]
}
base[, income_points := 1 + (ceiling(13 * place(income, w)) - 1) / 2]
base[, index := edu_points + job_points + income_points]

# Who has no index, and does the outcome differ?
base[, .(people = .N, outcome = weighted.mean(y, w)), keyby = .(has_index = !is.na(index))]

# The three groups of the index: lowest fifth, three fifths in the middle, highest fifth
full <- base[!is.na(index)]
full[, group := cut(place(index, w), c(0, 0.2, 0.8, 1), c("low", "medium", "high"))]
full[, .(people = .N, from = min(index), to = max(index), outcome = weighted.mean(y, w)),
  keyby = group]

# Index and parts in standard deviations
measures <- c("index", "edu_points", "job_points", "income_points")
in_sd <- function(x, w) (x - weighted.mean(x, w)) /
  sqrt(weighted.mean((x - weighted.mean(x, w))^2, w))
full[, (measures) := lapply(.SD, in_sd, w = w), .SDcols = measures]

# Gradients of all four measures, and the index minus each part
compare <- function(d) {
  slopes <- sapply(measures, function(m) {
    coef(lm(reformulate(c(m, my_adjust), "y"), data = d, weights = w))[[2]]
  })
  names(slopes) <- measures
  c(slopes, minus = slopes[["index"]] - slopes[-1])
}

# Intervals from new samples of whole clusters
setkey(full, cluster)
clusters <- unique(full$cluster)
set.seed(1)
draws <- replicate(my_draws,
  compare(full[.(sample(clusters, replace = TRUE)), allow.cartesian = TRUE]))
round(cbind(estimate = compare(full), t(apply(draws, 1, quantile, c(0.025, 0.975)))), 4)
```

The three last rows hold the index minus each part. The report names the three parts, their points, the household or person to whom they belong, and how many people had no index and why.
"""
open(P, "w").write(t)
