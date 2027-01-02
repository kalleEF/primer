## Misunderstandings

- **"Prestige and status are the same."** Ask who gives the number. Prestige comes from people who rate occupations {C3}, a status score from the schooling and the income of those who work in them {C5}. Farmers show the difference {C26}.
- **"A high score means that this person earns a lot."** Everybody in an occupation gets the same score, whatever they earn themselves. Ask which score a cleaner gets who has won the lottery.
- **"One of the scales is wrong about farmers."** Both are right about their own question. Ask what people would answer if they were asked about the standing of farmers, and what a tax office would answer about their income.
- **"With a correlation of 0.89, the choice cannot change anything."** For most people it changes little. Ask which occupation in the figure of the explainer lies farthest from the cloud, and go to the farmers in the toy example: one group can change a gradient.
- **"After adjustment for education, the rest is the real effect of the occupation."** Education is part of the score. Ask who is compared with whom now: people with the same education in occupations with low and with high prestige. They come above all from the people with secondary education {C32}. The rest is neither the size of the inequality nor a proven effect. How much is left also differs between studies {C15 C31}.
- **"ISEI-08 is ISEI-08."** There are two published lists {C10}. They put the occupations into nearly the same order, but the points differ: by more than 5 for 67 of 127 occupations, and by up to 28. Ask what happens if half of a team uses one list and the rest the other.

## Other explanations

- **A film.** Prestige is the jury's mark, the status score the money at the box office and the training of the actors. Many films do well in both, and some in only one.
- **A recipe.** A status score is a cake with two ingredients. More of one changes the taste, although the ingredients themselves are the same.
- **A seesaw.** Somebody who sits in the middle hardly moves it. At the end, the same person tips it. A gradient reacts in this way to the health of a group in the middle or at the end of a scale.

Numbers of the explainer, for questions on them:

- **The wedding:** farmer 44 by prestige and 18 by status score, clerk 42 and 43, cleaner 20 and 15.
- **The simple score:** waiter 0, electrician 25, social worker 50, sales manager 55, judge 100. With schooling alone: 0, 25, 75, 50, 100.
- **1.9 points:** 0.09 points for each point of ISEI, times a standard deviation of 21.
- **Studies A and B:** 1.0 × 2.1 = 2.1 and 1.5 × 1.3 = 1.95 points per standard deviation.

## Toy example

The state holds four values. `scale` is 0 for prestige and 1 for the status score, and it changes the figure "Health along the chosen scale". `weight` is the per cent of schooling in the recipe. `farmers` is the per cent of farmers in poor health, and `counted` is 0 if they are left out.

Experiments: 1. Another recipe: with pay alone, nurses fall from 48 to 25 points. 2. Healthy farmers: with 10 in place of 30 per cent of them in poor health, the gradient along the status score goes from −7.3 to −5.1 percentage points per standard deviation. The one along prestige goes from −6.1 to −5.9. Farmers stand at the end of one scale and in the middle of the other. 3. Leave them out: both gradients are −6.4.

Challenges, with a solution each: 85 per cent schooling puts the nurse (63) above the developer (61). With 18 per cent of the farmers in poor health, both gradients are −6.0. The other seven occupations let one expect 15.5 per cent at the farmers' place by prestige and 21.8 at their place by the status score, and 18 lies between the two. With 7 per cent, the gradient along the status score is −4.7 and the one along prestige −5.9.

The figure gives each occupation the same number of people. In real data, large occupations count more.

## Real-world example

The point is the common reference: all six groups are compared with men in occupations with high prestige. To compare women with each other, divide two numbers of the same line: 6.06 ÷ 2.93 = 2.07 and 1.68 ÷ 2.25 = 0.75 {C18}.

The model for women alone gives 1.22, the one for men alone 1.00, while the shared model gives 0.75 and 1.37 {C21}. The primer names the shared model as a likely reason. This is the reading of the author of the primer. The article does not discuss it, and the author has not tested it with the data.

The authors of the article think that prestige covers sides of an occupation that education, income and class miss {C33}. Present this as their view, beside the doubts of the primer.

If a learner asks what a better analysis of respect would look like: compare people before and after their occupation changes in standing, or measure at work how much respect they feel. Neither is easy.

## Quiz

- **Q3:** the usual slip adds both shares without dividing by two.
- **Q6:** the overlap of two intervals is no test of a difference. For the same people, not even both standard errors are enough, because the gradients move together.
- **Q7:** the answer needs the idea that a large occupation stands at different places. A good answer asks for a table of occupations and does not declare one scale right.
- **Q9:** both numbers can be right. The learner should say which question each one answers.
- **Q10:** divide two ratios that share a reference.

## R practice

- **Scores:** mean and standard deviation are 39.4 and 21.3 for ISEI, 40.8 and 13.1 for SIOPS. Farmers (613) stand at −1.01 and +0.21.
- **Five groups:** 25.6, 19.8, 21.2, 17.0 and 15.3 per cent along ISEI, 23.5, 20.8, 19.6, 20.2 and 14.7 along SIOPS.
- **Gradients:** −2.22 and −2.21 points per standard deviation (both about −3.0 to −1.4), difference −0.01 (about −0.5 to 0.5). The limits change a little with the seed.
- **second-list:** −2.32 against −2.22 with the first list, a difference of −0.10 with limits of about −0.3 and 0.1. The scores themselves differ: for 48 per cent of the people, the two lists lie more than 5 points apart. But both put people into nearly the same order, and standardising removes the different spread (21.3 and 16.5 points). After it, 98 per cent of the people stand within half a standard deviation of their place on the other list. Per 10 points, the gradients would be −1.04 and −1.41.
- **education:** the levels stand at −0.82, −0.66, −0.16 and 0.99, a distance of 1.8 standard deviations between primary and tertiary. With education in the model, the gradient is −0.95, with limits of about −2.0 and 0.0. The change is 1.27 points, with limits of about 0.4 and 2.0, and with 1,000 samples 0.5 and 2.1.
- **no-farmers:** −2.28 and −2.31, difference 0.03 (about −0.35 to 0.4). A common mistake standardises again after leaving the farmers out, which changes the unit (−2.26 and −2.42). Why so little changes: 24.5 per cent of the farmers are dissatisfied, and the line of all others along the status score expects 24.7 per cent at their place and age. Along prestige it expects 21.5, but there farmers stand close to the middle.
- **An error with `allow.cartesian`:** households that are drawn twice need this setting.
- **Own data:** codes that the list does not know are printed first. Many of them point to ISCO-88 or to a national version.

## Limits

The primer covers ISEI and SIOPS and names CAMSIS only. It does not test whether respect makes people healthy, and it does not say which scale is best for all questions. How occupation, education and income are joined in one index for a person is the topic of another primer. The occupations of the toy example and the table in the explainer are invented.
