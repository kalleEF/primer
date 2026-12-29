## Misunderstandings

- **"The class is the job."** Go back to the three carpenters. Ask what differs between Anna and Carla on an ordinary day: who pays whom, and who bears the risk?
- **"Class 1 is the richest and class 9 the poorest."** The classes sort employment relations {C5 C17}. Ask where a farmer stands, and by which principle.
- **"A supervisor is everybody who has responsibility."** In the key, supervisors are employees who lead others, as a rule of thumb at least three {C32}. Owners stand in other columns.
- **"People without work have no class."** They usually get the one of their last main job {C15}. Ask who would be missing otherwise.
- **"If many people are missing, the gap is wrong."** Go to the second challenge of the toy example: 400 of 1,000 are missing, and the gap is right. What counts is who is missing.
- **"The gap by the last job is the effect of the job on health."** It is a description. Health also decides who works and in which class {C34}.
- **"The gap among people at work is wrong."** It is right for people at work. The error lies in taking it for the whole population.

## Other explanations

- **A theatre.** The job is the costume, the class the contract: a star with a share of the profit, an actor with a fixed post, and an extra who is paid by the evening can wear the same costume.
- **A photograph of runners.** Whoever takes a picture at the finish sees only those who did not give up. They look fitter than all who started.
- **Rows and columns.** The key is a table. The job tells the row, the position the column. A missing question means that everybody is read in the same column.

## Toy example

The state holds the shares in poor health (`illA` managers, `illB` self-employed, `illC` workers), the shares of them who have left work (`leftA` for the first two groups, `leftC`), the share of people in good health who have left (`healthy`), `count` (1 everybody by the last job, 0 people at work) and `code` (1 = the job alone, so the self-employed count as workers).

Experiments: 1. Only people at work: the gap falls from 15 to 4.9 points (8.0 and 12.9 per cent). 2. A success?: with 40 and then 80 per cent of the ill workers without work, the gap falls from 10.2 to −1.1, while it stays at 15 among everybody. 3. One code, two classes: the class of workers falls to 22.1 per cent, the gap to 12.1.

Challenges, with a solution each: 77 per cent of the workers in poor health have left work. All three shares without work at 40 per cent. The self-employed at 35 per cent in poor health.

If a learner is stuck in the second challenge, ask: which people would have to leave so that those who stay are still a fair picture of all?

## Real-world example

The puzzle is real {C26 C33}: for Lithuania, the article prints a ratio of 2.86 for farmers and self-employed people, and its own rates give 2.04. The reason is not known. Do not present a guess as the solution. A regression adjusts for age in another way than standardised rates do, which explains small gaps and hardly one of this size. The author of the primer has not asked the authors.

The numbers in the table are already corrected for men without work. If a learner asks how the correction works: it raises the mortality of each class according to its estimated share of men without work and to their higher mortality {C27}.

The Finnish numbers (25 and 60 per cent) come from an abstract. More is not known here.

## Quiz

- **Q2:** 90.5 counts everybody who leads others as moved. Ask what happens to the 70.
- **Q5:** 17.1 divides by 140. Let the learner make a small table: in poor and in good health, at work and gone.
- **Q7 and Q12:** the answer needs a mechanism (who is missing) and a request (last job, share of missing people). A flat "the report is wrong" goes too far.
- **Q10:** the trick is to test the other ratio first, which fits.
- **Q15:** ESeC and ESeG treat retired people in different ways. Both are defensible, and a report has to say which one it used.

## R practice

- **Classes at work:** 18, 15, 6, 6, 11, 2, 13, 16 and 13 per cent in classes 1 to 9. Dissatisfied with health: 5.1, 4.5, 5.5, 6.0, 7.7, 11.2, 7.7, 5.5 and 7.1 per cent. Class 6 has 165 people only.
- **Without work:** the gap between workers and managers is 1.8 points at work and 5.5 among everybody. The limits are about 0.4 to 3.1 and 4.3 to 7.0, for the difference of 3.7 points about 2.8 to 4.8. They change a little with the seed.
- **two-digits:** the blanks are `key_long` and `class == class_2`. The armed forces have codes below 100 (11, 21, 31) and no group with two digits in the key, so they are left out.
- **three-classes:** the shares are 4.8, 7.0 and 6.6 per cent. If `fcase()` complains, a comma between condition and name is missing.
- **men-women:** 4.65 and 2.40, limits about 0.5 and 4.0. A common mistake takes separate samples for men and for women. Couples live in one household, so both should come from the same draw. The results are close here.
- **An error with `allow.cartesian`:** households that are drawn twice need this setting.
- **Own data:** codes that the key does not know are printed first. Many of them point to ISCO-88 or to a national version. Four digits become three with `job %/% 10`.

## Limits

The primer explains ESeC in detail and other schemes by their differences. It does not decide which scheme is best, and it does not test whether work makes people ill. Scales of status and prestige have [a primer of their own](primer:occupational-status-and-prestige). The town of the toy example and the numbers in the explainer without a source are invented.
