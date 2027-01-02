# Expected values of the tasks, calculated in another way: base R with tapply(), a slope from
# covariances, and limits from a jackknife over blocks of people
library(data.table)
poland <- as.data.frame(fread("data/poland.csv"))
poland$late <- poland$year > 2010
poland$cohort <- 5 * (poland$born %/% 5)
poland$level <- match(poland$education, c("primary", "vocational", "secondary", "tertiary"))

# Place of each person: weight of all lower levels in the cohort, plus half of the own level
place_of <- function(d) {
  place <- numeric(nrow(d))
  for (k in unique(d$cohort)) {
    rows <- d$cohort == k
    size <- tapply(d$weight[rows], factor(d$level[rows], levels = 1:4), sum, default = 0)

    # Weight of the lower levels plus half of the level itself, over the total weight
    middle <- (c(0, cumsum(size)[1:3]) + size / 2) / sum(size)
    place[rows] <- middle[d$level[rows]]
  }
  place
}

# Weighted mean, and minus the slope from the weighted covariance with the place
mean_w <- function(x, w) sum(x * w) / sum(w)
ends_of <- function(d) {
  x <- d$place - mean_w(d$place, d$weight)
  -100 * mean_w(x * d$smokes, d$weight) / mean_w(x^2, d$weight)
}

# Lowest minus highest level
certificates_of <- function(d) {
  100 * (mean_w(d$smokes[d$level == 1], d$weight[d$level == 1]) -
    mean_w(d$smokes[d$level == 4], d$weight[d$level == 4]))
}

# Women: both gaps in the late period, and the change from the bottom to the top
women <- poland[poland$sex == "female", ]
change_of <- function(d) {
  d$place <- place_of(d)
  ends_of(d[d$late, ]) - ends_of(d[!d$late, ])
}
women$place <- place_of(women)
late_certificates <- certificates_of(women[women$late, ])
late_ends <- ends_of(women[women$late, ])

# Distance between the outer levels in each period, and what it does to the early gap
way_of <- function(d) {
  diff(sapply(c(1, 4), function(k) mean_w(d$place[d$level == k], d$weight[d$level == k])))
}
borders <- certificates_of(women[!women$late, ]) *
  (way_of(women[women$late, ]) / way_of(women[!women$late, ]) - 1)

# Jackknife: leave out one of 100 random blocks of people at a time
set.seed(5)
people <- unique(women$person)
block <- sample(rep(1:100, length.out = length(people)))
without <- sapply(1:100, function(k) {
  change_of(women[!women$person %in% people[block == k], ])
})
se <- sqrt(99 / 100 * sum((without - mean(without))^2))
limits <- change_of(women) + c(-1.96, 1.96) * se

# Lowest fifth of the men born from 1970 to 1974: go through the row from the bottom
men <- poland[poland$sex == "male" & poland$cohort == 1970, ]
row <- men[order(men$level), ]
covered <- cumsum(row$weight) / sum(row$weight)

# Part of each person who stands below the place 0.2. Within a level, everybody counts the same.
size <- tapply(men$weight, men$level, sum) / sum(men$weight)
smokers <- 100 * sapply(1:4, function(k) mean_w(men$smokes[men$level == k],
  men$weight[men$level == k]))
inside <- pmax(0, pmin(size, 0.2 - c(0, cumsum(size)[1:3])))
fifth <- sum(inside * smokers) / 0.2
table(row$level[covered <= 0.2])

# Lower limit of the fifth: weights that count how often a person is drawn
set.seed(8)
one_fifth <- function() {
  w <- men$weight * tabulate(sample(nrow(men), replace = TRUE), nrow(men))
  part <- tapply(w, men$level, sum) / sum(w)

  # Smokers by level in this sample, and the parts of the fifth
  smoke <- 100 * sapply(1:2, function(k) mean_w(men$smokes[men$level == k], w[men$level == k]))
  (part[[1]] * smoke[1] + (0.2 - part[[1]]) * smoke[2]) / 0.2
}
fifth_lower <- quantile(replicate(400, one_fifth()), 0.025)

# Years of schooling: slope from covariances, and the residuals by level
late <- poland[poland$sex == "male" & poland$late & !is.na(poland$school), ]
x <- late$school - mean_w(late$school, late$weight)

# Slope, and what the line leaves over for each person
slope <- mean_w(x * late$smokes, late$weight) / mean_w(x^2, late$weight)
residual <- late$smokes - mean_w(late$smokes, late$weight) - slope * x

# Average of what is left over in each level, in points
misfit <- 100 * sapply(1:4, function(k) mean_w(residual[late$level == k],
  late$weight[late$level == k]))

# Lower limit of the slope: each person gets a weight for how often a sample would draw them
set.seed(6)
numbers <- unique(late$person)
one_slope <- function() {
  times <- tabulate(sample(length(numbers), replace = TRUE), length(numbers))
  w <- late$weight * times[match(late$person, numbers)]

  # Slope from the weighted covariance
  x <- late$school - mean_w(late$school, w)
  100 * mean_w(x * late$smokes, w) / mean_w(x^2, w)
}
lower <- quantile(replicate(400, one_slope()), 0.025)

# All values in the order of the tasks
results <- data.table(
  task = c(rep("women", 4), rep("lowest-fifth", 2), rep("years", 4)),

  # Names of the checks, as in tasks.json
  check = c("Gap between certificates, late", "Growth by the borders alone",
    "Bottom to top, late", "Lower limit of the change", "Smokers in the lowest fifth",
    "Lower limit of the fifth", "Points per year of schooling", "Misfit for primary education",
    "Misfit for secondary education", "Lower limit of the slope"),

  # The second calculation of each
  value = c(late_certificates, borders, late_ends, limits[1], fifth, fifth_lower, 100 * slope,
    misfit[1], misfit[3], lower)
)
results
