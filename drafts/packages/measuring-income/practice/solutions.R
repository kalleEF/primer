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

# The difference between both gaps, per head minus total, in 200 new samples. rates_of() forms
# the fifths anew each time.
set.seed(1)
older_draws <- replicate(200, {
  new <- new_sample()
  total <- rates_of(new, "total", from_age = 65)
  head <- rates_of(new, "per_head", from_age = 65)
  (head[1] - head[5]) - (total[1] - total[5])
})

# The middle 95 per cent
older_limits <- quantile(older_draws, c(0.025, 0.975))
older_limits

## ---- risk ----
# Weighted median: the first income at which half of all weights is reached
median_of <- function(x, w) {
  order_of_x <- order(x)
  x[order_of_x][cumsum(w[order_of_x]) >= sum(w) / 2][1]
}

# Line, and people below it in per cent, for the people in a table and one rule
risk_of <- function(d, rule) {
  x <- d[[rule]]
  line <- 0.6 * median_of(x, d$weight)
  below <- x < line
  alone_65 <- d$age >= 65 & d$adults + d$children == 1

  # Share of the weight that lies below the line, in each group
  c(line = line,
    all = 100 * weighted.mean(below, d$weight),
    children = 100 * weighted.mean(below[d$age < 14], d$weight[d$age < 14]),
    aged_65_alone = 100 * weighted.mean(below[alone_65], d$weight[alone_65]))
}
risk_modified <- risk_of(known, "modified")
risk_root <- risk_of(known, "root")
rbind(risk_modified, risk_root)

# Interval for the people aged 65 or older who live alone, modified scale
set.seed(1)
risk_draws <- replicate(200, risk_of(new_sample(), "modified")[["aged_65_alone"]])
risk_limits <- quantile(risk_draws, c(0.025, 0.975))
risk_limits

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
