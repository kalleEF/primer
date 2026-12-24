# Solutions for the practice of the package "{{TITLE}}".
# Each section replaces the task with the same name in practice.Rmd.

## ---- first-task ----
# Mean of each group
by_group <- people[, .(mean = mean(value)), keyby = group]
by_group

## ---- second-task ----
# Leave out the extreme value
mean_without <- people[value <= 20, mean(value)]
mean_without
