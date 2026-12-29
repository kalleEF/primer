import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
P = "/home/claude/work/v16/draft/measuring-income/practice/"
edit(P + "practice.Rmd", [
 ("- `:=` adds a column to an existing table, and `setorder()` sorts it.\n", "- `:=` adds a column to an existing table.\n- `known[places, fifth := i.fifth, on = \"modified\"]` looks up, for each person, the value of `fifth` in the second table. The `i.` says that the column comes from there.\n"),
 ("known[, root := income / sqrt(adults + children)]\nknown[, modified := income / (1 + 0.5 * (adults - 1) + 0.3 * children)]\nknown[, per_head := income / (adults + children)]\n\n# The same family", "known[, root := round(income / sqrt(adults + children), 2)]\nknown[, modified := round(income / (1 + 0.5 * (adults - 1) + 0.3 * children), 2)]\nknown[, per_head := round(income / (adults + children), 2)]\n\n# The same family"),
 ("First with one rule, step by step.\n", "First with one rule, step by step. Many households state round sums, such as 2,000 zloty. People with the same income get the same place in the row, the middle of the range that they cover together.\n"),
 ('''# Sort all people by the income that counts for them, the lowest first
setorder(known, modified)

# Place in the row from 0 to 1: all weights up to this person, divided by the sum of the weights
known[, place := cumsum(weight) / sum(weight)]

# Cut the row after 20, 40, 60 and 80 per cent. pmin() stops rounding from making a sixth part.
known[, fifth := pmin(5, ceiling(5 * place))]

# Incomes in zloty, and people dissatisfied with their health in per cent
known[, .(people = .N, from = min(modified), to = max(modified),
  dissatisfied = 100 * weighted.mean(dissatisfied, weight, na.rm = TRUE)), keyby = fifth]
''', '''# One row for each different income, the lowest first, with the weight of all people who have it
places <- known[, .(weight = sum(weight)), keyby = modified]

# Place from 0 to 1: the end of the range minus half of its width, over the sum of the weights
places[, place := (cumsum(weight) - weight / 2) / sum(weight)]

# Cut the row after 20, 40, 60 and 80 per cent. floor() rounds down: 0 to 4 become 1 to 5.
places[, fifth := 1 + floor(5 * place)]
known[places, fifth := i.fifth, on = "modified"]

# Share of all people, incomes in zloty, and people dissatisfied with their health in per cent
known[, .(share = 100 * sum(weight) / sum(known$weight), from = min(modified), to = max(modified),
  dissatisfied = 100 * weighted.mean(dissatisfied, weight, na.rm = TRUE)), keyby = fifth]
'''),
 ("In the lowest fifth, 19.2 per cent", "Because equal incomes stay together, the parts hold close to 20 per cent. In the lowest fifth, 19.2 per cent"),
 ("The code sorts people. What would change if it sorted households, one row for each?", "The code adds up the weights of people. What would change if each household counted once?"),
 ('''# x: income that counts, w: weight. The result is the fifth of each person, in the order of x.
fifth_of <- function(x, w) {
  row <- order(x)
  fifth <- integer(length(x))
  fifth[row] <- as.integer(pmin(5, ceiling(5 * cumsum(w[row]) / sum(w))))
  fifth
}
''', '''# x: income that counts, w: weight. The result is the fifth of each person, in the order of x.
fifth_of <- function(x, w) {
  row <- data.table(x, w)[, .(w = sum(w)), keyby = x]
  row[, fifth := 1 + floor(5 * (cumsum(w) - w / 2) / sum(w))]

  # match() finds the income of each person in the short table
  row$fifth[match(x, row$x)]
}
'''),
 ('''dt[, modified := income / (1 + 0.5 * (adults - 1) + 0.3 * children)]
dt[, root := income / sqrt(adults + children)]
dt[, per_head := income / (adults + children)]
''', '''dt[, modified := round(income / (1 + 0.5 * (adults - 1) + 0.3 * children), 2)]
dt[, root := round(income / sqrt(adults + children), 2)]
dt[, per_head := round(income / (adults + children), 2)]
'''),
 ('''ends_of <- function(d, rule) {
  row <- order(d[[rule]])
  place <- cumsum(d$weight[row]) / sum(d$weight)
  o <- d$outcome[row]
  w <- d$weight[row]

  # Weighted mean of the outcome among the people in one part of the row
  mean_in <- function(part) weighted.mean(o[part], w[part], na.rm = TRUE)
''', '''ends_of <- function(d, rule) {
  # One row for each different income, and its place in the row of all people
  row <- data.table(x = d[[rule]], w = d$weight)[, .(w = sum(w)), keyby = x]
  row[, place := (cumsum(w) - w / 2) / sum(w)]
  place <- row$place[match(d[[rule]], row$x)]

  # Weighted mean of the outcome among the people in one part of the row
  mean_in <- function(part) weighted.mean(d$outcome[part], d$weight[part], na.rm = TRUE)
'''),
])
edit(P + "second_route.R", [
 ('''# Fifth of income per head: position of each person in the sorted row, cut at four borders
row <- order(known$income / size)
known <- known[row, ]
reached <- cumsum(known$weight) / sum(known$weight)
known$fifth <- factor(1 + findInterval(reached, c(0.2, 0.4, 0.6, 0.8), left.open = TRUE))
''', '''# Fifth of income per head: weight of all people with less, plus half of those with the same income
head <- round(known$income / size, 2)
at <- tapply(known$weight, head, sum)
values <- as.numeric(names(at))
place <- sapply(values, function(v) sum(at[values < v]) + at[values == v] / 2) / sum(at)
fifths <- findInterval(place, c(0, 0.2, 0.4, 0.6, 0.8))
known$fifth <- factor(fifths[match(head, values)])
'''),
 ("income <- known$income / needs", "income <- round(known$income / needs, 2)"),
])
