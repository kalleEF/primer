suppressMessages(library(data.table)); d <- as.data.table(readRDS("/home/claude/work/v16/data/diagnoza_people.rds"))
print(attributes(d$hp106_01)$labels); print(table(d$hp106_01, useNA="ifany"))
pick <- function(y, smoke, sport=NULL) { x <- d[, .(year=y, sex=fcase(plec_all==1,"male",plec_all==2,"female"), age=as.numeric(d[[paste0("wiek",y)]]), edu=as.numeric(d[[paste0("eduk4_",y)]]), place=as.numeric(klasa_miejscowosci), s=as.numeric(d[[smoke]]), w=as.numeric(d[[paste0("waga_",y,"_ind")]]), sp=if (is.null(sport)) NA_real_ else as.numeric(d[[sport]]))]; x[!is.na(w) & w>0 & age %between% c(25,64)] }
x <- rbind(pick(2000L,"ap83_1"), pick(2015L,"hp43","hp106_01"))
print(x[, .(.N, noedu=sum(is.na(edu)), nosmoke=sum(!s %in% 1:2), nosport=sum(is.na(sp)), nosex=sum(is.na(sex))), by=year])
x <- x[!is.na(edu) & s %in% 1:2 & !is.na(sex)]
x[, education := c("primary","vocational","secondary","tertiary")[edu]][, smokes := as.integer(s==1)]
x[, place := fcase(place %in% 1:2,"large city", place %in% 3:5,"town", place==6,"village")]
x[, no_sport := fcase(sp==1,1L, sp %in% c(2,0),0L)]
out <- x[, .(year, sex, age, education, place, smokes, weight=round(w,3))]; setorder(out, year, sex, age, education, place, weight)
fwrite(out, "/home/claude/work/v16/draft/kitagawa-decomposition/practice/data/poland.csv"); print(out[, .N, by=year]); print(file.size("/home/claude/work/v16/draft/kitagawa-decomposition/practice/data/poland.csv"))
k <- function(z, y, g, a, b) { t <- z[!is.na(get(y)), .(p=sum(weight), r=sum(weight*get(y))/sum(weight)), keyby=c(g,"education")]; t[, share:=p/sum(p), by=g]; A <- t[get(g)==a]; B <- t[get(g)==b]; print(cbind(A[,.(education, sA=share, rA=r)], B[,.(sB=share, rB=r)])); 100*c(A=sum(A$share*A$r), B=sum(B$share*B$r), diff=sum(B$share*B$r)-sum(A$share*A$r), comp=sum((B$share-A$share)*(A$r+B$r)/2), rate=sum((B$r-A$r)*(A$share+B$share)/2), compA=sum((B$share-A$share)*A$r), compB=sum((B$share-A$share)*B$r)) }
print(k(out,"smokes","year",2000,2015)); print(k(out[sex=="female"],"smokes","year",2000,2015)); print(k(out[sex=="male"],"smokes","year",2000,2015))
print(k(out[year==2015],"smokes","place","large city","village"))
