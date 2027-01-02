## Misunderstandings

- **"An intraclass correlation of 2 per cent means that schools do not matter."** It says that schools hardly differ. What all schools do alike does not show up in it. Ask what a trial would have to look like.
- **"Shrinkage is cheating with the data."** Let the learner guess the average of a second sample of four people from the same place. Nearly everybody pulls it towards the middle.
- **"The model says that our small place is fine."** It says that few people are too few to tell. Low information and good health look alike in a single number. Ask what the estimate would be with no patients at all.
- **"With a multilevel model, all standard errors become larger."** Those of characteristics of places do. Those of characteristics that vary within places hardly change and may become smaller. Ask with whom a woman is compared in the model: with men of her own town, or of other towns?
- **"Random effects control for the place."** They let the levels vary, and treat them as unrelated to the exposure. The task `regions` shows what this can miss. Ask what the coefficient of smoking would pick up if poorer towns had more smokers.
- **"The intraclass correlation is an effect of the place."** It also contains who lives there, and in surveys perhaps the interviewer. Ask what would happen to the number if the residents of two streets changed places.
- **"More people solve everything."** For a characteristic of places, more people per place soon add little. The number of places counts. Ask how much 1,000 further pupils of one school tell about the effect of its canteen.

## Other explanations

- **A choir and soloists.** Ten singers of one choir sing nearly the same tune. To know how people sing in general, ten soloists from ten towns tell more than one choir with ten voices.
- **A new restaurant with one review.** Five stars from one guest are worth less than 4.6 stars from 800. Most people shrink such averages without knowing the word.
- **The rookie of the season.** A player who scores in the first three games will hardly score in every game. A good guess lies between the start and the average of all players. How close it lies to the start depends on how much players differ.

## Toy example

The state holds three values. `people` is the number of people asked in town A, `mean` their observed average, `between` the standard deviation of the true levels of the towns. Fixed: overall average 50, standard deviation within towns 20, town B with 150 people and an average of 62.

Experiments: 1. Ask more people: 8 to 32 people, the estimate of A goes from 63.5 to 70.1 and the weight from 56 to 84 per cent. 2. Towns that are more alike: `between` from 8 to 4, A falls from 63.5 to 55.8, B from 61.5 to 60.3, so B stands first. 3. A small number: `between` from 0 to 4, the intraclass correlation goes from 0 to 3.8 per cent, and 1,000 people are worth 520.

Challenges, with a solution each: average 74, `between` 1 (A at 50.5). 400 people, average 61, `between` 2 (A 58.8, B 57.2). `between` 17 (1,000 people are worth 90).

The third experiment compares towns, so the rings and dots play no role in it. If a learner looks there for the answer, point to the last row of the table.

## Real-world example

The strength of the study is the repeated ranking. A learner may ask why the observed agreement is lower than the weight of about 0.4. Go through the reasons: true differences may have changed, the children are others each year, and the calculation uses the average number of pupils per school.

The sentence on "5 per cent of the schools" is a good exercise in reading. Kappa compares the agreement with the one expected from chance. With five equal groups, chance alone keeps a school in the same fifth in one of five cases from one year to the next.

The calculation of 16 to 47 per cent is by the author of the primer {C14}.

## Quiz

- **Q2:** the most common slip is to divide standard deviations. Let the learner check whether 3 and 9 add up to the whole.
- **Q3:** three steps: chance, weight, distance. 42 means that the 6 patients were forgotten.
- **Q5:** the full answer needs both halves: why the pull is right on average, and why it is no all-clear for this town.
- **Q6:** 403 means 41 in place of 40. The point is the size of the loss, two thirds with a correlation of 0.05.
- **Q8:** both numbers of the study are right. The conclusion mixes up "can be told from zero" and "matters for people".
- **Q9:** ask whether the number of doctors differs among two people of the same region.

## R practice

- **By hand:** variance within 6.62, of the observed averages 1.36, chance 0.89, between 0.47, share 6.6 per cent.
- **Model:** between 0.530, within 6.607, intraclass correlation 7.4 per cent (6.5 to 8.4).
- **Shrink:** place 1699 with 6 people from 7.7 to 3.4. Place 2163 with 10 people from the sixth to the second position. 312 places without complaints go to 0.7 to 1.3.
- **Village:** −0.19 (standard error 0.044) in the ordinary model, −0.18 (0.055) in the multilevel one.
- **exercise:** 0.0227 between, 9.7 per cent.
- **second-survey:** 84 places, 6.2 in the first survey, guess 2.6, second survey 2.1. The guess is still too high, because the model takes the variance within places as 6.6 everywhere. Among the places at the top of the first survey, it is about 29. Choosing the highest averages is no reason: in data made from the model itself, guess and second survey agree. Squared errors over all places: 3.57 raw, 2.06 model, 2.17 overall average.
- **worth:** design effect 1.70, 12,124 people, ratio 1.33.
- **regions:** the variance falls by 41 per cent, village −0.01 (−0.12 to 0.09). Extremadura: 55 per cent in villages, 0.6 points. Murcia: 4 per cent, 2.5 points.
- **Own data:** the script stops with fewer than ten groups, if every group has one row, if a characteristic has one value only, or if one in `my_places` differs within a group. It prints how many rows have all answers, and an interval for the intraclass correlation.

## Limits

The primer covers a random intercept for outcomes on a scale. Random slopes, logistic models and weights are only named. It does not say what a place does to health: a share of variation is no effect. The cities, clinics and towns in the text, the toy example and the quiz are invented.
