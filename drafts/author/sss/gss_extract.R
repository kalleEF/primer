# One pass through the large file: keep the few variables that the primer needs
load("/home/claude/work/v16/data/kjhealy_gssr/data/gss_all.rda")
want <- c("year","id","ballot","form","version","age","sex","race","racecen1","born","educ","degree","prestg80","prestg10","sei","sei10","realinc","coninc","income16","income06","rincom16","hompop","adults","babies","preteen","teens","rank","class","finrela","satfin","finalter","health","health1","happy","life","hapmar","satjob","trust","fair","helpful","hlthmntl","hlthphys","emoprobs","qoflife","actssoc","mntlhlth","physhlth","hlthdays","fatigue","depress","wrkstat","marital","region","maeduc","paeduc","papres10","pasei10","mapres10","incom16","wtssall","wtssnr","wtssps","wtsscomp","vstrat","vpsu","mode","smoke","height","weight","diabetes","hyperten","arthrtis","hlthsat","disablty","physill","cancer1")
have <- intersect(want, names(gss_all)); cat("missing:", setdiff(want, have), "\n"); cat(dim(gss_all), "\n")
g <- as.data.frame(gss_all[gss_all$year >= 1998, have]); rm(gss_all); invisible(gc())
lab <- lapply(g, function(x) list(label = attr(x, "label"), labels = attr(x, "labels")))
saveRDS(list(data = as.data.frame(lapply(g, function(x) as.vector(unclass(x)))), labels = lab), "/home/claude/work/v16/data/gss_1998_2024.rds")
print(table(g$year, !is.na(g$rank)))
