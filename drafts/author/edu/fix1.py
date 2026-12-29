import sys, re; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/measuring-education/"; P = "/home/claude/work/v16/p/edu/"
m = open("/home/claude/work/v16/p/mso/build.py").read(); line = [l for l in m.split("\n") if l.startswith('p.source("S1", "handbook"')][0]
line = line.replace('p.source("S1", "handbook", True,', 'p.source("S4", "handbook", False,'); line = re.sub(r'used_for="[^"]*"', 'used_for="Education as a measure of social position: strengths and weaknesses."', line)
t = open(P + "build.py").read(); old = [l for l in t.split("\n") if l.startswith('p.source("S4", "handbook"')][0]; t = t.replace(old, line); open(P + "build.py", "w").write(t); print(line[-330:])
edit(D + "explainer.md", [
 ("In 2012, Jay Olshansky and colleagues wrote that the least educated white people in the United States were losing years of life.", "Jay Olshansky and colleagues (2012) wrote that the least educated white people in the United States were losing years of life."),
 ("[In 1990, women without a diploma had been the lowest 55 per cent of their generations. In 2008, they were the lowest 37 per cent.]{C2} The team then compared the lowest quarter of each birth year in both years.", "[Among the white women who died around 1990, those without a diploma had been the lowest 55 per cent of their generations. Around 2008, they were the lowest 37 per cent.]{C2} The team then compared the lowest quarter of each birth cohort in both years."),
 ("You will turn answers on school and training into categories, and learn what years of school assume in comparison.", "You will turn answers on school and training into categories, and see what a count of school years assumes."),
 ("[Somebody who repeats a class gets a year more without having learned more.]{C10}", "[If somebody repeats a class, this year counts like every other one.]{C10}"),
 ("Why the birth cohort, and not everybody in the survey? In a survey of all adults, \"no certificate\" mostly means \"old\". Older people have fewer certificates and more illness for reasons of their own.", "Why the birth cohort, and not everybody in the survey? In a survey of all adults, many people without a certificate are simply older. Older people have fewer certificates, and they are ill more often for reasons of their own."),
 ("With ranks, two years can be compared on the same footing. Bound and colleagues therefore recommend them. Other researchers warn against too much trust, for three reasons.",
  "With ranks, two years can be compared on the same footing. [Bound and colleagues recommend them, because the group without a diploma is another and more vulnerable part of the population each year.]{C26} Inequality does not vanish by this. [Arun Hendi and colleagues (2021) compared fifths of education in place of certificates. Between the 1980s and the 2000s, the difference in life expectancy between the top and the bottom fifth of white Americans grew by about three years.]{C25} Ranks also have limits, and three of them deserve a thought."),
 ("- **A certificate also has a value of its own.** Reading, calculating and knowledge about the body may help whatever the others have. If everybody learns more, nobody's rank changes. A ranking cannot show such progress. Look at the average of the whole population beside it.", "- **A certificate may also have a value of its own.** Reading, calculating and knowledge about the body can be useful whatever the others have learned. If everybody learns more, nobody's rank changes, so a ranking cannot show such progress. Look at the average of the whole population beside it."),
 ("Three practical decisions remain before the analysis.", "Whichever form you choose, three practical decisions remain before the analysis."),
])
open(D + "tutor.md", "w").write('''## Misunderstandings

- **"Poor health rose in every group, so the country became less healthy."** Let the learner calculate the last row of the first table: 25.0 in both years.
- **"Those who move up drag the high group down, so somebody loses."** Nobody loses. The average of a group changes because other people are in it.
- **"With ranks, inequality disappears."** Go back to Hendi and colleagues: with fifths of education, the difference still grew by about three years {C25}.
- **"A rank is the better measure in every case."** Ask what a rank says about a country in which everybody learns more {C11}.
- **"Years are more exact than certificates."** They are finer, and they assume equal steps {C10}. Let the learner look at the third task of the practice.
- **"The gap from the bottom to the top is too large, because nobody stands at 0 or 1."** It describes the whole row, as if the line went on to both ends. This is an estimate, and it can be compared between years.
- **"ISCED makes countries comparable."** It makes certificates comparable. The groups still have different sizes {C7}.

## Other explanations

- **Three trains.** Passengers are sorted into three carriages by height. If the border between the first two moves, the average height in both carriages changes, and nobody has grown.
- **A race.** The time of a runner is the certificate, the place is the rank. If everybody runs faster, the times improve and the places stay.
- **From the figure.** The gap between certificates is the difference between two bars. The other number is the difference between the two ends of the line. Bars change if their borders move. The line does not.
- **With the size of the middle group.** On a straight line, the outer bars lie a half plus half of the middle group apart. With 50 per cent in the middle, this is 0.75 of the row.

## Toy example

The state holds the per cent with low and high education (`low`, `high`), the per cent in poor health at both ends of the row (`bottom`, `top`), the points that each level takes away (`gain`), and `two` for two groups in place of three.

Experiments: 1. Low 40 to 10 and high 10 to 40: both outer groups look 4.5 points less healthy, and the gap stays at 22.5. 2. School helps by 6 points per level: the country goes from 31.4 to 28.4, the low group from 42.5 to 47.0, bottom to top from 45.1 to 45.9. 3. Two groups: the gap falls from 21 to 15, bottom to top stays at 30.

Challenges, with a solution each: 10 per cent in both outer groups (gap 27). Gain 10, low 10, high 40 (country 22, low group 48.5). Bottom 60, low 50, high 45 (bottom to top 40, gap 21).

If the learner asks why the number from the bottom to the top changes a little in the second experiment: with a gain from school, the averages of the groups no longer lie on one straight line.

## Real-world example

The composite index is the average distance to the highest group. Let the learner say why it falls if more people belong to the highest group. In 2011, the shares without the unknown answers are 40.1, 30.1 and 29.8 per cent.

The common error is to ask which of the two numbers is right. Both are. The gap looks at two groups, the index at everybody.

The article mentions a Danish study in which inequality still grew with relative classes of education. If the learner thinks that the Belgian trend is an artefact, say that this is open {C11}.

## Quiz

- **Q3 and Q13:** the place is the middle of a range. If 0.58 or 0.70 comes out, the learner stopped at a border.
- **Q4:** 14 points belong to 0.70 of the row. Ask for the whole row.
- **Q6:** a good answer names the smaller group and leaves the campaign open. "The rise is an illusion" goes too far.
- **Q7:** many name only people with too low a group. Ask for somebody with the Abitur who never finished anything after it.
- **Q8:** let the learner write down the middles: 0.05 and 0.95 against 0.20 and 0.80.
- **Q12:** the average of the group lies at 0.15, because the line is straight.

## R practice

- **women:** certificates 6.5 and 19.1 points, bottom to top 12.1 and 20.3. The limits of the change are about 0 and 17 and differ with every seed. If the join returns too few rows, `allow.cartesian = TRUE` or the table `women` is missing.
- **lowest-fifth:** 0.083 from primary and 0.117 from vocational education give 49.8 per cent.
- **years:** −3.44 points per year. The misfit is +5.0, +0.8, −4.6 and +2.4 points. If the numbers do not fit, seven men without a value in `school` may still be in the table.
- **The objects:** `poland` (22,932 rows), `sizes`, `men`, `by_level`, `one` (four rows), `places` (48 rows), the function `changes_of()`, `ids`, `new_sample()`, `draws`.
- **Own data:** the levels have to stand in `my_levels` in their order. If a level is empty in one cohort, the script still runs, because it only uses the levels that occur.

## Limits

The primer treats education as a measure of social position. It does not ask what schools do for health, nor how skills are tested. For intervals in surveys with strata and clusters, the primer on the [slope and relative index of inequality](primer:slope-and-relative-index-of-inequality) goes further. The country of the first table is invented.
''')
