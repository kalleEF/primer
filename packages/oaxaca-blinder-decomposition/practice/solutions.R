## ---- category ----
# The same people, with high education as the first level
two[, education_2 := factor(education, levels = c("high", "medium", "low"))]
other <- split_gap(distress ~ income + support + partner + education_2 + age,
  two[work == "unemployed"], two[work == "employed"])

# Contribution of education to the composition part: the sum of its two rows, in both versions
education_before <- gap[term %like% "education", sum(composition)]
education_after <- other[term %like% "education", sum(composition)]
c(before = education_before, after = education_after)

# The rows of the remaining part, to compare
gap[term %like% "education|Intercept", .(term, composition, remaining)]
other[term %like% "education|Intercept", .(term, composition, remaining)]

## ---- borrowed-means ----
# Sum over all rows of the table gap: a mean times a coefficient
borrowed <- gap[, sum(mean_2 * coefficient_1)]
borrowed

## ---- women ----
# Women minus men with six variables, both sums
women_men <- split_gap(distress ~ work + income + support + partner + education + age,
  distress[sex == "female"], distress[sex == "male"])
women_men[, .(term, mean_1, mean_2, composition)]
women_composition <- women_men[, sum(composition)]
women_remaining <- women_men[, sum(remaining)]
c(composition = women_composition, remaining = women_remaining)

# The contribution of work: the sum of its two rows
women_men[term %like% "work", sum(composition)]

# Interval of the composition part from 200 new samples
set.seed(1)
women_limits <- limits_of(distress ~ work + income + support + partner + education + age,
  distress[sex == "female"], distress[sex == "male"])["composition", ]
women_limits
