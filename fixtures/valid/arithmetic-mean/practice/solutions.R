# Solutions for the practice of the package "Arithmetic mean".
# Each section replaces the task with the same name in practice.Rmd.

## ---- group-means ----
# Calculate the mean number of visits in each group
by_group <- people[, .(mean = mean(visits)), keyby = group]
by_group

## ---- without-extreme ----
# Keep people with at most 20 visits
mean_without <- people[visits <= 20, mean(visits)]
mean_without
