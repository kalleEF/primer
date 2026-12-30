# Decomposing the concentration index: the toy example in R
# Run it from top to bottom. Five income groups, two characteristics, and something not measured.
library(data.table)

# ---- 1. The cases -------------------------------------------------------------------------------
# p1, p5: per cent with low education in the poorest and the richest fifth. n1, n5: without a job.
# e1, e2: points of pain that go along with each. base: pain of everybody. hidden: points per step
# towards the poorest that nobody has measured. income: 1 if income is in the regression.
cases <- data.table(
  case = c("default", "strong but even", "jobs for everybody", "hidden, without income",
    "hidden, with income", "jobs spread evenly", "equal contributions", "index of zero",
    "small base"),
  p1 = c(56, 36, 56, 56, 56, 56, 55, 56, 56), p5 = c(16, 36, 16, 16, 16, 16, 16, 16, 16),
  n1 = c(22, 22, 22, 22, 22, 12, 15, 2, 22), n5 = c(2, 2, 2, 2, 2, 12, 2, 22, 2),
  e1 = c(10, 30, 10, 10, 10, 10, 10, 10, 10), e2 = c(20, 20, 0, 20, 20, 20, 30, 20, 20),
  base = c(4, 4, 4, 4, 4, 4, 4, 4, 1), hidden = c(0, 0, 0, 1, 1, 0, 0, 0, 0),
  income = c(0, 0, 0, 0, 1, 0, 0, 0, 0)
)

# ---- 2. One row for each kind of person ---------------------------------------------------------
# In each fifth, the shares give the size of four groups: with and without low education and a job
kinds <- CJ(fifth = 1:5, low = 0:1, jobless = 0:1)

# ---- 3. The decomposition for one case ----------------------------------------------------------
decompose <- function(s) {
  d <- copy(kinds)

  # Shares in each fifth, with equal steps, and the weight of each kind of person
  d[, share_low := (s$p1 + (s$p5 - s$p1) * (fifth - 1) / 4) / 100]
  d[, share_jobless := (s$n1 + (s$n5 - s$n1) * (fifth - 1) / 4) / 100]
  d[, weight := 0.2 * fifelse(low == 1, share_low, 1 - share_low) *
    fifelse(jobless == 1, share_jobless, 1 - share_jobless)]

  # Pain, and the rank of the fifth in the line of incomes
  d[, pain := s$base + s$e1 * low + s$e2 * jobless + s$hidden * (5 - fifth)]
  d[, rank := (fifth - 0.5) / 5]

  # Concentration index without the division by the mean
  absolute <- function(x) 2 * sum(d$weight * x * (d$rank - 0.5))
  average <- sum(d$weight * d$pain)

  # The regression, with or without income
  formula <- if (s$income == 1) pain ~ low + jobless + rank else pain ~ low + jobless
  b <- coef(lm(formula, d, weights = weight))

  # Contribution: coefficient times the absolute index of the characteristic, over the mean
  education <- b[["low"]] * absolute(d$low) / average
  job <- b[["jobless"]] * absolute(d$jobless) / average
  own <- if (s$income == 1) b[["rank"]] * absolute(d$rank) / average else 0
  index <- absolute(d$pain) / average
  data.table(case = s$case, mean = average, index, education, job, ownIncome = own,
    rest = index - education - job - own)
}

# ---- 4. All cases -------------------------------------------------------------------------------
wide <- rbindlist(lapply(seq_len(nrow(cases)), function(i) decompose(cases[i])))
wide

# ---- 5. All values in one table -----------------------------------------------------------------
# melt() turns the columns of results into rows
results <- melt(wide, id.vars = "case", variable.name = "quantity", value.name = "value",
  variable.factor = FALSE)
results
