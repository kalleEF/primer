# Test of the R lines on the cheat sheet: smoking among men in Poland, two periods

## ---- before ----
library(data.table)

# The people of the practice under the names that the lines expect
levels_in_order <- c("primary", "vocational", "secondary", "tertiary")
dt <- fread("data/poland.csv")[sex == "male", .(outcome = smokes,
  level = factor(education, levels = levels_in_order), cohort = 5 * (born %/% 5),
  period = fifelse(year < 2010, "early", "late"), weight, id = person)]

## ---- after ----
# Second calculation: the share of the weight below each person, plus half of their own level
second <- copy(dt)[, step := as.integer(level)]
second[, below := sapply(step, function(k) sum(weight[step < k])), by = cohort]
second[, same := sum(weight), by = .(cohort, step)]
second[, place := (below + same / 2) / sum(weight), by = cohort]

# Four numbers for one period, with predictions of a line at both ends of the row
numbers_of <- function(d) {
  line <- lm(outcome ~ place, d, weights = weight)

  # Average, size of the lowest level, gap between the outer levels, both ends of the line
  100 * c(d[, sum(outcome * weight) / sum(weight)],
    d[step == 1, sum(weight)] / d[, sum(weight)],
    d[step == 1, sum(outcome * weight) / sum(weight)] -
      d[step == 4, sum(outcome * weight) / sum(weight)],
    -diff(predict(line, data.table(place = 0:1))))
}
early <- numbers_of(second[period == "early"])
late <- numbers_of(second[period == "late"])

# The lines of the sheet against the second calculation
names_of_four <- c("average", "share of the lowest level", "between certificates",
  "bottom to top")
results <- data.table(
  quantity = paste(rep(c("early:", "late:", "change:"), each = 4), names_of_four),
  value = as.vector(t(gaps(dt))),
  expected = c(early, late, late - early)
)
results
