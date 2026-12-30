# The same results on a second way: normal equations and sums over clusters in place of survey,
# and the correlation from its formula with an interval after Fisher in place of new samples
library(data.table)
answers <- fread("data/answers.csv", na.strings = "")
answers[, poor := as.integer(health %in% c("fair", "poor"))]

# Standard deviations with the weights as shares
in_sd <- function(x) {
  p <- answers$weight / sum(answers$weight)
  distance <- x - sum(p * x)
  distance / sqrt(sum(p * distance^2))
}

# Columns of the model: rung, three measures, sex, age, its square and four years
rung <- in_sd(-answers$place)
objective <- cbind(in_sd(answers$school), in_sd(answers$prestige), in_sd(log(answers$income)))
years <- sapply(c(2012, 2014, 2016, 2018), function(y) answers$year == y)
rest <- cbind(1, answers$sex == "male", answers$age, answers$age^2, years)

# Gradient of the rung with its interval. inside: which people count. Everybody else gets the
# weight 0, so that areas and clusters stay complete.
slope <- function(y, x, inside) {
  w <- answers$weight * inside
  y[!inside] <- 0
  x[!inside, ] <- 0

  # Leave out columns that say nothing new, such as years in which nobody of them was asked
  independent <- qr(x)
  x <- x[, sort(independent$pivot[seq_len(independent$rank)])]

  # The normal equations
  inverse <- solve(crossprod(x, w * x))
  b <- drop(inverse %*% crossprod(x, w * y))

  # What each person adds to the coefficient of the rung, summed up for each cluster
  part <- drop((x * (w * drop(y - x %*% b))) %*% inverse[, 1])
  total <- data.table(area = answers$area, cluster = answers$cluster, part)[,
    .(part = sum(part)), by = .(area, cluster)]

  # Spread of the clusters within each area. An area with one cluster is compared with the mean.
  total[, `:=`(n = .N, centre = if (.N > 1) mean(part) else 0), by = area]
  variance <- total[, sum(fifelse(n > 1, n / pmax(n - 1, 1), 1) * (part - centre)^2)]
  used <- total[part != 0 | n > 1]
  freedom <- nrow(used) - uniqueN(used$area) + 1 - ncol(x)
  100 * (b[1] + c(0, -1, 1) * qt(0.975, freedom) * sqrt(variance))
}

# All tasks: the rung alone or beside the measures, among different people. The age is centred to
# keep the numbers small.
centred <- cbind(rest[, 1:2], rest[, 3] - 50, (rest[, 3] - 50)^2 / 100, rest[, 5:8])
beside <- cbind(rung, objective, centred)
no_top <- answers$place > 1

# People who told their mood, with two columns for its three answers
told_mood <- !is.na(answers$mood)
moods <- cbind(answers$mood %in% "pretty happy", answers$mood %in% "very happy")

# People who were asked about high blood pressure
asked <- !is.na(answers$high_pressure)
pressure <- fifelse(asked, answers$high_pressure, 0L)
rating <- slope(answers$poor, beside, asked)
diagnosis <- slope(pressure, beside, asked)
gap <- slope(answers$poor - pressure, beside, asked)

# Correlation of two answers from sums, and an interval after Fisher's transformation
twice <- fread("data/twice.csv")
a <- twice$place_2018 - mean(twice$place_2018)
b <- twice$place_2020 - mean(twice$place_2020)
r <- sum(a * b) / sqrt(sum(a^2) * sum(b^2))
fisher <- tanh(atanh(r) + c(-1.96, 1.96) / sqrt(nrow(twice) - 3))
far <- twice[place_2020 - place_2018 >= 3 | place_2018 - place_2020 >= 3, .N]

# One row for each check of the tasks
results <- rbindlist(list(
  data.table(task = "top-rung", check = c("Rung alone, without rung 10",
    "Beside the measures, without rung 10"),
  value = c(slope(answers$poor, cbind(rung, centred), no_top)[1],
    slope(answers$poor, beside, no_top)[1])),
  # The second and the third task
  data.table(task = "mood", check = "Beside measures and mood",
    value = slope(answers$poor, cbind(beside, moods), told_mood)[1]),
  data.table(task = "other-outcome", check = c("Rating of health", "Diagnosis",
    "Rating minus diagnosis", "Upper limit of the difference"),
  value = c(rating[1], diagnosis[1], gap[1], gap[3])),
  # The last task
  data.table(task = "twice", check = c("Correlation of the two answers",
    "Moved by three rungs or more", "Lower limit of the correlation",
    "Upper limit of the correlation"),
  value = c(r, 100 * far / nrow(twice), fisher))
))
results
