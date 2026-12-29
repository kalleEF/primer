"""Fills the open texts of the practice and adds tasks and the script for own data."""
P = "/home/claude/work/v16/draft/occupational-status-and-prestige/practice/practice.Rmd"
t = open(P).read()
def sub(a, b):
    global t
    assert t.count(a) == 1, a; t = t.replace(a, b)
sub("TEXT_INTERVALS", """The gradient along the status score has an interval from about −2.4 to −1.2 points, the one along prestige from −2.6 to −1.3. The difference of 0.03 points lies between about −0.3 and 0.4. So the data show no difference between the two scales, and one of more than half a point would hardly fit them.

::: check
Each gradient has an interval that is 1.2 to 1.3 points wide. The one of the difference is only 0.7 points wide. How can this be?
+++
Both gradients come from the same people in each new sample. If a sample happens to hold many cleaners who are dissatisfied with their health, both gradients become steeper together. In the difference, this common part cancels out. Whoever compares the two separate intervals would miss this.
:::""")
sub("TEXT_DISAGREE", """Farmers who sell their products (the first two rows) stand 1.2 to 1.3 standard deviations higher by prestige than by status score. People who grow food for themselves stand much lower by prestige. They have 5 points, the lowest value of the whole scale. The two results for everybody look alike, and still they give these groups other places.

## Tasks {#tasks}

Suppose that another team has used the list with whole numbers. Does this change the gradient? Look up `isei_whole`, standardise it, and calculate the gradient in percentage points per standard deviation.

```{r second-list, exercise=TRUE, eval=FALSE}
# Look up the other list and standardise it
people[scales, isei_whole := ____, on = "job"]
people[, whole_z := ____]

# Percentage points of dissatisfaction per standard deviation, with sex and age in the model
model_whole <- lm(____, data = people, weights = weight)
gradient_whole <- 100 * coef(model_whole)[["whole_z"]]
gradient_whole
```

A colleague suggests to add people's own education to the model with `isei_z`. First look how far apart the levels of education stand on the status score. Then calculate the gradient that is left.

```{r education, exercise=TRUE, eval=FALSE}
# Average status score of each level of education, in standard deviations
levels <- people[, .(isei_z = ____), keyby = education]
levels

# From primary to tertiary education, in standard deviations
distance <- levels[education == "tertiary", isei_z] - levels[education == "primary", isei_z]
distance

# The gradient among people with the same education, sex and age
model_education <- lm(____, data = people, weights = weight)
with_education <- 100 * coef(model_education)[["isei_z"]]
with_education
```

Now without a template. Leave out the farmers who sell their products (codes 611 to 613). Keep the columns `isei_z` and `siops_z` as they are, so that the units stay the same. Calculate both gradients and store them in `gradient_isei` and `gradient_siops`. Then find the interval of their difference, status score minus prestige, with 200 new samples of households, and store both limits in `limits`. The function `gradients()` helps.

Write two sentences for a report before you open the explanation: what do the farmers change, and how sure is it? Ten to fifteen minutes are normal for this task.

```{r no-farmers, exercise=TRUE, eval=FALSE}
# Both gradients without the farmers, and the limits of their difference
gradient_isei <- NULL
gradient_siops <- NULL
limits <- NULL
____
```

## Your own data {#own}

The script gives each job two scores and compares an outcome along both scales. As delivered, it repeats the analysis of this practice.

- Your job codes have to be ISCO-08 with three digits. Four digits become three with `job %/% 10`. ISCO-88 needs other lists.
- Give people without work the code of their last job, and mention in the report how many have none.
- Put sex and age into `my_adjust`. Education or income in this list would change the question: they are part of what a status score measures.
- The script compares two columns of `scales.csv`: `isei`, `isei_whole` or `siops`. You can add columns of your own to this file.
- An outcome of yes or no needs the values 1 and 0. Multiply the results by 100 for percentage points.

```{r own-data, own_data=TRUE, eval=FALSE}
# ---- 1. Your data: change this part ----------------------------------------------------------
library(data.table)
my_file <- "data/people.csv"
own <- fread(my_file, na.strings = c("", "NA"))

# Names of your columns. Without weights or clusters: NULL
my_job <- "job"
my_outcome <- "dissatisfied"
my_adjust <- c("sex", "age")
my_weight <- "weight"
my_cluster <- "household"

# The two scales that you compare: columns of scales.csv
my_scales <- c("isei", "siops")

# Number of new samples for the intervals. For a paper: 500 or more
my_draws <- 200

# ---- 2. Checks: run them as they are ---------------------------------------------------------
used <- c(my_job, my_outcome, my_adjust, my_weight, my_cluster)
scales <- fread("data/scales.csv")
stopifnot(
  "A name is no column of the table" = all(used %in% names(own)),
  "A scale is no column of scales.csv" = all(my_scales %in% names(scales)),
  "The outcome is no number" = is.numeric(own[[my_outcome]])
)

# Codes that the lists do not know. More than a few point to another version of ISCO.
own[!own[[my_job]] %in% c(NA, scales$job), .(people = .N), by = my_job]

# A small table with fixed names
base <- data.table(job = as.integer(own[[my_job]]), y = as.numeric(own[[my_outcome]]),
  # Without weights or clusters, everybody counts once and stands alone
  w = if (is.null(my_weight)) 1 else own[[my_weight]],
  cluster = if (is.null(my_cluster)) seq_len(nrow(own)) else own[[my_cluster]])
base <- cbind(base, own[, my_adjust, with = FALSE])

# Both scores of each job. match() finds the row of each code in the list.
row <- match(base$job, scales$job)
base[, `:=`(first = scales[[my_scales[1]]][row], second = scales[[my_scales[2]]][row])]

# Who stays out: no job code, a code without a score, or another missing value
complete <- complete.cases(base)
c(rows = nrow(base), complete = sum(complete))
base <- base[complete]

# ---- 3. The analysis: runs as it is ----------------------------------------------------------
# Mean and standard deviation of both scales: they belong into the report
spread <- function(x, w) sqrt(weighted.mean((x - weighted.mean(x, w))^2, w))
base[, .(scale = my_scales, mean = c(weighted.mean(first, w), weighted.mean(second, w)),
  sd = c(spread(first, w), spread(second, w)))]

# Distance from the mean in standard deviations
base[, first_z := (first - weighted.mean(first, w)) / spread(first, w)]
base[, second_z := (second - weighted.mean(second, w)) / spread(second, w)]

# Gradients along both scales and their difference
gradients <- function(d) {
  slope <- function(score) {
    coef(lm(reformulate(c(score, my_adjust), response = "y"), data = d, weights = w))[[2]]
  }
  result <- c(slope("first_z"), slope("second_z"))
  setNames(c(result, result[1] - result[2]), c(my_scales, "difference"))
}

# Intervals from new samples of whole clusters
setkey(base, cluster)
clusters <- unique(base$cluster)
set.seed(1)
draws <- replicate(my_draws,
  gradients(base[.(sample(clusters, replace = TRUE)), allow.cartesian = TRUE]))
round(cbind(estimate = gradients(base), t(apply(draws, 1, quantile, c(0.025, 0.975)))), 4)

# The occupations whose places differ most, among those with 1 per cent of the people or more
by_job <- base[, .(people = .N, apart = mean(first_z - second_z), y = weighted.mean(y, w)),
  keyby = job][people >= 0.01 * nrow(base)]
by_job[scales, occupation := i.occupation, on = "job"]
by_job[order(-abs(apart))][1:5]
```

The report names both scales with the source and version of their lists, the version of the job code, the standard deviation of each scale, and how people without work were treated.""")
open(P, "w").write(t)
