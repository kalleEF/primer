## Misunderstandings

- **The index measures the wealth of the people.** Ask: "Which share of the residents in the most deprived fifth in England is income deprived?" It is 47.9 per cent {C26}. What helps: the figure with the five bars and the answer below it.
- **Rank 500 is twice as deprived as rank 1,000.** Ask for the distance between the winner of a race and the runner-up. Ranks do not contain it {C20}.
- **A falling score means that life has become easier.** Ask what 0 and 1 stand for in both years. What helps: experiment 3, where unemployment is halved everywhere and no score moves {C22}.
- **Equal weights are neutral.** Ask how much money counts if three of five indicators describe money {C37}.
- **Weights from the data are objective.** Ask what the component looks for. It gives large weights to indicators that move together, and it does not know what matters to people {C10}. It does not repair double counting either. With weights from the 400 districts of 2022, 122 would change their fifth, and missing training would get a negative weight, because the raw values are low in the east.
- **Do the indicators of an index have to move together?** An open question. Allik and colleagues use it as a check: the correlation of the indicators with each other and with the whole index should be strong, though not perfect, and no cut-off exists (S2, section Validation and sensitivity analysis). The other view is the package's own: an index of deprivation can be a collection of aspects of life that need not go together. Ask what is lost if an aspect that correlates with no other drops out, and what the index then stands for.
- **A correlation of 0.98 means that both indices agree about every district.** Ask how many of 400 districts change their fifth in the practice (84).
- **A fifth of the areas is a fifth of the people.** Ask: "Munich and the smallest German district both count as one district. What follows for the number of people in a fifth?" In Germany, the least deprived fifth holds 24 per cent of the population and the most deprived 16 {C66}.
- **Correcting for the index removes social differences.** Ask: "Two people live in the same district, one with a low and one with a high income. Which value does your model give them?" Both get the same one, so the difference between them stays in the result.
- **More smokers in deprived districts mean that poor people smoke more.** Go back to the table with the districts A and B and ask: "Who are the 20 smokers in district B?" They can be people with a low income or the others, and data on districts cannot tell {C28}.
- **Fifths make England and Germany comparable.** Ask: "What would happen to the gap in England if its areas were as large as German districts?" The outer fifths would become more alike, and the gap smaller {C24 C29}.
- **Results for areas are worthless.** Ask: "Who decides about places, and which number would they need?" Examples are the team that plans support for older people, and the goal of equivalent living conditions that the authors of study A name {C49}.

## Other explanations

- **The school report.** Three subjects are averaged. Whether mathematics counts twice is a decision of the school. A good mark in sport can hide a bad one in reading: this is compensation. The English index lets the bad marks stand out {C13}.
- **The photograph with the tallest child.** Heights are given relative to the shortest and the tallest child in each photograph. If the tallest child stays at home, all others seem taller, although nobody has grown.
- **The thermometer in the city.** One thermometer per city says something about the city and little about a shady courtyard. This stands for the size of the areas and for the postcodes in Munich {C39 C64}.
- **GISD or GIMD?** For the GISD: social position only, a score for every year, open data, a public recipe {C15 C16 C50}. For the GIMD: it covers further burdens of a place, such as security, environment and public revenue {C17}. Studies use its editions for 2010 and 2015, and the data come from the authors {C67}. The authors of the GISD see its strength in explaining health, and that of wider indices in showing the need for care {C68}. Neither contains a health domain. Ask first what the number stands for in the study.
- **Which scale?** Z-scores give extreme values more influence, 0 to 1 lets the lowest and the highest value set the scale, and ranks lose the distances {C6 C7 C8}. Ask what the reader needs: distances, fixed ends or only the order.
- **Both sides on the health domain.** For removing it: the reasoning is clean {C31}, Mohammed and colleagues advise it {C32}, and the documents of the English and the Welsh index describe how to do it {C77 C69}. Against: the full index is comparable with other studies, and Bradford and colleagues found almost the same results without the domain {C33}. In between: Adams and White saw hardly any change in England and still prefer to leave the domain out {C85}. In Wales, the odds ratio changed from 1.93 to 1.88 {C76}. Mohammed and colleagues consider this relevant. If you call it small, say that this is your reading.

## Toy example

The state contains the unemployment of the five districts in per cent (`port`, `city`, `rural`, `town`, `suburb`) and `times`, the weight of unemployment. The values are the five scores and `reach`, the share of all unemployed people in the district with the highest score. Certificates and incomes stay fixed.

1. Another weight: with the weight 4, the big city (0.533) passes the rural district (0.467).
2. A new extreme: unemployment of 22 per cent in the port city lowers the score of the big city from 0.467 to 0.367, although nothing has changed there. Step 6 of the script compares the three scales.
3. Better everywhere: half the unemployment in all districts leaves all scores as they are.
4. Places and people: the port city holds 19.4 per cent of all unemployed people, the big city 58.

If the learner is stuck with the second task under "Your turn", ask what happens to the distances if every district loses one point. For the third, two ways work: 24 per cent in the big city with unemployment counted four times, or 71 per cent in the port city with equal weights.

## Real-world example

- **What the learner calculates.** 0.73 − 0.29 = 0.44, times 7.2 years gives 3.2, compared with 3.5 in study B. The rest comes from different releases and years, and from a gradient that is not exactly a line.
- **Study A resembles the slope index of inequality.** The [slope index](primer:slope-and-relative-index-of-inequality) uses ranks from 0 to 1 in place of scores, also rising towards the disadvantaged. The [concentration index](primer:concentration-index) ranks in the other direction. Name both primers.
- **The trend.** The score cannot separate two developments: one unit stands for larger differences than before, or the same difference matters more. The practice looks at unemployment.
- **What is contested.** Whether 7.2 or 3.5 years should stand in a headline on districts. Both are right for their distance {C41 C44}.

## Quiz

Discuss a question only after it has been answered.

- **Asthma and poor families.** Often the criticism is right and the new sentence still speaks of poor families. Ask which word in the sentence nobody has measured.
- **Stroke and social position.** Often the job of the index is missing, or the reason holds for both German indices. Ask whether the study is about places or about people, and what the GIMD contains that the GISD does not. A choice of the district level is fine if a reason is given, for example that six of nine indicators exist for districts only {C65}. One in four people would then move to another of the published fifths {C82}.
- **Money for schools.** Often only "the data are too coarse" is named. Ask what happens to a school with many poor children in a district with little deprivation.
- **Equal weights and objectivity.** Often the consequence is missing. Ask for an example with seven indicators about money.

## R practice

The objects follow each other: `districts`, `aligned`, `long`, `domains`, `index`, `work`, and in the step on the gap `infections`, `design`, `outer` and `in_spring`.

- **The first zero is lost.** Without `colClasses`, the code 01001 becomes 1001, and merging with other tables fails for nine of the 16 states.
- **All fifths are turned round.** A minus sign in `frank()` makes the least deprived districts the fifth 5.
- **The number of changes is 0 or above 300.** Ask which column stands inside `frank()`, and in which direction the ranks run.
- **The share is above 1.** The factor 100 was used for the share as well.
- **An interval without a sample.** All districts are in the data. Ask what would happen to the gap if some districts had other values. The interval treats the 80 districts of a fifth as a draw from many similar ones and shows how much the gap depends on single districts.
- **Fewer infections in deprived districts.** Ask who appears in the data: people with a positive test that was reported. In the first waves, infections stayed undetected more often among people with less education {C89}. If this held in spring 2022, the gap in all infections can be smaller.
- **The gap in winter is "not significant", so nothing changed.** Ask for the interval of the change itself: −43 to −21.
- **The last task stays empty.** It has no template on purpose. Let the learner say the plan in their own words, then find the line above that each step changes. Only one line changes in the first step: the z-score becomes a rank.
- **The gradient in the step for own data looks convincing.** The outcome as delivered is unemployment, a part of the index.
- **Own data.** You receive neither code nor output of this step. Ask for the text of an error message, never for rows of data. If the table covers one federal state, ask first how many districts stand in the outer fifths. With fewer than ten, the script gives the line only, because an interval from few districts is too narrow on average. This also holds for the line if a heavy district stands near one end of the score, such as Munich in Bavaria or Dresden in Saxony. Then run it again without this district. Report both: the first describes all districts, but its interval is too narrow, the second the others. The line covers the scores in the table, so its number cannot stand beside the 7.2 years of study A. Usual errors: codes of municipalities with the scores of districts ("No code fits"), fewer than three districts, a decimal comma (numbers become NA), or another separator.

`unexpected input` usually means that a blank is still open, `object ... not found` that an earlier line has not run or a name is misspelt.

## Limits

- The package recommends no index and no scale. It gives points to decide by, and the arguments on each side.
- The practice simplifies the GISD. It uses equal weights within the domains and leaves out the adjustment for eastern Germany, which second_route.R adds.
