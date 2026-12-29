## Misunderstandings

- **"The standardised rate is the true rate."** Ask who could count it. The crude rate counts what happened. The standardised one says what would happen with other ages {C3}.
- **"Standardisation changes the rates at each age."** Let the learner point at the figure: only the widths change.
- **"11.6 is higher than 6.8, so the university town got worse."** Both numbers describe the same town with different ages. Compare 11.6 only with 9.8 {C5}.
- **"There must be one correct standard."** Ask what would change with an older one: the level always, the ratio if it differs by age, the order only if the rates cross.
- **"SMR 1.58 is worse than SMR 1.19."** Let the learner calculate the example of the towns with half and double the rates. Each SMR has the weights of its own population {C10}.
- **"An SMR of 1.29 means 1.29 per cent more."** It means 29 per cent more events than expected {C8}.
- **"After standardisation, the rest is caused by the place."** Only age has been made equal. Sex, income and habits can differ, and wide age groups can hide older people.
- **"The crude rate is useless."** Ask how many nursing homes Germany needs in 2050 {C1}.
- **"The standard errors of two rates add up."** Their squares do, and for a ratio the squares of the relative errors on the logarithmic scale. Let the learner go through the example of the two towns once more.

## Other explanations

- **Two school classes.** Class A has a better average grade than class B in total, but boys and girls are both worse in A. How? A has more of the group with the better grades. Give both classes the same mix, and the order turns round.
- **A price basket.** Two countries have prices for bread and rent. To compare the cost of living, you fill the same basket in both. The basket is the standard population, the prices are the rates at each age.
- **Direct and indirect in one line.** Direct: my rates, your ages. Indirect: your rates, my ages.
- **Why a rate can be uncertain in a large town.** In the university town, only 2,000 of 20,000 residents are 65 or older, but in the standard this group counts for 20 per cent. Its 100 deaths carry almost the whole uncertainty of the rate.
- **Why the last age group matters.** In Sweden in 2019, women of 85 and older were older on average than men in the same group, so the ratio of the death rates in this group is too small.

## Toy example

The state holds the per cent of people aged 65 or older in both towns (`a`, `b`) and in the standard (`s`). The deaths per 1,000 are `youngA` and `youngB` under 65, `oldA` and `oldB` from 65 on. `same` = 1 draws both towns with the ages of the standard. It changes no result.

Experiments: 1. Where does the ratio land? Two other towns with 3 and 40 against 2 and 36 deaths per 1,000: crude 8.6 and 13.9 (ratio 0.62), standardised 14.1 and 12.2 (1.16). This lies close to the 1.11 of the older residents and far from the 1.50 of the younger ones, because most deaths happen from 65 on. 2. Crossing rates, 1 and 60 against 4 and 40: standard 10 per cent gives 6.9 and 7.6, standard 30 per cent 18.7 and 14.8. 3. Twice as high at every age: crude ratio 0.87, standardised 2.00 with every standard.

Challenges, with a solution each: equal crude rates (b = 13). Crude equals standardised rate of town A (s = a = 10). Equal standardised rates with crossing rates (1 and 60 against 4 and 40, s = 13).

Further task: with the rates of the start, no standard gives both towns the same rate. Ask why. Town A is higher at both ages, so every average is higher.

## Real-world example

The usual surprise is that both standardised ratios are correct. Let the learner say for which ages each one speaks. The ratio at each age runs from 1.12 (75 and older) to 3.77 (25 to 34) {C15}, and every standardised ratio has to lie between the extremes.

A good question: which number would a minister quote who wants to show progress, and which one a critic? The difference fell with both standards, and the ratio hardly moved {C17}. This is the lesson of the primer on [absolute and relative inequality](primer:absolute-and-relative-inequality) in another place.

The authors recommend the ages of the Indigenous population as the standard {C16}. This is a position, and others prefer one standard for all reports, so that numbers can be compared {C5}. Treat the subject with respect: the article asks what a comparison between peoples is for.

## Quiz

- **Q2:** if the simple mean of the rates comes out, ask what each rate stands for.
- **Q6:** many write "standardise" and stop. Ask: with which number would you compare the 12 points afterwards?
- **Q8:** if the answer is that district B is worse, go back to the towns with half and double the rates.
- **Q9:** the price is the comparison between populations, and that a pattern by age stays hidden.
- **Q10:** 1.21 comes from one standard error, 1.31 is the upper limit. If the learner adds 12 and 10, go back to the squares.
- **Q11:** ask for the ages at which the gap is largest, and whether anybody could see this in 1.3.

## R practice

- **women-men:** the limits are the ratio divided by and multiplied with exp(1.96 × relative error), 1.32 and 1.36. If both rates agree, the shares of the population were used in place of `share`. The crude rate needs the sum of deaths divided by the sum of people, and not the mean of the rates.
- **other-standard:** the blank is `europe_2013 / sum(europe_2013), by = sex`. Without `by = sex`, the shares add up to a half per sex, and both rates are half as high. The ratio is still right, which is a good moment to ask why.
- **smr-men:** the usual slip is the direction of the join. The rates of women belong to the people among the men. The expected number is about 32,500.
- **Why are SMR and direct ratio so close?** The ratio between men and women lies between 1.4 and 1.6 from 45 to 84 and is 1.18 from 85 on. Both sets of ages give the oldest group a similar weight in the expected deaths.
- **The objects:** `sweden` (108 rows), `standards`, `both` (54 rows, men and women together), `wide`, `direct`, `errors`, `old` and `new`, `later`.
- **Own data:** most errors come from ages that are missing in one group. The script stops then. Rows with 0 events belong in the table.

## Limits

The primer standardises for one characteristic with few groups. For several characteristics at once, regression and [g-computation](primer:g-computation) do the same with a model. How much of a gap goes along with the ages is the question of decomposition. How long people live at the rates of today is a question for life tables. The towns and the villages are invented.
