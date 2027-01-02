## ---- top-rung ----
# The design without the people on rung 10. subset() keeps the information on areas and clusters.
without_top <- subset(design, rung < 10)

# Both gradients, as in the guided part
alone_2 <- gradient(without_top, "poor", "rung_z")
beside_2 <- gradient(without_top, "poor", c("rung_z", objective))
rbind(alone_2, beside_2)

## ---- mood ----
# Only people who told their mood, with their new sets of weights
with_mood <- subset(new_samples, !is.na(mood))

# The rung beside the objective measures, before and after mood enters the model
mood_result <- withReplicates(with_mood, both, first = c("rung_z", objective),
  second = c("rung_z", objective, "mood"))
cbind(estimate = coef(mood_result), confint(mood_result))

## ---- other-outcome ----
# Only people who were asked about high blood pressure
asked <- subset(design, !is.na(high_pressure))

# Rating minus diagnosis as an outcome of its own: 1, 0 or -1 for each person
asked <- update(asked, difference = poor - high_pressure)
measures_in <- c("rung_z", objective)
rating <- gradient(asked, "poor", measures_in)
diagnosis <- gradient(asked, "high_pressure", measures_in)
gap <- gradient(asked, "difference", measures_in)
rbind(rating, diagnosis, gap)

## ---- twice ----
# The same people, two years apart
twice <- fread("data/twice.csv")
r_ladder <- twice[, cor(place_2018, place_2020)]

# Per cent of people whose two answers lie three rungs or more apart
moved <- twice[, 100 * mean(abs(place_2020 - place_2018) >= 3)]

# 1,000 new samples of people with repetition, and the middle 95 per cent of the correlations
set.seed(1)
draws <- replicate(1000, twice[sample(.N, replace = TRUE), cor(place_2018, place_2020)])
limits <- quantile(draws, c(0.025, 0.975))
c(correlation = r_ladder, limits, moved = moved)

# Schooling for comparison. A few people gave no years, so only complete pairs count.
twice[, cor(school_2018, school_2020, use = "complete.obs")]
