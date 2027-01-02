## Misunderstandings

- **"The class is the job."** Go back to the three carpenters. Ask what differs between Anna and Carla on an ordinary day: who pays whom, and who bears the risk?
- **"Class 1 is the richest and class 9 the poorest."** The classes sort employment relations {C5 C17}. Ask where a farmer stands, and by which principle.
- **"Class 1 holds those at the top, so the classes do have an order."** Class 1 joins employers with ten or more employees and employees in a service relationship {C6}. This is a decision of the makers. Ask: which of the two terms of work does a doctor in a hospital have, and which one Carla?
- **"A supervisor is everybody who has responsibility."** In the key, supervisors are employees who lead others, as a rule of thumb at least three {C32}. Owners stand in other columns. Ask: in which column do you read a nurse who is responsible for twenty patients and leads nobody?
- **"People without work have no class."** They usually get the one of their last main job {C15}. The tenth class is for people who have never worked and for people who have been unemployed for six months or more. Ask who would be missing otherwise.
- **"If many people are missing, the gap is wrong."** Go to the second challenge of the toy example: 400 of 1,000 are missing, and the gap is right. What counts is who is missing.
- **"The gap by the last job is the effect of the job on health."** It is a description. Ask what else could stand behind the gap: education, smoking, or an illness that came before the job. Health also decides who works and in which class {C34}.
- **"The gap among people at work is wrong."** It is right for people at work. Ask for which sentence it would be the right number, and for which it would not. The error lies in taking it for the whole population.

## Other explanations

- **A theatre.** The job is the costume, the class the contract: a star with a share of the profit, an actor with a fixed post, and an extra who is paid by the evening can wear the same costume.
- **A photograph of runners.** Whoever takes a picture at the finish sees only those who did not give up. They look fitter than all who started.
- **Rows and columns.** The key is a table. The job tells the row, the position the column. A missing question means that everybody is read in the same column.

Numbers of the explainer, for questions on them:

- **15 and 3.6 points:** of 100 managers and professionals, 10 are in poor health, and 8 of them still work. Of 100 workers, 25 are in poor health, and 10 of them still work. Everybody in good health works. So 8 of 98 (8.2 per cent) and 10 of 85 (11.8 per cent) are in poor health among people at work.
- **99, 88 and 80 per cent:** people who keep their class without the size of the firm, without the question on supervision, and with the occupation alone {C10}.

## Toy example

The state holds the shares in poor health (`illA` managers, `illB` self-employed, `illC` workers), the shares of them who have left work (`leftA` for the first two groups, `leftC`), the share of people in good health who have left (`healthy`), `count` (1 everybody by the last job, 0 people at work) and `code` (1 = the job alone, so the self-employed count as workers).

Experiments: 1. Only people at work: the gap falls from 18 to 5.8 points (10.2 and 16.0 per cent). 2. A success?: with 40 and then 80 per cent of the ill workers without work, the gap falls from 12.0 to −1.5, while it stays at 18 among everybody. 3. One code, two classes: the class of workers falls to 26.6 per cent, the gap to 14.6.

Challenges, with a solution each: 77 per cent of the workers in poor health have left work. All three shares without work at 40 per cent. The self-employed at 40 per cent in poor health.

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

- **A missing question:** without the question on leading others, 98 per cent keep their class. With the job code alone, it is 82 per cent if everybody is treated as an employee, and 91 if everybody gets the most common position of the job. The makers found 88 and 80 per cent, the second number by the rule of the most common position.
- **Classes at work:** 18, 15, 6, 6, 11, 2, 13, 16 and 13 per cent in classes 1 to 9. Dissatisfied with health: 12.4, 12.9, 15.2, 14.1, 19.6, 21.1, 15.8, 11.6 and 16.1 per cent. Class 6 has 165 people only. Class 8 is 86 per cent men, and men are dissatisfied less often (13 against 16 per cent among people at work).
- **Without work:** among all ages, the gap between workers and managers is 1.9 points at work and 6.6 among everybody. At the same age and sex, it is 2.8 and 5.7. The limits are about 0.8 to 4.9 and 3.8 to 7.5, for the difference of 2.9 points about 1.8 to 4.3. They change a little with the seed. People without work are 51.5 years old on average, the others 42.2.
- **Each class against class 1, among people at work:** −0.7, 2.1, 0.7, 4.6, 8.3, 2.8, −0.8 and 2.4 points for classes 2 to 9. Only for farmers (class 5) does the interval lie above zero, from about 0.2 to 8.1, and with 1,000 samples from 0.7 to 8.3. For class 6, it reaches from about −0.5 to 15.1.
- **Other numbers in the overview:** there, the gap by occupation is 14 points at ages 30 to 64. It compares elementary jobs with an upper group. Here, 18 per cent of the workers of that age have an elementary job, and the others are dissatisfied less often, so the gap between workers and managers is 7 points.
- **Overlapping intervals:** both gaps come from the same people, so their errors go together. The interval of the difference is the one that counts.
- **two-digits:** the blanks are `key_long` and `class == class_2`. The armed forces have codes below 100 (11, 21, 31) and no group with two digits in the key, so they are left out.
- **three-classes:** the shares are 12.6, 17.3 and 14.3 per cent (managers, intermediate, workers), the gap 1.65 with limits of about −0.4 and 3.9. Age and sex play no part in this task, so the gap is smaller than the 2.8 points of the guided part. If `fcase()` complains, a comma between condition and name is missing.
- **men-women:** 4.05 and 1.76. The limits of the difference are −0.2 and 4.5 with the 200 samples of the solution, and −0.5 and 4.9 with 1,500 samples. A common mistake takes separate samples for men and for women. Couples live in one household, so both should come from the same draw. In the real-world example, the error was larger among women in Finland (60 against 25 per cent). That study looked at deaths from 1971 to 1990, and who has work differs between countries and times.
- **An error with `allow.cartesian`:** households that are drawn twice need this setting.
- **Own data:** codes that the key does not know are printed first. Many of them point to ISCO-88 or to a national version. Four digits become three with `job %/% 10`.

## Limits

The primer explains ESeC in detail and other schemes by their differences. It does not decide which scheme is best, and it does not test whether work makes people ill. Scales of status and prestige have [a primer of their own](primer:occupational-status-and-prestige). The town of the toy example and the numbers in the explainer without a source are invented.
