# Expected values of the tasks, calculated in another way: with predictions. A model of one group
# predicts the outcome of the people in the other group. Means of such predictions give all parts,
# and no coefficient has to be touched.
library(data.table)
people <- as.data.frame(fread("data/distress.csv"))
people <- people[!is.na(people$income), ]
people$education <- factor(people$education)

# Weighted mean of the predictions of a model for some people
mean_of <- function(model, who) weighted.mean(predict(model, who), who$weight)

# Average of two compositions: people change places, and each model stays
composition_of <- function(formula, first, second) {
  model_1 <- lm(formula, first, weights = weight)
  model_2 <- lm(formula, second, weights = weight)
  ((mean_of(model_1, first) - mean_of(model_1, second)) +
    (mean_of(model_2, first) - mean_of(model_2, second))) / 2
}

# Unemployed and employed people
jobless <- people[people$work == "unemployed", ]
working <- people[people$work == "employed", ]
formula <- distress ~ income + support + partner + education + age

# The contribution of education: only this column changes places. In a linear model without
# products, it does not matter what the other columns hold.
swap <- function(model) {
  terms_1 <- predict(model, jobless, type = "terms")[, "education"]
  terms_2 <- predict(model, working, type = "terms")[, "education"]
  weighted.mean(terms_1, jobless$weight) - weighted.mean(terms_2, working$weight)
}
model_jobless <- lm(formula, jobless, weights = weight)
model_working <- lm(formula, working, weights = weight)
education <- (swap(model_jobless) + swap(model_working)) / 2

# The model of the unemployed with the people who are employed
borrowed <- mean_of(model_jobless, working)

# Women and men with six variables
women <- people[people$sex == "female", ]
men <- people[people$sex == "male", ]
composition <- composition_of(update(formula, ~ . + work), women, men)
gap <- weighted.mean(women$distress, women$weight) - weighted.mean(men$distress, men$weight)

# The whole composition of the guided part, for comparison
composition_of(formula, jobless, working)

# All values in the order of the tasks
results <- data.table(
  task = c("category", "category", "borrowed-means", "women", "women"),

  # Names of the checks, as in tasks.json
  check = c("Education, low left out", "Education, high left out", "Mean with borrowed means",
    "Composition part, women minus men", "Remaining part, women minus men"),
  value = c(education, education, borrowed, composition, gap - composition)
)
results
