## ---- second-list ----
# Look up the other list and standardise it
people[scales, isei_whole := i.isei_whole, on = "job"]
people[, whole_z := standardise(isei_whole, weight)]

# Percentage points of dissatisfaction per standard deviation, with sex and age in the model
along_whole <- function(d) {
  100 * coef(lm(dissatisfied ~ whole_z + sex + age, data = d, weights = weight))[["whole_z"]]
}
gradient_whole <- along_whole(people)

# This list minus the one with decimals: limits from 200 new samples
lists_apart <- function(d) along_whole(d) - gradients(d)[["isei"]]
set.seed(3)
limits_lists <- quantile(replicate(200, lists_apart(new_sample())), c(0.025, 0.975))
c(gradient = gradient_whole, difference = lists_apart(people), limits_lists)

## ---- education ----
# Average status score of each level of education, in standard deviations
levels <- people[, .(isei_z = weighted.mean(isei_z, weight)), keyby = education]
levels

# From primary to tertiary education, in standard deviations
distance <- levels[education == "tertiary", isei_z] - levels[education == "primary", isei_z]
distance

# The gradient among people with the same education, sex and age
left_over <- function(d) {
  100 * coef(lm(dissatisfied ~ isei_z + education + sex + age, data = d,
    weights = weight))[["isei_z"]]
}
with_education <- left_over(people)

# 200 new samples: each gives the gradient that is left, and its distance from the one without
# education
set.seed(2)
new_gradients <- replicate(200, {
  d <- new_sample()
  c(left = left_over(d), change = left_over(d) - gradients(d)[["isei"]])
})

# The limits of the gradient that is left, and of the change
limits_education <- quantile(new_gradients["left", ], c(0.025, 0.975))
limits_change <- quantile(new_gradients["change", ], c(0.025, 0.975))
c(gradient = with_education, limits_education)
c(change = with_education - gradients(people)[["isei"]], limits_change)

## ---- no-farmers ----
# Everybody except farmers who sell their products
others <- people[!job %in% 611:613]

# Both gradients, in the same units as before
result <- gradients(others)
gradient_isei <- result[["isei"]]
gradient_siops <- result[["siops"]]
result

# 200 new samples of whole households
others_households <- unique(others$household)
setkey(others, household)
set.seed(1)
others_draws <- replicate(200,
  gradients(others[.(sample(others_households, replace = TRUE)), allow.cartesian = TRUE]))

# The limits of the difference: the third row
limits <- quantile(others_draws["difference", ], c(0.025, 0.975))
limits
