## ---- whole-variable ----
# The same people, with low education as the first level
people[, education_2 := factor(education, levels = c("low", "medium", "high"))]
model_2 <- lm(inactive ~ education_2 + abroad + ill + alone + sex + age, people,
  weights = weight)

# Contributions in per cent of the index
columns_2 <- model.matrix(model_2)[, -1]
part_2 <- coef(model_2)[-1] * apply(columns_2, 2, absolute_index) / average
per_cent_2 <- 100 * part_2 / index

# The rows of education in both versions
parts[term %like% "education", .(term, per_cent)]
per_cent_2[c("education_2medium", "education_2high")]

# Education as a whole in both versions
education_before <- parts[term %like% "education", sum(per_cent)]
education_after <- sum(per_cent_2[c("education_2medium", "education_2high")])
c(before = education_before, after = education_after)

## ---- even-spread ----
# Points that go along with the education of each person
own_points <- predict(model, type = "terms")[, "education"]
average_points <- weighted.mean(own_points, people$weight)
people[, even := inactive - own_points + average_points]

# The concentration index of this new variable
even_index <- absolute_index(people$even) / weighted.mean(people$even, people$weight)
even_index

## ---- smoking ----
# The same characteristics, with smoking as the outcome
for_smoking <- smokes ~ education + abroad + ill + alone + sex + age
model_smoking <- lm(for_smoking, people, weights = weight)

# Being born abroad: its share of all smoking, and its own index
average_smoking <- weighted.mean(people$smokes, people$weight)
average_abroad <- weighted.mean(people$abroad, people$weight)
share_abroad <- coef(model_smoking)[["abroad"]] * average_abroad / average_smoking
index_abroad <- absolute_index(people$abroad) / average_abroad
c(share = share_abroad, own_index = index_abroad)
smoking_abroad <- share_abroad * index_abroad

# The function gives the same number, and education as a whole
smoking <- decompose(people, for_smoking)
smoking
smoking_education <- smoking[["education"]]

# In per cent of the index
round(100 * smoking / smoking[["index"]], 1)

# Interval of the contribution of education from 200 new samples
set.seed(1)
smoking_draws <- replicate(200, decompose(people[sample(.N, replace = TRUE)], for_smoking))
smoking_limits <- quantile(smoking_draws["education", ], probs = c(0.025, 0.975))
smoking_limits
