## Three carpenters {#question}

Anna, Ben and Carla have learned the same trade. In a survey, all three say "carpenter" and get the same code for their job.

| | What they do |
| :-- | :-- |
| Anna | is employed in a workshop and builds roofs |
| Ben | is employed in the same workshop and leads a team of eight carpenters |
| Carla | has a workshop of her own with twelve employees |

:::check
A study sorts people into occupational classes. How many different classes do the three get? Make a guess before you open the answer.
+++
Three. In the European classification, Anna stands with the skilled workers (class 8), Ben with the supervisors (class 6), and Carla in the same class as managers and doctors (class 1). They share the job and differ in their position at work. This primer shows what a class measures, what you need to know about a person to find it, and whom it easily forgets.
:::

## Why sort jobs into classes? {#motivation}

Work fills a large part of adult life, and it is one of the first things that strangers ask each other about. So research on health inequalities looks at work as well: are people in some jobs ill more often, do they die earlier, and by how much? But a survey collects hundreds of different jobs. They have to be sorted into a few groups, and these groups should mean the same in Finland and in Spain.

Ivonne Toch-Marquardt and colleagues (2014) tried this for men aged 30 to 59 in 14 European populations. [Professionals and managers had the lowest mortality nearly everywhere. Compared with them, the mortality of unskilled manual workers was 1.72 times as high in Tuscany (95 per cent interval 1.35 to 2.20) and 3.47 times as high in Denmark (3.25 to 3.70).]{C1} On the way to these numbers, the team had to solve three problems. The jobs had to be sorted by the same rules in all places. [Women had to be left out, because in most countries the job was unknown for more than 30 per cent of them. And men without work had no class in most of the data. They were between 9 per cent of the men in Austria and 29 per cent in Lithuania.]{C2}

From these problems follow the questions of this primer. What makes a class? What do you have to know about a person? And who is missing in the end? At the end, you can derive the classes in a survey of your own from the job codes, with a few lines of R. The next primer, which puts [occupations on a scale](primer:occupational-status-and-prestige), needs the same codes.

## What a class measures {#idea}

:::skip
Skip this section if you can explain the difference between a service relationship and a labour contract, and name the nine classes of ESeC and how they are joined to three.
:::

Anna, Ben and Carla share a job and stand in three classes. So a class describes something else: the terms on which somebody earns a living. [The first step separates four positions: employers, self-employed people without staff, employees, and people who are shut out of the labour market.]{C3} Most people are employees, so this group has to be divided further. The classification looks at the relation to the employer:

- **Service relationship.** [Employees offer a service, and the employer pays a salary and adds advantages for later: rises, security and the chance of a career. This fits work that is hard to monitor and that needs knowledge of the firm, such as the work of managers and professionals.]{C4}
- **Labour contract.** [Employees sell portions of their work, and are paid for what they have made or for the hours. The contract is easily ended and promises nothing for later.]{C4}
- **Mixed forms** [have something of both. They are typical of office clerks and of people who supervise others.]{C4}

[The classes describe employment relations. They do not measure how much skill a job needs.]{C5}

The European Socio-economic Classification (ESeC) turns this idea into [nine classes, which can be joined to three:]{C6}

| Class | Who belongs to it | Three classes |
| :-- | :-- | :-- |
| 1 | employers with 10 or more employees, higher managers and professionals | salariat |
| 2 | lower managers and professionals, higher technicians | salariat |
| 3 | intermediate employees, such as office clerks | intermediate |
| 4 | small employers and self-employed people outside agriculture | intermediate |
| 5 | small employers and self-employed people in agriculture | intermediate |
| 6 | supervisors and technicians of lower grade | intermediate |
| 7 | employees in sales and services | working class |
| 8 | skilled workers | working class |
| 9 | semi-skilled and unskilled workers | working class |

"Salariat" is the technical word for the classes with a service relationship. This primer says "managers and professionals". The working class is called "workers", and this includes people in sales and services. The words skilled and unskilled in classes 8 and 9 are traditional names. The contract decides who belongs there.

Class 1 joins two positions. Carla owns a firm with twelve employees, and a doctor in a hospital is employed. The makers have decided to join them. Only small employers have classes of their own (4 and 5).

:::check
Name one advantage of the service relationship that a survey on this month's pay would miss. Why could it be important for health?
+++
Security, regular rises or the chance of a career. Two people can earn the same this month, and one can plan for years while the other may lose the job next week. Whether such prospects protect health is a question for studies. The class only makes the difference visible.
:::

## From a job to a class {#pieces}

:::skip
Skip this section if you can look up the class of a cleaner with a business of her own in a key, and say which piece of information can be left out most easily.
:::

How does a person get into one of these classes? [ESeC needs four pieces of information: the occupation, the employment status (employed, or with a business of one's own), the number of employees in the firm, and whether somebody supervises others.]{C7}

The occupation comes first. It is written down as a code of the International Standard Classification of Occupations, ISCO. [Its first digit stands for one of ten major groups, from managers (1) to elementary occupations (9), with the armed forces as 0.]{C8} Each further digit is more exact. Three digits are enough here: code 711 holds carpenters, bricklayers and others who build houses.

A key then gives the class for each code and position. [These are six of its 179 rows:]{C9}

| Code and occupation | Employee | Supervisor | Own business, up to 9 employees | Own business, 10 employees or more |
| :-- | :-: | :-: | :-: | :-: |
| 221 Medical doctors | 1 | 1 | 1 | 1 |
| 411 Office clerks | 3 | 2 | 4 | 1 |
| 522 Shop salespersons | 7 | 6 | 4 | 1 |
| 613 Farmers with crops and animals | 8 | 6 | 5 | 1 |
| 711 Carpenters, bricklayers | 8 | 6 | 4 | 1 |
| 911 Cleaners | 9 | 6 | 4 | 1 |

![One job code and four classes. From the box "carpenter, code 711", four arrows lead to the right. An employee gets class 8, skilled workers. An employee who supervises others gets class 6, supervisors. Somebody with a business of their own and up to 9 employees gets class 4, small employers and self-employed. Somebody with 10 or more employees gets class 1, together with managers and professionals.](figures/key.svg)

The figure follows the row of the carpenters. Each arrow is a position. The colour shows the version with three classes: dark for the working class, medium for the intermediate classes, light for managers and professionals. Doctors are the other extreme. They stand in class 1 in every position.

Surveys do not always ask for all four pieces. How much does this change? [The makers of ESeC compared shorter versions with the complete one, in data with the older codes of ISCO-88. Without the size of the firm, 99 per cent of the people kept their class, and without the question on supervision 88 per cent. With the occupation alone, it was 80 per cent.]{C10} [In this last case, everybody gets the class of the most common position in the occupation.]{C36} [Statistical offices in Europe later built another scheme for the statistics of the European Union, the European Socio-economic Groups (ESeG). It leaves out supervision and the size of the firm on purpose, because supervision had been hard to measure.]{C11}

Classifications of occupations have versions, and a key fits only one of them. [ISCO-88 was followed by ISCO-08, which is being revised at present. The new version is to be discussed in 2028 and ready for the censuses around 2030.]{C12} So a report names the version of the code, the scheme and the source of the key.

:::check
A woman sells clothes in a shop and leads five colleagues (code 522). A man cleans offices on his own account and has no employees (911). Which classes do they get with the full key? And if a study knows the code alone and treats everybody as an employee?
+++
With the full key, she gets class 6 and he gets class 4. From the code alone, they get 7 and 9. Both leave the intermediate classes and land in the working class of the version with three classes.
:::

## Whose job counts? {#who}

:::skip
Skip this section if you can calculate the share in poor health among people at work from the numbers of those who have left. You should also know what age has to do with it.
:::

So far, everybody had a job. Many adults have none: they are retired, unemployed, at home with children, or too ill to work. A study that asks for the current job leaves them out. An example with invented numbers shows what this does to a comparison. It takes 100 managers and professionals and 100 workers, and counts everybody by the last job:

| | Managers, professionals | Workers |
| :-- | --: | --: |
| In poor health | 10 | 25 |
| of them still at work | 8 | 10 |
| In good health, all at work | 90 | 75 |
| **Poor health among all** | **10%** | **25%** |
| **Poor health among people at work** | 8 of 98: **8%** | 10 of 85: **12%** |

Among all people, the gap is 15 percentage points. Among those at work, it is not even 4 (11.8 − 8.2 = 3.6). Most of the ill workers have left their jobs, and with them they have left the statistics.

Real data show the same pattern. Jolinda Schram and colleagues (2019) looked at people aged 30 to 59 in 26 European countries, by education. [Among men with a high level of education, those with a chronic illness were in paid work 5 to 13 percentage points less often than the others, depending on the region of Europe. With a low level, the difference was 21 to 35 points.]{C13} [Toch-Marquardt and colleagues say it plainly: men without work have a higher mortality than men with work from the same class, and more of them had a manual job. If they are left out, the inequality looks too small.]{C14}

One more check is needed. If people without work are older than the others, a part of the change is age, because illness is more frequent in old age. So compare both ways of counting among people of the same age and sex, or [standardise for age](primer:age-standardisation). In the practice, you will see how much remains.

The remedy is a question on the last job. [In ESeC, most people without work get the class of the last job that was their main one, also retired people. Full-time students stay outside. People who have never worked, and people who have been unemployed for six months or more, can form a class of their own.]{C15}

A household raises the same question. Does everybody count with their own job, or do all share the class of one person? [ESeC offers a class for the household, which follows from the job of one reference person.]{C16} A report has to state which way it took, and how many people remained without a class.

:::check
A health report counts people by their current job. Three years ago, the steel works of the region closed. Since then, the gap in back pain between manual workers and others has fallen from 12 to 6 points. What do you want to see before you call this good news?
+++
The same gap with people without work, counted by their last job, in both years. After the closure, workers with a bad back may have found no new job, while the others did. Then the gap among people at work shrinks, although nobody's back is better.
:::

## The numbers are no scale {#order}

:::skip
Skip this section if you can say why "per class lower" is a doubtful sentence.
:::

Now everybody has a class, and the classes carry numbers from 1 to 9. It is tempting to calculate with them. [Their makers warn against this. The classes are not ordered throughout by one principle, because employment relations differ in kind.]{C17} Is a carpenter with a business of his own above or below a clerk in a large firm? He has no boss, and he has no employer who pays him when he is ill.

[The British statistical office says the same of its classification, the NS-SEC. Only the version with three classes may be read as a kind of hierarchy, and even there the office recommends methods for groups without an order.]{C18}

Health does not always follow the numbers either. Hirokazu Tanaka and colleagues (2019) compared men aged 35 to 64 in Japan, South Korea and eight countries of Europe. [In all eight countries of Europe, manual workers had a higher mortality than managers and professionals, 1.6 to 2.6 times as high in the latest years. But in Denmark, self-employed men had 0.71 times and farmers 3.25 times the mortality of managers and professionals. In Japan and South Korea, the order had turned round by 2015: the mortality of manual workers was 0.93 times that of managers and professionals in Japan, and 0.63 times in South Korea.]{C19}

What follows for an analysis?

- **Compare with one class.** Name it, for example class 1, and give the difference or ratio for every other class.
- **Leave the numbers out of the model.** Classes enter a regression as categories, so each class gets a coefficient of its own, its difference from the named class. A single coefficient "per class" would treat the step from 4 to 5 like the step from 1 to 2.
- **Choose a fitting summary.** The [slope index of inequality](primer:slope-and-relative-index-of-inequality), one number for the whole way from the bottom to the top, needs groups with an order. It fits a version without self-employed people and farmers at best.

:::pitfall Farmers and the self-employed in the middle
In the version with three classes, farmers and people with a small business stand in the middle. Their health need not be in the middle. [In the 14 populations from the opening, they stood close to managers and professionals in France (235 and 217 deaths per 100,000 men a year) and far from them in Lithuania (648 and 317).]{C25} If they are joined with office clerks, the "intermediate" class means something different in each country. Show them separately if your sample is large enough.
:::

:::check
A colleague fits a regression with the class number (1 to 9) as one variable and reports: "Per class lower, poor health rises by 1.2 points." Give two reasons against this sentence, and a better way.
+++
First, the classes have no common order: class 5 is no step below class 4. Second, a single coefficient claims that all steps are equal. A better way enters the class as a category, with class 1 as the reference, and shows eight differences with their intervals.
:::

## Which classification? {#schemes}

:::skip
Skip this section if you know what sets EGP, ESeC, NS-SEC and ESeG apart.
:::

This primer follows ESeC. In articles you will meet three other names as well. The first three of the table share the idea of the employment relation. [ESeG groups people by occupation and employment status alone.]{C11}

| Scheme | Made for | Needed besides the occupation | Good to know |
| :-- | :-- | :-- | :-- |
| EGP, after Erikson, Goldthorpe and Portocarero | [comparisons between countries]{C20} | [employment status, number of employees or people led]{C37} | [five classes of it in the real-world example]{C20} |
| ESeC | [comparisons in Europe]{C7} | [employment status, size of the firm, supervision]{C7} | nine classes, three in short |
| NS-SEC | [the United Kingdom, since 2001]{C21} | [employment status with managers and supervisors, size of the firm]{C21} | uses the British code of occupations |
| ESeG | [statistics of the European Union]{C11} | [employment status]{C11} | [retired people and others without work have groups of their own]{C22} |

The last cell deserves a second look. In ESeG, groups 1 to 7 hold people at work and unemployed people with a last job. Retired people and others without work stand in groups 8 and 9.

For data of your own, look for the job code first. With an ISCO code and the employment status, you can use the key of ESeC. Whether a class is the right measure for your question at all, or rather education or income, is the topic of the [overview](primer:measures-of-social-position#choice).

:::check
A study compares illness between groups 1 to 7 of ESeG in two countries. In the first one, most people retire at 60, in the second one at 67. What do you have to bear in mind?
+++
Retired people stand in group 8. In the first country, many people between 60 and 67 are therefore missing from groups 1 to 7, and those who have retired early are probably ill more often. So the two comparisons count different people. Compare people below 60, or classify retired people by the job that they have left.
:::

## In short {#summary}

| | |
| :-- | :-- |
| A class describes | the terms on which somebody earns a living |
| Needed | occupation code, employment status, size of the firm, supervision |
| People without work | class of the last main job, or a group of their own; always say how many are missing |
| Order | none throughout; compare with one named class |
| In the report | scheme, version of the code, source of the key, reference class |

A sentence for a report, with invented numbers: "We used the European Socio-economic Classification (three-digit ISCO-08, employment status, size of the firm and supervision). People without work were classified by their last job; for 7 per cent, no job was known. At the same age and sex, poor health was 9 points more frequent among workers (classes 7 to 9) than among managers and professionals (1 and 2; 95 per cent interval 6 to 12)."
