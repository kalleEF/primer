## Question

How large would each value be if the total were shared equally among everyone?

## You need

One number for each person or unit.

## You get

One number in the unit of the values. It lies between the smallest and the largest value.

## Another method

[Some authors recommend the median for skewed data.]{C5} The median is the value in the middle of the sorted list, so it hardly notices a single extreme value.

## Formula

$$\bar{x} = \frac{1}{n} \sum_{i=1}^{n} x_i$$

[The mean $\bar{x}$ is the sum of all values divided by their number.]{C1} $n$ is the number of values, and $x_i$ is the value of person $i$.

## In R

```r
# dt: one row per person, with the column value and without missing entries
mean_value <- dt[, sum(value) / .N]
median_value <- dt[, median(value)]
```

## Reading the result

A mean of 7 visits says that all visits together would give 7 to each person. It does not say that anyone had 7 visits. A mean far above the median points to a few very large values.

## Typical mistakes

- Reading the mean as the usual case. [A single extreme value can move it far away from the other values.]{C3}
- Leaving out missing values without saying how many there were.

## In a paper

We report the mean number of visits per person and the median, because a few people had many visits.

## References

S1 S2
