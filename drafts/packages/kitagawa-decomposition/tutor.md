## Misunderstandings

- **"The composition part shows what education causes."** Ask what else differs between people with low and with high education. The part says how the rates go along with the groups, and no more.
- **"The rate part is discrimination, or bad care."** Ask which variables were not in the groups. All of them are in this part.
- **"The parts must be positive."** Go back to the two towns: +9.2 and −1.8 make 7.4 {C5}.
- **"124 per cent is a mistake in the calculation."** It is 9.2 ÷ 7.4. With different signs, percentages stop being useful.
- **"No difference, nothing to decompose."** Use the second experiment: +10 and −10.
- **"The average weights are the correct ones."** They are a convention that treats both sides alike {C4}. Let the learner say which question the rates of A answer.
- **"Low education contributes +13.65."** Ask what happens to this number if everybody in both cities had 10 points more poor health: 17.15. The sum of both rows stays at 8.575.
- **"More groups always make the composition part larger."** Not always. It covers more, and the extra groups can also pull in the other direction.

## Other explanations

- **Two baskets of fruit.** Basket A costs more than basket B. Is the fruit in A more expensive, or are there more expensive kinds in it? Composition is the mix of kinds, rates are the prices.
- **Two ways up a hill.** From B to A, you first walk along the path and then climb to the next path, or the other way round. The height that you gain is the same, and the pieces can differ. The averages take the middle.
- **With age standardisation.** Give both cities the average mix: the remaining difference is the rate part. Give both the average rates: the remaining difference is the composition part {C5}.
- **A question for each part.** Composition: "Who lives there?" Rates: "How do people of the same kind fare?"

## Toy example

The state holds the per cent of adults with low education (`sA`, `sB`) and poor health within the groups (`lowA`, `highA`, `lowB`, `highB`). `weights` is 0 for averages, 1 for the rates of A and 2 for the rates of B.

Experiments: 1. Better and worse: from 16 to 22 per cent, composition +8.7, rates −2.7. 2. Equal rates of 25 per cent: composition +10, rates −10. With the composition of B, city A stands at 15. 3. Composition 4 points with the rates of B, 8 with those of A, 6 with averages, of 16.

Challenges, with a solution each: parallel lines (40 and 15 against 38 and 13). No gradient (25 and 25 against 20 and 20 with shares of 60 and 25). Opposite signs (20 per cent low education with 45 and 25, against 50 per cent with 40 and 10: 29 − 25 = 4, composition −7.5, rates +11.5).

## Real-world example

The learner can come close to the published result with two groups: 32 against 31 per cent. The usual errors are a share in per cent that is multiplied by a rate per 1,000 without moving the decimal point, and a minus sign that gets lost. Let the learner say in words what −0.0083 stands for.

For the table of the three groups, ask for the size of the pieces in deaths, next to the shares. The declines were 0.54, 2.05 and 0.68 per 1,000, so the composition part is about 0.26, 0.64 and 0.10. The largest piece belongs to Black mothers, although 31 per cent looks average {C10}.

The study does not say why births moved to later weeks. The authors name several possible reasons and test none of them.

## Quiz

- **Q2:** if 5.0 comes out, the learner has used the rates of one city for the composition.
- **Q5:** ask which other variables could stand behind the remaining points.
- **Q7:** many say "nothing has happened". Ask for the change in each group first.
- **Q10:** a good answer names the question behind each choice. "The average is best" is not enough.
- **Q12:** ask what a decomposition by education would need to become a forecast.

## R practice

- **women:** the first blank is `(share_2015 - share_2000) * (rate_2015 + rate_2000) / 2`. If the result is −3.26 or −0.70, the division by 2 or one of the years is missing. If the sum of both parts is not −6.08, one product has the wrong average.
- **women-weights:** −0.70 against −3.26 points. In 2000, women smoked about equally often at all levels (23 to 34 per cent), so another mix changed little. In 2015, smoking had become rare among women with tertiary education (13 per cent against 36 with primary), so the same change of the mix counts much more. This is the smoking epidemic at work.
- **village:** composition +10.3, rates −8.1. At each level of education, fewer people smoke in villages. Villages have more people with primary and vocational education. A report with 2.2 points misses both facts.
- **The bootstrap** draws rows of people. It leaves out that people of one household were drawn together.
- **Own data:** the script stops if a group is empty in one population. Join groups, and say so in the report. For several variables, `my_groups <- c("education", "sex")`.

## Limits

The primer covers one set of groups and two populations. For several variables with a contribution of their own, there are extensions by Das Gupta and the [Oaxaca-Blinder decomposition](primer:oaxaca-blinder-decomposition). A gap in life expectancy needs a method for life tables. The effect of a programme needs a causal design. The cities and the towns are invented.
