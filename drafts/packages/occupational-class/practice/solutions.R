## ---- two-digits ----
# People at work without the armed forces, whose codes begin with 0
civil <- at_work[job >= 100]

# Two digits and a zero: 711 becomes 710. %/% divides and drops the rest.
civil[, job_2 := job %/% 10 * 10]

# Look up the class for the shorter code and the position
civil[key_long, class_2 := i.class, on = c(job_2 = "job", "position")]

# Per cent of the people whose class stays the same
same_class <- 100 * civil[, weighted.mean(class == class_2, weight)]
same_class

## ---- three-classes ----
# Three classes from nine
at_work[, joined := fcase(class %in% 1:2, "managers", class %in% 3:6, "intermediate",
  class %in% 7:9, "workers")]

# Per cent dissatisfied with their health in each of them
at_work[, .(dissatisfied = 100 * weighted.mean(dissatisfied, weight)), keyby = joined]

# Workers minus managers and professionals, in percentage points, for any table of people
gap_of <- function(d) {
  d[joined == "workers", 100 * weighted.mean(dissatisfied, weight)] -
    d[joined == "managers", 100 * weighted.mean(dissatisfied, weight)]
}
gap_three <- gap_of(at_work)

# The same in 200 new samples of households, and the limits
setkey(at_work, household)
homes <- unique(at_work$household)
set.seed(2)
new_gaps <- replicate(200,
  gap_of(at_work[.(sample(homes, replace = TRUE)), allow.cartesian = TRUE]))
limits_three <- quantile(new_gaps, c(0.025, 0.975))
c(gap = gap_three, limits_three)

## ---- men-women ----
# The step from one way of counting to the other, for men and for women
men_grows <- gaps(jobs[sex == "male"])[["difference"]]
women_grows <- gaps(jobs[sex == "female"])[["difference"]]
c(men = men_grows, women = women_grows)

# The difference between them in 200 new samples of households. Men and women of a household
# come from the same draw.
men_minus_women <- function(people) {
  gaps(people[sex == "male"])[["difference"]] - gaps(people[sex == "female"])[["difference"]]
}
set.seed(1)
more_draws <- replicate(200, men_minus_women(new_sample()))
limits <- quantile(more_draws, probs = c(0.025, 0.975))
limits
