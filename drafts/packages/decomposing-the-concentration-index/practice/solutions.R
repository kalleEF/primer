## ---- whole-variable ----
# Add up the rows of education
education_per_cent <- parts[term %like% "education", sum(per_cent)]

# The rest in per cent of the index
rest_per_cent <- 100 * (index - sum(parts$contribution)) / index
c(education = education_per_cent, rest = rest_per_cent)

## ---- even-spread ----
# Points that go along with the education of each person
own_points <- predict(model, type = "terms")[, "education"]
average_points <- weighted.mean(own_points, people$weight)
people[, even := inactive - own_points + average_points]

# The concentration index of this new variable
even_index <- absolute_index(people$even) / weighted.mean(people$even, people$weight)
even_index

## ---- smoking ----
# Mean and index of daily smoking
smoking_average <- weighted.mean(people$smokes, people$weight)
smoking_index <- absolute_index(people$smokes) / smoking_average

# The same characteristics as before, so the columns can be used again
smoking_model <- lm(smokes ~ education + abroad + ill + alone + sex + age, people,
  weights = weight)
smoking_parts <- coef(smoking_model)[-1] * apply(columns, 2, absolute_index) / smoking_average

# Contributions of education as a whole and of being born abroad
smoking_education <- sum(smoking_parts[c("educationmedium", "educationlow")])
smoking_abroad <- smoking_parts[["abroad"]]
c(index = smoking_index, education = smoking_education, abroad = smoking_abroad)
round(100 * smoking_parts / smoking_index, 1)
