# Second calculation of every number in explainer, case, quiz and tutor
library(data.table)
cat("explainer 1: averages", .8*10+.1*50, .3*10+.2*50, " harm", c(.1,.8,.1)%*%c(1,1.5,9), c(.5,.3,.2)%*%c(1,1.5,9), " ratio", (c(.5,.3,.2)%*%c(1,1.5,9))/(c(.1,.8,.1)%*%c(1,1.5,9)), "\n")
h <- c(.1,.8,.1)%*%c(1,2,8); l <- c(.3,.5,.2)%*%c(1,3,12); e <- c(.1,.8,.1)%*%c(1,3,12); cat("explainer 2:", h, l, l-h, e, e-h, (l-h)-(e-h), "\n")
cat("hidden: 20*log2(2), 20*log2(3):", 20*log2(2), 20*log2(3), " bottles of wine (75 cl, 13% = 9.75 units):", 20/9.75, 23.28/9.75, "\n")
cat("case: fall of the ratio", 1-1.48/1.54, 1-1.28/1.54, " excess", (.54-.48)/.54, (.54-.28)/.54, " logarithm", 1-log(1.28)/log(1.54), "\n")
cat("Q3: averages", .4*30, 12, " harm", .6*1+.4*5, " ratio", (.6+2)/2, " Q5:", .2+.8*4, .4*2+.6*7, .2*2+.8*7, " gaps", (.4*2+.6*7)-(.2+3.2), (.4+5.6)-3.4, " Q7:", (1.5-.9)/1.5, 1-1.9/2.5, " Q14:", 15*log2(4), " Q15:", .2/.8, 1-1.6/1.8, "\n")
s <- fread("/home/claude/work/v16/draft/alcohol-harm-paradox/practice/data/scotland.csv")
w <- dcast(s, position + drinking ~ group, value.var = c("events", "person_years")); w[, r := (events_lower/person_years_lower)/(events_higher/person_years_higher)]; w[, se := sqrt(1/events_lower + 1/events_higher)]
print(w[position %in% c("area", "education"), .(position, drinking, r, lo = r*exp(-1.96*se), hi = r*exp(1.96*se))], digits = 3)
d <- fread("/home/claude/work/v16/draft/alcohol-harm-paradox/practice/data/spain.csv"); print(d[, .(.N, none = 100*mean(drinker != "current"), g = mean(grams), o40 = 100*mean(grams > 40), b = 100*mean(binge)), keyby = .(sex, education)], digits = 4)
