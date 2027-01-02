## ---- older ----
# People aged 65 or older who were asked about their health
older <- known[age >= 65 & !is.na(dissatisfied)]

# Dissatisfied people in each fifth of total income and of income per head, in per cent
by_total <- older[, .(people = .N, rate = 100 * weighted.mean(dissatisfied, weight)),
  keyby = fifth_total]
by_head <- older[, .(people = .N, rate = 100 * weighted.mean(dissatisfied, weight)),
  keyby = fifth_per_head]
by_total
by_head

# Lowest minus highest fifth under each rule, in percentage points
gap_total <- by_total$rate[1] - by_total$rate[5]
gap_head <- by_head$rate[1] - by_head$rate[5]
c(gap_total, gap_head)

## ---- risk ----
# Weighted median: the first income at which half of all weights is reached
median_of <- function(x, w) {
  order_of_x <- order(x)
  x[order_of_x][cumsum(w[order_of_x]) >= sum(w) / 2][1]
}

# Line, and people below it in per cent, for one rule
risk_of <- function(x) {
  line <- 0.6 * median_of(x, known$weight)
  below <- x < line
  alone_65 <- known$age >= 65 & known$adults + known$children == 1

  # Share of the weight that lies below the line, in each group
  c(line = line,
    all = 100 * weighted.mean(below, known$weight),
    children = 100 * weighted.mean(below[known$age < 14], known$weight[known$age < 14]),
    aged_65_alone = 100 * weighted.mean(below[alone_65], known$weight[alone_65]))
}
risk_modified <- risk_of(known$modified)
risk_root <- risk_of(known$root)
rbind(risk_modified, risk_root)

## ---- missing ----
# Share of the people whose household did not state an income
people[, no_income := is.na(income)]
missing_share <- people[, 100 * sum(weight[no_income]) / sum(weight)]
missing_share

# Dissatisfied people without minus those with a stated income, in percentage points
difference_of <- function(d) d[!is.na(dissatisfied), 100 * (
  weighted.mean(dissatisfied[no_income], weight[no_income]) -
    weighted.mean(dissatisfied[!no_income], weight[!no_income]))]
missing_difference <- difference_of(people)
missing_difference

# New samples of households with all their members
all_ids <- unique(people$household)
setkey(people, household)
set.seed(1)
missing_draws <- replicate(200, difference_of(
  people[.(sample(all_ids, replace = TRUE)), allow.cartesian = TRUE]))
missing_limits <- quantile(missing_draws, probs = c(0.025, 0.975))
missing_limits

# Average age of both groups, among the people who were asked
people[!is.na(dissatisfied), .(age = weighted.mean(age, weight)), keyby = no_income]
